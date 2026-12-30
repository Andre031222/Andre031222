import json, math, os, re, sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FUENTE, ICONOS, DESTINO = sys.argv[1:4]
AQUI = os.path.dirname(os.path.abspath(__file__))
TEMAS = {
    "dark": {"fondo": "#000", "texto": "#fff", "tenue": "#a6a6a6", "borde": "#333", "lago": "#ff4fa0"},
    "light": {"fondo": "#fff", "texto": "#000", "tenue": "#595959", "borde": "#d4d4d4", "lago": "#c4006a"},
}


def fuente(peso, anchura):
    f = instantiateVariableFont(TTFont(FUENTE), {"wght": peso, "wdth": anchura})
    return f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm


GRUESA, MEDIA, NORMAL = fuente(780, 118), fuente(640, 100), fuente(420, 100)


def texto(frase, x, y, cuerpo, color, letra=NORMAL, ajuste=0):
    glifos, mapa, em = letra
    escala, trazos = cuerpo / em, []
    for signo in frase:
        nombre = mapa[ord(signo)]
        pluma = SVGPathPen(glifos, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
        glifos[nombre].draw(TransformPen(pluma, (escala, 0, 0, -escala, x, y)))
        trazos.append(pluma.getCommands())
        x += glifos[nombre].width * escala + ajuste * cuerpo
    return f'<path fill="{color}" d="{"".join(trazos)}"/>', x


def relieve(ancho, alto, centro, c):
    d = json.load(open(os.path.join(AQUI, "relieve.json")))
    cols, filas, alturas = d["columnas"], d["filas"], d["alturas"]
    angulo, salida = math.radians(-14), []
    for f in range(0, filas, 2):
        puntos, agua = [], []
        for k in range(0, cols):
            h = alturas[f * cols + k]
            x, z = (k / (cols - 1) - .5) * 1.3, f / (filas - 1) - .5
            xr, zr = x * math.cos(angulo) - z * math.sin(angulo), x * math.sin(angulo) + z * math.cos(angulo)
            e = 1 / (1.55 - zr * .62)
            puntos.append((ancho / 2 + xr * e * ancho * 1.32, centro + (zr * .62 - (max(h, 2900) - 3815) / 2000 * .2) * e * 470))
            agua.append(abs(h - 3815) <= 1)
        linea = "L".join(f"{x:.0f} {y:.1f}" for x, y in puntos)
        salida.append(f'<path d="M{linea}V{alto + 60}H{puntos[0][0]:.0f}Z" fill="{c["fondo"]}" stroke="{c["texto"]}"/>')
        k = 0
        while k < cols:
            fin = k
            while fin < cols and agua[fin]:
                fin += 1
            if fin - k >= 4:
                tramo = "L".join(f"{x:.0f} {y:.1f}" for x, y in puntos[k:fin])
                salida.append(f'<path d="M{tramo}" fill="none" stroke="{c["lago"]}" stroke-width="3"/>')
            k = max(fin, k + 1)
    return "".join(salida)


def guardar(nombre, tema, ancho, alto, titulo, cuerpo, fondo=True):
    c = TEMAS[tema]
    base = f'<rect width="{ancho}" height="{alto}" fill="{c["fondo"]}"/>' if fondo else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}" role="img" aria-label="{titulo}">'
           f'<defs><clipPath id="r"><rect width="{ancho}" height="{alto}"/></clipPath></defs><g clip-path="url(#r)">'
           f'{base}{cuerpo}</g></svg>')
    open(os.path.join(DESTINO, f"{nombre}-{tema}.svg"), "w").write(svg)


def portada(tema):
    c = TEMAS[tema]
    cuerpo = relieve(1200, 600, 420, c)
    cuerpo += texto("Andre", 48, 122, 104, c["texto"], GRUESA, -.035)[0]
    cuerpo += texto("Vilca-Solorzano", 48, 218, 104, c["texto"], GRUESA, -.035)[0]
    guardar("portada", tema, 1200, 600, "Andre Vilca-Solorzano", cuerpo)


PILA = [
    ("Languages", [("Rust", "rust"), ("Java", "openjdk"), ("C++", "cplusplus"), ("TypeScript", "typescript"), ("Python", "python"), ("R", "r")]),
    ("Backend", [("Node.js", "nodedotjs"), ("Spring Boot", "springboot"), (".NET", "dotnet"), ("Django", "django"), ("Laravel", "laravel"), ("PostgreSQL", "postgresql")]),
    ("Frontend", [("React", "react"), ("Next.js", "nextdotjs"), ("Svelte", "svelte"), ("Vue", "vuedotjs"), ("Vite", "vite"), ("Tailwind", "tailwindcss")]),
    ("Machine learning", [("PyTorch", "pytorch"), ("TensorFlow", "tensorflow"), ("scikit-learn", "scikitlearn"), ("OpenCV", "opencv"), ("pandas", "pandas"), ("Jupyter", "jupyter")]),
    ("Satellite and IoT", [("Earth Engine", "googleearthengine"), ("QGIS", "qgis"), ("NASA data", "nasa"), ("ESP32", "espressif"), ("Arduino", "arduino")]),
    ("Servers", [("Debian", "debian"), ("Arch Linux", "archlinux"), ("Nginx", "nginx"), ("Docker", "docker"), ("Git", "git"), ("Actions", "githubactions")]),
]


def pila(tema):
    c, y, cuerpo = TEMAS[tema], 0, ""
    for i, (grupo, piezas) in enumerate(PILA):
        if i:
            cuerpo += f'<path d="M0 {y}H1200" stroke="{c["borde"]}"/>'
        cuerpo += texto(grupo, 0, y + 45, 21, c["texto"], MEDIA)[0]
        for j, (nombre, icono) in enumerate(piezas):
            x = 210 + j * 166
            crudo = open(os.path.join(ICONOS, f"{icono}.svg")).read()
            trazo = re.search(r'<path d="([^"]+)"', crudo).group(1)
            cuerpo += f'<path transform="translate({x} {y + 26}) scale(1.08)" fill="{c["texto"]}" d="{trazo}"/>'
            cuerpo += texto(nombre, x + 36, y + 45, 19, c["tenue"])[0]
        y += 76
    guardar("pila", tema, 1200, y, "Tech stack", cuerpo, fondo=False)


os.makedirs(DESTINO, exist_ok=True)
for tema in TEMAS:
    portada(tema)
    pila(tema)
