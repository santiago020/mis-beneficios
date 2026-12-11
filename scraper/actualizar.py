"""Actualiza docs/beneficios.json buscando los beneficios vigentes de cada tarjeta con Gemini (gratis).

Uso: GEMINI_API_KEY=tu_clave python scraper/actualizar.py
Si una tarjeta falla, se conservan sus beneficios anteriores.
"""
import datetime
import json
import os
import re
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "docs" / "beneficios.json"
FUENTES = RAIZ / "scraper" / "fuentes.json"
MODELO = os.environ.get("GEMINI_MODEL") or "gemini-flash-latest"
CLAVE = os.environ.get("GEMINI_API_KEY", "")
CATS = ["General", "Supermercado", "Droguería", "Restaurantes y café", "Domicilios",
        "Transporte y peajes", "Viajes", "Cine y entretenimiento", "Compras"]
TIPOS = ["cashback", "descuento", "puntos"]
HOY = datetime.datetime.now(ZoneInfo("America/Bogota")).date()
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}


def texto_de(url):
    try:
        r = requests.get(url, headers=UA, timeout=25)
        r.raise_for_status()
        sopa = BeautifulSoup(r.text, "html.parser")
        for t in sopa(["script", "style", "noscript", "svg"]):
            t.decompose()
        return " ".join(sopa.get_text(" ").split())[:12000]
    except Exception as e:
        print(f"  no se pudo leer {url}: {e}")
        return ""


def gemini(prompt, con_busqueda):
    cuerpo = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.1}}
    if con_busqueda:
        cuerpo["tools"] = [{"google_search": {}}]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"
    for intento in range(3):
        r = requests.post(url, params={"key": CLAVE}, json=cuerpo, timeout=180)
        if r.status_code == 429:  # límite por minuto del plan gratis: esperar y reintentar
            time.sleep(30 * (intento + 1))
            continue
        r.raise_for_status()
        cand = r.json()["candidates"][0]
        txt = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []))
        links = [c["web"]["uri"] for c in cand.get("groundingMetadata", {}).get("groundingChunks", []) if "web" in c]
        return txt, links
    raise RuntimeError("límite de Gemini alcanzado")


def sacar_json(txt):
    m = re.search(r"\{.*\}", txt, re.S)
    if not m:
        raise ValueError("Gemini no devolvió JSON")
    return json.loads(m.group(0))


def limpiar(b, fuente, links):
    cat = b.get("cat") if b.get("cat") in CATS else "General"
    tipo = b.get("tipo") if b.get("tipo") in TIPOS else "descuento"
    try:
        valor = max(0.0, min(100.0, float(b.get("valor") or 0)))
    except (TypeError, ValueError):
        valor = 0.0
    vence = str(b.get("vence") or "")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", vence):
        if datetime.date.fromisoformat(vence) < HOY:
            return None  # ya venció
    else:
        vence = ""
    url = str(b.get("fuente") or "")
    if not url.startswith("https://"):
        url = (fuente["urls"] or links or [""])[0]
    titulo = str(b.get("titulo") or "").strip()[:80]
    if not titulo:
        return None
    return {"tarjetas": fuente["aplica"], "cat": cat, "titulo": titulo,
            "valor": round(valor, 1), "tipo": tipo, "cond": str(b.get("cond") or "").strip()[:240],
            "fuente": url, "vence": vence, "origen": fuente["id"]}


def buscar(fuente, tarjetas):
    nombres = ", ".join(f'{tarjetas[i]["nombre"]} {tarjetas[i]["tipo"].lower()}' for i in fuente["aplica"])
    paginas = "\n\n".join(f"Página {u}:\n{t}" for u in fuente["urls"] if (t := texto_de(u)))
    prompt = f"""Hoy es {HOY.isoformat()}. Busca los beneficios VIGENTES hoy en Colombia ({fuente['buscar']}).
Tarjetas: {nombres}.
{('Texto de páginas oficiales:' + chr(10) + paginas) if paginas else ''}

Responde SOLO con este JSON, sin texto antes ni después:
{{"beneficios":[{{"cat":"una de {CATS}","titulo":"comercio o beneficio, corto","valor":número del porcentaje (0 si no es porcentaje),"tipo":"cashback|descuento|puntos","cond":"condiciones clave: días, topes, requisitos, en una frase","vence":"YYYY-MM-DD o vacío","fuente":"https://... de donde sale"}}]}}

Reglas: solo beneficios respaldados por lo que encontraste; no inventes nada. Nada vencido.
Solo cashback o descuentos al pagar con la tarjeta (no tasas de ahorro ni CDT). Máximo 8, los más útiles primero.
Si no encuentras ninguno vigente, responde {{"beneficios":[]}}."""
    try:
        txt, links = gemini(prompt, True)
    except requests.HTTPError as e:
        print(f"  búsqueda falló ({e}); intento sin búsqueda")
        if not paginas:
            raise
        txt, links = gemini(prompt, False)
    datos = sacar_json(txt)
    return [x for b in datos.get("beneficios", []) if (x := limpiar(b, fuente, links))]


def main():
    if not CLAVE:
        sys.exit("Falta GEMINI_API_KEY")
    cfg = json.loads(FUENTES.read_text(encoding="utf-8"))
    tarjetas = {t["id"]: t for t in cfg["tarjetas"]}
    viejo = json.loads(DATOS.read_text(encoding="utf-8")) if DATOS.exists() else {"beneficios": []}
    nuevos, fallos = [], []
    for f in cfg["fuentes"]:
        print(f"→ {f['id']}")
        try:
            bs = buscar(f, tarjetas)
            print(f"  {len(bs)} beneficios")
            nuevos += bs
        except Exception as e:
            print(f"  error: {e}; conservo lo anterior")
            fallos.append(f["id"])
            nuevos += [b for b in viejo["beneficios"] if b.get("origen") == f["id"]
                       and not (b.get("vence") and datetime.date.fromisoformat(b["vence"]) < HOY)]
        time.sleep(8)  # respeta el límite del plan gratis
    salida = {"actualizado": HOY.isoformat(), "fallos": fallos, "tarjetas": cfg["tarjetas"], "beneficios": nuevos}
    DATOS.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Listo: {len(nuevos)} beneficios, {len(fallos)} fuentes con error")
    if len(fallos) == len(cfg["fuentes"]):
        sys.exit("Todas las fuentes fallaron: revisa la clave de Gemini")


if __name__ == "__main__":
    main()
