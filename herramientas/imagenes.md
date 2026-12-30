# Imágenes del perfil

Cada imagen tiene una versión `dark` y otra `light`, en inglés (`en`) y en español (`es`). El README usa `<picture>` y GitHub elige según el tema del visitante. El idioma se cambia con los botones de arriba, que llevan de `README.md` a `README.es.md`.

| Imagen | Quién la crea | Cuándo |
|---|---|---|
| `portada`, `boton`, `idioma`, `resultados`, `pila`, `proyecto` e `insignia`, en `imagenes/` | `herramientas/imagenes.py` | A mano, si cambia el diseño o un texto |
| `actividad-*.svg` | `.github/scripts/stats.py` | Cada día, en la rama `output` |
| `snake-*.svg` | Platane/snk | Cada día, en la rama `output` |

## Insignias

| Insignia | Metal |
|---|---|
| Scopus Q1 | Diamante |
| Publicado y Scopus Q2 | Oro |
| Scopus Q3 | Cobre |
| En revisión y corrección enviada | Plata |

Sirven para los dos temas, por eso no llevan `dark` ni `light`.

## Rehacerlas

Se necesita Python con `fonttools` y `brotli`, y la fuente Archivo (licencia OFL):

    python herramientas/imagenes.py archivo.woff2 imagenes

Los textos y las cifras de la portada están en `herramientas/textos.json`, los colores de marca en `herramientas/colores.json` y los iconos de Simple Icons (CC0) en `herramientas/iconos.json`. El relieve sale de `herramientas/relieve.json`, con elevación de Terrain Tiles (Mapzen, en AWS Open Data).

## Al publicarse un artículo

Pasar su fila a la tabla de publicados en los dos README, cambiar la insignia y actualizar las cifras de la portada en `herramientas/textos.json`.
