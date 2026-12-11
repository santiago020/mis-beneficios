prueba
linea 2# Mis beneficios de tarjetas

Web gratis que muestra el cashback y los descuentos de tus tarjetas, con la mejor tarjeta por categoría.
Se actualiza sola todos los días a las 6:17 am (hora Colombia) usando GitHub Actions + Gemini (plan gratis).

## Configuración (una sola vez, ~10 min, mejor desde el computador)

1. **Clave gratis de Gemini**
   - Entra a https://aistudio.google.com/apikey con tu cuenta de Google.
   - "Create API key" y copia la clave.

2. **Crea el repositorio en GitHub**
   - Crea una cuenta en https://github.com (gratis).
   - Arriba a la derecha: **+ → New repository**. Nombre: `mis-beneficios`. Marca **Public**. Clic en **Create repository**.
   - En la página que sale, clic en **uploading an existing file**.
   - Descomprime el zip y arrastra **todo lo que hay dentro** de la carpeta `mis-beneficios` (las carpetas `docs`, `scraper`, `.github` y este archivo). Clic en **Commit changes**.
   - Revisa que se haya subido la carpeta `.github/workflows/actualizar.yml`. Si no aparece (algunos computadores esconden las carpetas que empiezan con punto): **Add file → Create new file**, escribe el nombre `.github/workflows/actualizar.yml`, pega el contenido de ese archivo y **Commit changes**.

3. **Guarda la clave en GitHub**
   - En el repo: **Settings → Secrets and variables → Actions → New repository secret**.
   - Name: `GEMINI_API_KEY` · Secret: tu clave · **Add secret**.

4. **Activa la página web**
   - **Settings → Pages**. En "Source" elige **Deploy from a branch**, rama **main**, carpeta **/docs** · **Save**.
   - En 1–2 minutos tu app queda en: `https://TU-USUARIO.github.io/mis-beneficios/`
   - Ábrela en el celular y usa "Agregar a pantalla de inicio" para tenerla como app.

5. **Primera actualización (para probar)**
   - Pestaña **Actions → Actualizar beneficios → Run workflow**.
   - Si sale en verde, listo. Si sale en rojo, abre el error y revisa la clave del paso 3.

## Cambiar tus tarjetas
Edita `scraper/fuentes.json` (lápiz ✏️ en GitHub): agrega o quita tarjetas en `tarjetas` y su búsqueda en `fuentes`.

## Ojo
- El repo es público: cualquiera con el link ve qué tarjetas tienes (no hay números ni datos de cuenta).
- Gemini busca en internet y puede equivocarse: antes de una compra grande, confirma en la app del banco con el link "Ver fuente".
- Si Google cambia el nombre del modelo, ve a **Settings → Secrets and variables → Actions → pestaña Variables** y crea `GEMINI_MODEL` con el nombre nuevo (por defecto usa `gemini-flash-latest`).
