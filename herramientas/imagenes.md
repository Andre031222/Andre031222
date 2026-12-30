# Imágenes del perfil

Cada imagen tiene una versión `dark` y otra `light`, en inglés (`en`) y en español (`es`). El README usa `<picture>` y GitHub elige según el tema del visitante. El idioma se cambia con los botones de arriba, que llevan de `README.md` a `README.es.md`.

| Imagen | Quién la crea | Cuándo |
|---|---|---|
| `portada`, `boton`, `idioma`, `resultados`, `pila`, `proyecto` e `insignia`, en `imagenes/` | `herramientas/imagenes.py` | A mano, si cambia el diseño o un texto |
| `actividad-*.svg` | `.github/scripts/stats.py` | Cada día, en la rama `output` |
| `snake-*.svg` | Platane/snk | Cada día, en la rama `output` |

## Insignias

| Insignia | Metal | Dónde va |
|---|---|---|
| Q1 | Diamante | Bajo la revista |
| Q2 | Oro | Bajo la revista |
| Q3 | Cobre | Bajo la revista |
| Publicado | Oro | Estado |
| En revisión | Plata | Estado |

El sello es el mejor cuartil de la revista en Scimago (SJR 2025) y solo lo llevan los artículos publicados; los manuscritos en revisión no muestran cuartil. Conviene revisarlo cada año, cuando Scimago publica los datos nuevos.

Sirven para los dos temas, por eso no llevan `dark` ni `light`.

## Rehacerlas

Se necesita Python con `fonttools` y `brotli`, y la fuente Archivo (licencia OFL):

    python herramientas/imagenes.py archivo.woff2 imagenes

Los textos de la portada están en `herramientas/textos.json`, los colores de marca en `herramientas/colores.json` y los iconos de Simple Icons (CC0) en `herramientas/iconos.json`. El relieve sale de `herramientas/relieve.json`, con elevación de Terrain Tiles (Mapzen, en AWS Open Data).

## Al publicarse un artículo

Pasar su fila a la tabla de publicados en los dos README, cambiar la insignia y actualizar las cifras de la ficha y los logros en `herramientas/textos.json`.

## Terminal, logros y calendario

- `terminal-*`: ficha con las dos líneas de trabajo. Los datos están en `herramientas/textos.json`, clave `terminal`, y el retrato en azul y dorado en `herramientas/retrato.webp`.
- `logros-*`: medallas propias, agrupadas en investigación y desarrollo, en `herramientas/textos.json`, clave `logros`. No son los logros de GitHub, que los otorga la plataforma.
- `calendario-*`: relieve de las contribuciones del último año. Lo dibuja `.github/scripts/stats.py` cada día.
- `herramientas/mono.woff2`: recorte de JetBrains Mono, con licencia SIL Open Font License 1.1.
- `aporte-*`: franjas de «Lo que aporto», en `herramientas/textos.json`, clave `aportes`. El borde es rojo en investigación, azul en desarrollo y amarillo cuando une las dos.
- La actividad usa azul real; el mejor día y la serpiente van en dorado.
- `portada-*`: el satélite se dibuja en `satelite()` y apunta por turnos a las tres zonas de la clave `zonas` de `herramientas/textos.json`.
