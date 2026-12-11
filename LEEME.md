# Mis beneficios de tarjetas

Web gratis que muestra el cashback y los descuentos de tus tarjetas, con la mejor tarjeta por categoría.
Se actualiza sola todos los días a las 6:17 am (hora Colombia) con GitHub Actions + Gemini (plan gratis).

App: https://santiago020.github.io/mis-beneficios/

## Si algo falla
- La clave de Gemini va en **Settings → Secrets and variables → Actions** con el nombre `GEMINI_API_KEY`.
- Para actualizar ya: **Actions → Actualizar beneficios → Run workflow**.
- Si Google cambia el nombre del modelo, crea en la pestaña **Variables** la variable `GEMINI_MODEL` con el nombre nuevo (por defecto `gemini-flash-latest`).

## Cambiar tus tarjetas
Edita `scraper/fuentes.json`: agrega o quita tarjetas en `tarjetas` y su búsqueda en `fuentes`.

## Ojo
- El repo es público: se ve qué tarjetas tienes (no hay números ni datos de cuenta).
- Gemini busca en internet y puede equivocarse: antes de una compra grande, confirma en la app del banco con "Ver fuente".
