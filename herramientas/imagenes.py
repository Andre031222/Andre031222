import json, math, os, sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FUENTE, DESTINO = sys.argv[1:3]
AQUI = os.path.dirname(os.path.abspath(__file__))
ICONOS, RESULTADOS, PERFIL = (json.load(open(os.path.join(AQUI, f"{n}.json"))) for n in ("iconos", "resultados", "perfil"))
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
    cuerpo += texto("Richar Andre", 48, 122, 104, c["texto"], GRUESA, -.035)[0]
    cuerpo += texto("Vilca Solorzano", 48, 218, 104, c["texto"], GRUESA, -.035)[0]
    guardar("portada", tema, 1200, 600, "Richar Andre Vilca Solorzano", cuerpo)


def pila(tema):
    c, y, cuerpo = TEMAS[tema], 0, ""
    for i, grupo in enumerate(PERFIL["herramientas"]):
        if i:
            cuerpo += f'<path d="M0 {y}H1200" stroke="{c["borde"]}"/>'
        cuerpo += texto(grupo["nombre"]["en"], 0, y + 45, 21, c["texto"], MEDIA)[0]
        x = 260
        for clave in grupo["piezas"]:
            nombre = PERFIL["nombres"][clave]
            largo = texto(nombre, 0, 0, 19, "")[1] + 34
            if x + largo > 1200:
                x, y = 260, y + 44
            cuerpo += f'<path transform="translate({x} {y + 26}) scale(1.04)" fill="{c["texto"]}" d="{ICONOS[clave]}"/>'
            cuerpo += texto(nombre, x + 34, y + 45, 19, c["tenue"])[0]
            x += largo + 30
        y += 76
    guardar("pila", tema, 1200, y, "Tech stack", cuerpo, fondo=False)


SOBRE = "M2 4h20v16H2zm2.6 2L12 11.6 19.4 6zM4 7.9V18h16V7.9l-8 6z"
GLOBO = "M12 1a11 11 0 1 0 0 22 11 11 0 0 0 0-22zm-1 2.6V8H8.3C8.9 6 9.9 4.400 11 3.600zm2 0c1.100.8 2.100 2.400 2.700 4.400H13zM6.200 8H4.100a9 9 0 0 1 3.300-3.700A13 13 0 0 0 6.200 8zm11.600 0a13 13 0 0 0-1.200-3.700A9 9 0 0 1 19.900 8zM3.200 10h2.700a20 20 0 0 0 0 4H3.200a9 9 0 0 1 0-4zm4.700 0H11v4H7.900a18 18 0 0 1 0-4zm5.100 0h3.100a18 18 0 0 1 0 4H13zm5.100 0h2.700a9 9 0 0 1 0 4h-2.700a20 20 0 0 0 0-4zM4.100 16h2.100c.3 1.400.7 2.700 1.200 3.700A9 9 0 0 1 4.100 16zm4.200 0H11v4.400c-1.100-.8-2.100-2.400-2.700-4.400zm4.700 0h2.700c-.6 2-1.600 3.600-2.700 4.400zm4.800 0h2.100a9 9 0 0 1-3.300 3.700c.5-1 .9-2.300 1.200-3.700z"
FICHA = "M3 4h18v16H3zm2 2v12h14V6zm2 2h4v4H7zm6 0h4v2h-4zm0 3h4v2h-4zm-6 3h10v2H7z"
BOTONES = [("web", "ginit.dev", GLOBO), ("investigacion", "Research email", SOBRE), ("personal", "Personal email", SOBRE), ("orcid", "ORCID", None),
           ("scopus", "Scopus", None), ("wos", "Web of Science", None), ("researchgate", "ResearchGate", None), ("linkedin", "LinkedIn", None), ("cti", "CTI Vitae", FICHA)]


def botones(tema):
    c = TEMAS[tema]
    for clave, nombre, dibujo in BOTONES:
        relleno, tinta = (c["lago"], c["fondo"]) if clave == "web" else ("none", c["texto"])
        ancho = round(texto(nombre, 0, 0, 16, "", MEDIA)[1]) + 58
        cuerpo = (f'<rect x="1" y="1" width="{ancho - 2}" height="38" fill="{relleno}" stroke="{c["lago"] if clave == "web" else c["texto"]}" stroke-width="1.5"/>'
                  f'<path transform="translate(14 11) scale(.75)" fill="{tinta}" fill-rule="evenodd" d="{dibujo or ICONOS[clave]}"/>')
        cuerpo += texto(nombre, 42, 25.5, 16, tinta, MEDIA)[0]
        guardar(f"boton-{clave}", tema, ancho, 40, nombre, cuerpo, fondo=False)


def resultados(tema):
    c, cuerpo = TEMAS[tema], ""
    x0, x1, y0, y1 = 64, 500, 520, 84
    px = lambda v: x0 + (v + .5) / 1.5 * (x1 - x0)
    py = lambda v: y0 - (max(v, -.5) + .5) / 1.5 * (y0 - y1)
    cuerpo += texto("Random tests make maps look better", 0, 28, 25, c["texto"], MEDIA)[0]
    cuerpo += texto("422 comparisons from the meta-analysis", 0, 56, 17, c["tenue"])[0]
    for v in (-.5, 0, .5, 1):
        cuerpo += f'<path d="M{x0} {py(v):.1f}H{x1}" stroke="{c["borde"]}"/>'
        cuerpo += texto(f"{v:.1f}", x0 - 40, py(v) + 5, 15, c["tenue"])[0] + texto(f"{v:.1f}", px(v) - 12, y0 + 24, 15, c["tenue"])[0]
    for a, b, *_ in RESULTADOS["comparaciones"]:
        cuerpo += f'<circle cx="{px(a):.1f}" cy="{py(b):.1f}" r="4" fill="{c["lago"] if a > b else c["tenue"]}" fill-opacity=".6"/>'
    cuerpo += f'<path d="M{px(-.5):.1f} {py(-.5):.1f}L{px(1):.1f} {py(1):.1f}" stroke="{c["texto"]}" stroke-width="1.5"/>'
    cuerpo += texto("R\u00b2 with a random test (across), in new places (up)", x0, y0 + 54, 16, c["tenue"])[0]
    e0, e1, arriba = 770, 1180, 104
    ex = lambda v: e0 + (v - .3) / .5 * (e1 - e0)
    cuerpo += texto("Linear regression wins in 9 of 11 places", 620, 28, 25, c["texto"], MEDIA)[0]
    x = 620
    for marca, nombre in enumerate(("Linear regression", "Random forest", "Neural network", "Average")):
        cuerpo += simbolo(marca, x + 6, 50, c)
        x = texto(nombre, x + 18, 56, 16, c["tenue"])[1] + 18
        cuerpo += texto(nombre, x - 18 - texto(nombre, 0, 0, 16, "")[1], 56, 16, c["tenue"])[0]
    for v in (.3, .4, .5, .6, .7, .8):
        cuerpo += f'<path d="M{ex(v):.1f} 84V{y0}" stroke="{c["borde"]}"/>' + texto(f"{v:.1f}", ex(v) - 11, y0 + 24, 15, c["tenue"])[0]
    for i, e in enumerate(sorted(RESULTADOS["estaciones"], key=lambda e: e["mlr"])):
        y, valores = arriba + i * 39.5, (e["mlr"], e["rf"], e["mlp"], e["clima"])
        cuerpo += texto(e["nombre"], 620, y + 6, 17, c["texto"])[0]
        cuerpo += f'<path d="M{ex(min(valores)):.1f} {y}H{ex(max(valores)):.1f}" stroke="{c["tenue"]}"/>'
        cuerpo += "".join(simbolo(k, ex(valores[k]), y, c) for k in (3, 1, 2, 0))
    cuerpo += texto("Error of next month's temperature forecast, in \u00b0C", 770, y0 + 54, 16, c["tenue"])[0]
    guardar("resultados", tema, 1200, 590, "Results from two studies", cuerpo, fondo=False)


def simbolo(marca, x, y, c):
    return (f'<circle cx="{x:.1f}" cy="{y}" r="6.5" fill="{c["lago"]}"/>',
            f'<circle cx="{x:.1f}" cy="{y}" r="5" fill="{c["fondo"]}" stroke="{c["texto"]}" stroke-width="2"/>',
            f'<rect x="{x - 4.5:.1f}" y="{y - 4.5}" width="9" height="9" fill="{c["texto"]}"/>',
            f'<path d="M{x:.1f} {y - 7}v14" stroke="{c["texto"]}" stroke-width="2"/>')[marca]


os.makedirs(DESTINO, exist_ok=True)
for tema in TEMAS:
    portada(tema)
    pila(tema)
    botones(tema)
    resultados(tema)
