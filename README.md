# Cartera (versión móvil)

Web estática del simulador de cartera para el iPhone.

- `index.html`: el simulador. **No contiene datos personales**: la cartera llega desde el PC con el QR de «Llevar al móvil» y se guarda solo en el dispositivo.
- `precios.json`: precios públicos que actualiza GitHub Actions cada 20 minutos con el mercado abierto (y el fondo cada mañana).
- `simbolos.txt`: qué precios consultar (símbolos de Yahoo Finance).
- Ten en cuenta que la web publicada en GitHub Pages es pública aunque el repositorio sea privado: por eso no lleva tus posiciones.
- `noticias.json` (opcional): noticias y oportunidades que Claude añade lunes, miércoles y viernes. Formato: `{"t": ISO, "items": [{"fecha","tema","titulo","resumen","impacto","url"}], "oportunidades": [{"titulo","resumen","impacto","url"}]}`.
- `leccion.json` (opcional): lección semanal para la sección «Aprende». Formato: `{"t","semana","titulo","libro","texto","idea_clave"}` (párrafos de `texto` separados por una línea en blanco).
