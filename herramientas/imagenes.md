# Imágenes del perfil

Cada imagen tiene una versión `dark` y otra `light`. El README usa `<picture>` y GitHub elige según el tema del visitante.

| Imagen | Quién la crea | Cuándo |
|---|---|---|
| `portada`, `botones`, `resultados` y `pila`, en `imagenes/` | `herramientas/imagenes.py` | A mano, si cambia el diseño |
| `actividad-*.svg` | `.github/scripts/stats.py` | Cada día, en la rama `output` |
| `snake-*.svg` | Platane/snk | Cada día, en la rama `output` |

Para rehacer las primeras se necesita Python con `fonttools` y `brotli`, y la fuente Archivo (licencia OFL). Los iconos son de Simple Icons (CC0) y están en `herramientas/iconos.json`:

    python herramientas/imagenes.py archivo.woff2 imagenes

El relieve sale de `herramientas/relieve.json`, con elevación de Terrain Tiles (Mapzen, en AWS Open Data).
