# Imágenes del perfil

Cada imagen tiene una versión `dark` y otra `light`. El README usa `<picture>` y GitHub elige según el tema del visitante.

| Imagen | Quién la crea | Cuándo |
|---|---|---|
| `imagenes/portada-*.svg`, `imagenes/pila-*.svg` | `herramientas/imagenes.py` | A mano, si cambia el diseño |
| `actividad-*.svg` | `.github/scripts/stats.py` | Cada día, en la rama `output` |
| `snake-*.svg` | Platane/snk | Cada día, en la rama `output` |

Para rehacer las primeras se necesita Python con `fonttools` y `brotli`, la fuente Archivo (licencia OFL) y los iconos de Simple Icons (CC0):

    python herramientas/imagenes.py archivo.woff2 simple-icons/icons imagenes

El relieve sale de `herramientas/relieve.json`, con elevación de Terrain Tiles (Mapzen, en AWS Open Data).
