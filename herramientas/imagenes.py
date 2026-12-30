import base64, json, math, os, random, sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FUENTE, DESTINO = sys.argv[1:3]
AQUI = os.path.dirname(os.path.abspath(__file__))
LOGOS = os.path.join(AQUI, "..", "imagenes", "logos")
ICONOS, COLORES, RESULTADOS, PERFIL, TEXTOS, TERRENO = (
    json.load(open(os.path.join(AQUI, f"{n}.json"))) for n in ("iconos", "colores", "resultados", "perfil", "textos", "relieve"))
RETRATO = base64.b64encode(open(os.path.join(AQUI, "retrato.webp"), "rb").read()).decode()
TEMAS = {
    "dark": dict(fondo="#050507", panel="#101015", borde="#2c2b33", guia="#2c2b33", texto="#ffffff", tenue="#b4b1bb",
                 amarillo="#ffc20e", rojo="#ff5a36", cobalto="#7385ff", violeta="#c07be0", sobre="#15171e"),
    "light": dict(fondo="#f7f0e4", panel="#fffaf0", borde="#e2d5bf", guia="#e6dbc8", texto="#15171e", tenue="#5d5a55",
                  amarillo="#e87a16", rojo="#c8371b", cobalto="#2338d6", violeta="#8a4aa8", sobre="#ffffff"),
}
TELA = dict(a="#ffc20e", r="#c8371b", c="#2338d6", b="#f7f0e4", n="#15171e")
SOBRE = "M2 4h20v16H2zm2.6 2L12 11.6 19.4 6zM4 7.9V18h16V7.9l-8 6z"
FICHA = "M3 4h18v16H3zm2 2v12h14V6zm2 2h4v4H7zm6 0h4v2h-4zm0 3h4v2h-4zm-6 3h10v2H7z"
MIRA = "M12 1l2.500 8.500L23 12l-8.500 2.500L12 23l-2.500-8.500L1 12l8.500-2.500z"


def fuente(peso, anchura):
    f = instantiateVariableFont(TTFont(FUENTE), {"wght": peso, "wdth": anchura})
    return f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm


def fija(archivo):
    f = TTFont(os.path.join(AQUI, archivo))
    return f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm


GRUESA, MEDIA, NORMAL, MONO = fuente(780, 118), fuente(660, 104), fuente(430, 100), fija("mono.woff2")


def texto(frase, x, y, cuerpo, color, letra=NORMAL, ajuste=0, ancla="i"):
    glifos, mapa, em = letra
    escala, trazos = cuerpo / em, []
    if ancla != "i":
        largo = medir(frase, cuerpo, letra, ajuste)
        x -= largo if ancla == "f" else largo / 2
    for signo in frase:
        nombre = mapa[ord(signo)]
        pluma = SVGPathPen(glifos, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
        glifos[nombre].draw(TransformPen(pluma, (escala, 0, 0, -escala, x, y)))
        trazos.append(pluma.getCommands())
        x += glifos[nombre].width * escala + ajuste * cuerpo
    return f'<path fill="{color}" d="{"".join(trazos)}"/>'


def medir(frase, cuerpo, letra=NORMAL, ajuste=0):
    glifos, mapa, em = letra
    return sum(glifos[mapa[ord(s)]].width * cuerpo / em + ajuste * cuerpo for s in frase)


def parrafo(frase, x, y, cuerpo, color, ancho, salto):
    linea, salida = "", ""
    for palabra in frase.split() + [None]:
        prueba = f"{linea} {palabra}".strip() if palabra else None
        if prueba is None or medir(prueba, cuerpo) > ancho:
            salida += texto(linea, x, y, cuerpo, color)
            y += salto
            linea = palabra
        else:
            linea = prueba
    return salida


def panel(x, y, ancho, alto, c, radio=16):
    return f'<rect x="{x + .75}" y="{y + .75}" width="{ancho - 1.5}" height="{alto - 1.5}" rx="{radio}" fill="{c["panel"]}" stroke="{c["borde"]}" stroke-width="1.5"/>'


def claridad(color):
    partes = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (p / 12.92 if p <= .04045 else ((p + .055) / 1.055) ** 2.4 for p in partes)
    return .2126 * r + .7152 * g + .0722 * b


def marca(clave, tema):
    color = COLORES.get(clave, "#8a8f96")
    luz, fondo = claridad(color), claridad(TEMAS[tema]["panel"])
    contraste = (max(luz, fondo) + .05) / (min(luz, fondo) + .05)
    return color if contraste >= 3 else TEMAS[tema]["texto"]


def mezclar(a, b, t):
    canal = lambda i: round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t)
    return "#" + "".join(f"{canal(i):02x}" for i in (1, 3, 5))


def tela(nombre, celda):
    anillos, cuadros = "bbraacnr", ""
    for y in range(9):
        for x in range(16):
            tono = anillos[min(abs(x - 8) + abs(y - 4), 7)]
            cuadros += f'<rect x="{x * celda}" y="{y * celda}" width="{celda + .3}" height="{celda + .3}" fill="{TELA[tono]}"/>'
    return f'<pattern id="{nombre}" width="{16 * celda}" height="{9 * celda}" patternUnits="userSpaceOnUse">{cuadros}</pattern>'


def guardar(nombre, tema, ancho, alto, titulo, cuerpo, defs="", estilo=""):
    quieto = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}" role="img" aria-label="{titulo}">'
           f'{f"<style>{estilo}{quieto}</style>" if estilo else ""}{f"<defs>{defs}</defs>" if defs else ""}{cuerpo}</svg>')
    open(os.path.join(DESTINO, f"{nombre}-{tema}.svg"), "w").write(svg)


def relieve(tema, ancho, centro, base):
    cols, filas, alturas = TERRENO["columnas"], TERRENO["filas"], TERRENO["alturas"]
    angulo, salida = math.radians(-14), ""
    lejos, cerca = ("#1b1a4e", "#060609") if tema == "dark" else ("#f6c48c", "#b8431c")
    borde_lejos, borde_cerca = ("#ffab5e", "#4d6bff") if tema == "dark" else ("#fff3df", "#ffd9a8")
    for f in range(0, filas, 2):
        t, puntos, agua = f / (filas - 1), [], []
        for k in range(cols):
            h = alturas[f * cols + k]
            x, z = (k / (cols - 1) - .5) * 1.3, t - .5
            xr, zr = x * math.cos(angulo) - z * math.sin(angulo), x * math.sin(angulo) + z * math.cos(angulo)
            e = 1 / (1.55 - zr * .62)
            puntos.append((ancho / 2 + xr * e * ancho * 1.32, centro + (zr * .62 - (max(h, 3000) - 3815) / 2000 * .3) * e * 440))
            agua.append(abs(h - 3815) <= 1)
        linea = "L".join(f"{x:.0f} {y:.1f}" for x, y in puntos)
        salida += (f'<path d="M{linea}V{base}H{puntos[0][0]:.0f}Z" fill="{mezclar(lejos, cerca, t)}" '
                   f'stroke="{mezclar(borde_lejos, borde_cerca, t)}" stroke-width="1.2" stroke-opacity="{.85 if tema == "dark" else .7}"/>')
        k = 0
        while k < cols:
            fin = k
            while fin < cols and agua[fin]:
                fin += 1
            if fin - k >= 4:
                tramo = "L".join(f"{x:.0f} {y:.1f}" for x, y in puntos[k:fin])
                salida += f'<path class="agua" style="animation-delay:-{f % 7 * .7:.1f}s" d="M{tramo}" fill="none" stroke="{"#ffc20e" if tema == "dark" else "#2338d6"}" stroke-width="4" stroke-linecap="round"/>'
            k = max(fin, k + 1)
    return salida


def persona(x, y, tema):
    borde = "#ffc20e" if tema == "dark" else "#fff3df"
    poncho = TELA["r"] if tema == "dark" else TELA["c"]
    return (f'<g transform="translate({x} {y})"><path id="poncho" d="M-74 0C-70-58-48-100-18-110H18C48-100 70-58 74 0Z" fill="{poncho}" stroke="{borde}" stroke-width="2.500"/>'
            f'<path d="M-72-12C-70-28-66-42-61-55H61C66-42 70-28 72-12Z" fill="url(#hilo)"/>'
            f'<path d="M0-110V-55M0-12V0" stroke="{TELA["n"]}" stroke-width="2" opacity=".5"/>'
            f'<circle cy="-126" r="18" fill="{TELA["n"]}"/>'
            f'<path d="M-22-122C-24-162 24-162 22-122L27-96 14-112H-14L-27-96Z" fill="{TELA["a"]}" stroke="{TELA["n"]}" stroke-width="2"/>'
            f'<path d="M-21-131H21" stroke="{TELA["c"]}" stroke-width="7"/><path d="M-20-141H20" stroke="{TELA["r"]}" stroke-width="4"/>'
            f'<circle cy="-155" r="7" fill="{TELA["r"]}"/></g>')


def estacion(x, y, c):
    return (f'<g transform="translate({x} {y})" stroke="{c["texto"]}" stroke-width="3" fill="none"><path d="M0 0V-150M0-28L-20 0M0-28L20 0M-26-118H0"/>'
            f'<path d="M-44-132L-22-104" stroke="{TELA["c"]}" stroke-width="9"/><rect x="-9" y="-88" width="18" height="24" rx="3" fill="{TELA["b"]}" stroke-width="2"/>'
            f'<g transform="translate(0 -152)"><g class="gira"><path d="M-22 0H22"/><circle cx="-24" r="6" fill="{TELA["r"]}" stroke="none"/><circle cx="24" r="6" fill="{TELA["a"]}" stroke="none"/></g></g></g>')


def cara(puntos, relleno, extra=""):
    return f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in puntos)}Z" fill="{relleno}"{extra}/>'


def satelite():
    azar = random.Random(7)
    giro, vuelco = math.radians(-32), math.radians(20)

    def ver(x, y, z):
        x, z = x * math.cos(giro) - z * math.sin(giro), x * math.sin(giro) + z * math.cos(giro)
        return x, y * math.cos(vuelco) + z * math.sin(vuelco)

    def lamina(origen, u, v, n, m, tonos):
        def punto(i, j):
            a, b = i / n, j / m
            if 0 < i < n:
                a += azar.uniform(-.3, .3) / n
            if 0 < j < m:
                b += azar.uniform(-.3, .3) / m
            return ver(*(origen[k] + u[k] * a + v[k] * b for k in range(3)))
        malla, salida = [[punto(i, j) for j in range(m + 1)] for i in range(n + 1)], ""
        for i in range(n):
            for j in range(m):
                q = malla[i][j], malla[i + 1][j], malla[i + 1][j + 1], malla[i][j + 1]
                for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                    tono = azar.choice(tonos)
                    salida += cara(tri, tono, f' stroke="{tono}" stroke-width=".6"')
        return salida

    dibujo = ""
    brazo = [ver(30, y, 0) for y in (-8, 8)], ver(62, 0, 0)
    dibujo += f'<path d="M{brazo[0][0][0]:.1f} {brazo[0][0][1]:.1f}L{brazo[1][0]:.1f} {brazo[1][1]:.1f}L{brazo[0][1][0]:.1f} {brazo[0][1][1]:.1f}" fill="none" stroke="#c9cedb" stroke-width="3"/>'
    for ala in range(3):
        x = 62 + ala * 82
        esquinas = [ver(a, b * .8, -b * .6) for a, b in ((x, -40), (x + 78, -40), (x + 78, 40), (x, 40))]
        dibujo += cara([(px + 1.5, py + 4) for px, py in esquinas], "#7d8598") + cara(esquinas, "url(#celda)", ' stroke="#dfe4f2" stroke-width="2"')
        rejas = ""
        for k in range(1, 8):
            (x1, y1), (x2, y2) = (ver(x + k * 78 / 8, b * .8, -b * .6) for b in (-40, 40))
            rejas += f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"
        for k in range(1, 6):
            b = -40 + k * 80 / 6
            (x1, y1), (x2, y2) = (ver(a, b * .8, -b * .6) for a in (x, x + 78))
            rejas += f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"
        dibujo += f'<path d="{rejas}" stroke="#93aaff" stroke-width=".8" opacity=".7"/>'
    borde = [ver(a, b * .8, -b * .6) for a, b in ((62, -40), (304, -40), (304, 40), (62, 40))]
    recorte = "L".join(f"{x:.1f} {y:.1f}" for x, y in borde)
    dibujo += f'<clipPath id="ala"><path d="M{recorte}Z"/></clipPath><g clip-path="url(#ala)"><path class="reflejo" d="M-30-90H14L-26 190H-70Z" fill="#fff" opacity=".34"/></g>'
    oro = ("#ffd34d", "#f4b01c", "#ffe9a3", "#d98c10", "#ffc62e", "#b86a0a")
    sombra = ("#a35c0c", "#7c430a", "#c67a12", "#8f4f0a", "#5e3208")
    dibujo += lamina((-30, -46, 30), (60, 0, 0), (0, 92, 0), 5, 7, oro)
    lado = 30 if ver(30, 0, 30)[0] < ver(30, 0, -30)[0] else -30
    dibujo += lamina((lado, -46, 30), (0, 0, -60), (0, 92, 0), 4, 7, sombra)
    dibujo += lamina((-30, -46, 30), (60, 0, 0), (0, 0, -60), 5, 3, ("#fff0c2", "#ffdf80", "#ffd34d")) if vuelco < 0 else ""
    marco = [ver(*q) for q in ((-30, -46, 30), (30, -46, 30), (30, 46, 30), (-30, 46, 30))]
    dibujo += cara(marco, "none", ' stroke="#fff3cf" stroke-width="1.500" opacity=".8"')
    x, y = ver(-2, -12, 30)
    dibujo += (f'<g transform="translate({x:.1f} {y:.1f})"><ellipse rx="21" ry="23" fill="#e9edf7"/><ellipse rx="17" ry="19" fill="#0a0d1f"/><ellipse rx="13" ry="15" fill="url(#lente)"/><ellipse cx="-4" cy="-6" rx="4" ry="3" fill="#fff" opacity=".85"/></g>')
    x, y = ver(0, 46, 8)
    dibujo += f'<path d="M{x - 15:.1f} {y - 1:.1f}H{x + 15:.1f}L{x + 11:.1f} {y + 17:.1f}H{x - 11:.1f}Z" fill="#dfe4f2" stroke="#7d8598"/><ellipse cx="{x:.1f}" cy="{y + 17:.1f}" rx="11" ry="4" fill="#1a2140"/>'
    x, y = ver(-20, -46, 0)
    dibujo += f'<path d="M{x:.1f} {y:.1f}v-24" stroke="#c9cedb" stroke-width="2.500"/><path d="M{x - 15:.1f} {y - 33:.1f}Q{x:.1f} {y - 15:.1f} {x + 15:.1f} {y - 33:.1f}Z" fill="#f2f4fa" stroke="#7d8598"/><circle class="luz" cx="{x:.1f}" cy="{y - 38:.1f}" r="3.500" fill="#ff1428"/>'
    return dibujo


def astro(x, y, r, noche):
    azar = random.Random(11)
    dibujo = f'<circle cx="{x}" cy="{y}" r="{r * 2.5:.0f}" fill="url(#halo)"/><circle cx="{x}" cy="{y}" r="{r}" fill="url(#esfera)"/>'
    if not noche:
        return dibujo
    dibujo += f'<clipPath id="disco"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath><g clip-path="url(#disco)"><g fill="#8b7f77" opacity=".5" filter="url(#difuso)">'
    for dx, dy, rx, ry in ((-.35, -.38, .34, .26), (.12, -.42, .22, .18), (.36, -.16, .2, .24), (-.46, .08, .28, .36), (-.1, .22, .22, .16), (.5, .16, .12, .16)):
        dibujo += f'<ellipse cx="{x + dx * r:.0f}" cy="{y + dy * r:.0f}" rx="{rx * r:.0f}" ry="{ry * r:.0f}"/>'
    dibujo += "</g>"
    for _ in range(34):
        a, d, k = azar.uniform(0, 6.28), azar.uniform(0, .92) ** .6 * r * .95, azar.choice((1.5, 2, 2.6, 4, 6))
        cx, cy = x + math.cos(a) * d, y + math.sin(a) * d
        dibujo += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{k}" fill="#776c66" opacity=".45"/><circle cx="{cx + k * .3:.1f}" cy="{cy + k * .3:.1f}" r="{k * .8:.1f}" fill="#fff6e0" opacity=".55"/>'
    return dibujo + f'</g><circle cx="{x}" cy="{y}" r="{r}" fill="url(#penumbra)"/>'


def zona(n, x, y, tono, nombre, detalle, sensor):
    espera = (-15, -10, -5)[n]
    izquierda, derecha = x - 66, x + 66
    dibujo = f'<g class="zona z{n}" style="animation-delay:{espera}s"><path d="M{sensor[0] - 5} {sensor[1]}L{izquierda} {y}L{x - 52} {y + 32}H{x + 84}L{derecha} {y}L{sensor[0] + 5} {sensor[1]}Z" fill="url(#haz{n})"/>'
    for f in range(3):
        for k in range(6):
            cx, cy = izquierda + k * 22 + f * 7, y + f * 11
            dibujo += f'<path class="celda" style="animation-delay:{espera + (f * 6 + k) * .11:.2f}s" d="M{cx} {cy}h20l6 9h-20Z" fill="{tono}" fill-opacity="{(.95, .6, .8, .45)[(k * 5 + f * 3 + n) % 4]}"/>'
    largo = max(medir(nombre, 17, MEDIA), medir(detalle, 14, MONO)) + 26
    lx = min(derecha + 26, 1186 - largo)
    ly = y + 24 if n == 1 else y - 22
    if n == 1:
        lx = x - largo - 78
    dibujo += (f'<path d="M{izquierda - 8} {y + 2}V{y - 8}h12M{derecha + 4} {y - 8}h12v10" fill="none" stroke="#fff" stroke-width="2.500"/>'
               f'<rect x="{lx:.0f}" y="{ly}" width="{largo:.0f}" height="50" rx="7" fill="#050507" opacity=".88"/><path d="M{lx:.0f} {ly + 9}v32" stroke="{tono}" stroke-width="5"/>'
               + texto(nombre, lx + 14, ly + 21, 17, "#ffffff", MEDIA) + texto(detalle, lx + 14, ly + 40, 14, "#dfe4f2", MONO))
    return dibujo + "</g>"


def portada(tema, idioma):
    c, t, ancho, alto, azar = TEMAS[tema], TEXTOS[idioma], 1200, 660, random.Random(2026)
    noche = tema == "dark"
    zonas = ("#27c4ff", "#2ff0c0", "#ffffff") if noche else ("#0a7dff", "#00a88a", "#ffffff")
    cielo = [("0", "#030305"), (".3", "#070a24"), (".5", "#1c2c9c"), (".62", "#f0701f"), ("1", "#ffc20e")] if noche else [("0", "#fbf5ea"), (".5", "#fde2b8"), ("1", "#f79a4a")]
    defs = ('<linearGradient id="cielo" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{k}"/>' for o, k in cielo) + "</linearGradient>"
            f'<radialGradient id="halo"><stop offset="0" stop-color="{"#ffc20e" if noche else "#ffffff"}" stop-opacity=".55"/><stop offset="1" stop-color="#ffc20e" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="estela"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
            + "".join(f'<linearGradient id="haz{n}" x2="0" y2="1"><stop offset="0" stop-color="{k}" stop-opacity=".75"/><stop offset="1" stop-color="{k}" stop-opacity=".12"/></linearGradient>' for n, k in enumerate(zonas))
            + '<linearGradient id="celda" x2="1" y2="1"><stop offset="0" stop-color="#3d5bff"/><stop offset=".5" stop-color="#1629a8"/><stop offset="1" stop-color="#0a1250"/></linearGradient>'
            '<radialGradient id="lente" cx=".35" cy=".3"><stop offset="0" stop-color="#7fd8ff"/><stop offset=".5" stop-color="#2338d6"/><stop offset="1" stop-color="#060a2a"/></radialGradient>'
            '<filter id="difuso"><feGaussianBlur stdDeviation="4"/></filter>'
            '<radialGradient id="penumbra" cx=".32" cy=".34" r=".78"><stop offset=".5" stop-color="#030305" stop-opacity="0"/><stop offset="1" stop-color="#030305" stop-opacity=".85"/></radialGradient>'
            + ('<radialGradient id="esfera" cx=".35" cy=".35"><stop offset="0" stop-color="#fffbee"/><stop offset="1" stop-color="#e3cf9f"/></radialGradient>' if noche else '<radialGradient id="esfera" cx=".4" cy=".35"><stop offset="0" stop-color="#ffd34d"/><stop offset=".6" stop-color="#ff8a1f"/><stop offset="1" stop-color="#e8431a"/></radialGradient>')
            + f'<clipPath id="marco"><rect width="{ancho}" height="{alto}" rx="22"/></clipPath>' + tela("tejido", 4.5) + tela("hilo", 3.6))
    estilo = ("@keyframes brilla{50%{opacity:.15}}@keyframes agua{50%{opacity:.35}}@keyframes zona{0%,1%{opacity:0}4%,30%{opacity:1}33.300%,100%{opacity:0}}@keyframes reflejo{0%,55%{transform:translateX(0)}90%,100%{transform:translateX(420px)}}"
              "@keyframes flota{50%{transform:translate(0,-7px) rotate(1.200deg)}}@keyframes orbita{to{stroke-dashoffset:-120}}"
              "@keyframes cae{0%,86%{transform:translate(0,0);opacity:0}88%{opacity:1}96%,100%{transform:translate(-420px,190px);opacity:0}}"
              "@keyframes gira{50%{transform:scaleX(-1)}}@keyframes sube{from{transform:translateY(70px);opacity:0}}@keyframes nube{50%{transform:translateX(46px)}}"
              ".e{animation:brilla 4s infinite}.agua{animation:agua 5s ease-in-out infinite}.zona,.celda{opacity:0;animation:zona 15s linear infinite}.z0,.z0 .celda{opacity:1}.reflejo{animation:reflejo 9s ease-in-out infinite}.luz{animation:brilla 1s steps(1) infinite}.orbita{animation:orbita 8s linear infinite}.cursor{animation:brilla 1.200s steps(1) infinite}"
              ".sat{animation:flota 9s ease-in-out infinite}.met{opacity:0;animation:cae 11s infinite}.gira{animation:gira 1.400s ease-in-out infinite}.astro{animation:sube 2.200s -.8s ease-out both}.nube{animation:nube 24s ease-in-out infinite}")
    dibujo = f'<rect width="{ancho}" height="{alto}" fill="url(#cielo)"/>'
    if noche:
        for i in range(170):
            x, y, r = azar.uniform(0, ancho), azar.uniform(0, 1) ** 1.4 * 340, azar.choice((.8, 1, 1.2, 1.8))
            if (y > 40 and y < 205 and x < 770) or (y > 200 and x < 440):
                continue
            viva = f' class="e" style="animation-delay:-{azar.uniform(0, 4):.1f}s"' if i % 3 == 0 else ""
            dibujo += f'<circle{viva} cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{"#ffe9a8" if i % 7 == 0 else "#fff"}" opacity="{azar.uniform(.45, 1):.2f}"/>'
        dibujo += '<g class="met"><path d="M1010 40L1130-14" stroke="url(#estela)" stroke-width="3" stroke-linecap="round"/></g>'
    else:
        for x, y, e in ((520, 40, .8), (1000, 300, .8), (560, 300, .6)):
            dibujo += f'<g class="nube"><path transform="translate({x} {y}) scale({e})" d="M0 0H150M24-16H120M-30 16H96" stroke="#fff" stroke-width="13" stroke-linecap="round" opacity=".8"/></g>'
    dibujo += '<g class="astro">' + astro(1088, 112, 74, noche) + "</g>"
    dibujo += f'<path class="orbita" d="M850-20C790 170 900 300 1230 246" fill="none" stroke="{"#ffc20e" if noche else "#15171e"}" stroke-width="1.500" stroke-dasharray="3 9" opacity=".6"/>'
    dibujo += relieve(tema, ancho, 455, alto)
    for n, (x, y) in enumerate(((640, 446), (1062, 372), (470, 420))):
        dibujo += zona(n, x, y, zonas[n], *t["zonas"][n], (850, 306))
    dibujo += f'<g class="sat" style="transform-origin:850px 240px"><g transform="translate(850 240) rotate(-9)">{satelite()}</g></g>'
    dibujo += texto(t["nombre"][0], 52, 112, 82, c["texto"], GRUESA, -.03) + texto(t["nombre"][1], 52, 190, 82, c["texto"], GRUESA, -.03)
    tinta = c["amarillo"] if noche else c["rojo"]
    for i, (linea, detalle) in enumerate(t["lineas"]):
        y = 222 + i * 58
        dibujo += (f'<path d="M54 {y}V{y + 44}" stroke="{(tinta, c["cobalto"])[i]}" stroke-width="6"/>'
                   + texto(linea, 74, y + 19, 25, c["texto"], MEDIA) + texto(detalle, 74, y + 42, 17, c["texto"], MONO))
    dibujo += texto(t["lugar"], 54, 366, 17, c["texto"], MONO) + f'<rect class="cursor" x="{60 + medir(t["lugar"], 17, MONO):.0f}" y="352" width="9" height="18" fill="{tinta}"/>'
    dibujo += estacion(1128, 622, dict(texto=TELA["b"])) + persona(990, 622, tema)
    dibujo += f'<rect y="619" width="{ancho}" height="41" fill="url(#tejido)"/><path d="M0 619H{ancho}" stroke="{TELA["a"]}" stroke-width="3"/>'
    guardar(f"portada-{idioma}", tema, ancho, alto, t["portada"], f'<g clip-path="url(#marco)">{dibujo}</g>', defs, estilo)


def terminal(tema, idioma):
    c, t, ancho, alto = TEMAS[tema], TEXTOS[idioma]["terminal"], 1200, 700
    dibujo = panel(0, 0, ancho, alto, c) + f'<path d="M1 46H1199" stroke="{c["borde"]}" stroke-width="1.500"/>'
    for i, tono in enumerate(("rojo", "amarillo", "cobalto")):
        dibujo += f'<rect x="{24 + i * 24}" y="17" width="13" height="13" rx="3" fill="{c[tono]}"/>'
    dibujo += texto("~/andre031222", 600, 29, 16, c["tenue"], MONO, ancla="m")
    noche = tema == "dark"
    dibujo += (f'<g clip-path="url(#visor)"><rect x="24" y="70" width="496" height="606" fill="url(#fondo)"/><g fill="none" stroke="#ffc20e" opacity="{.5 if noche else .9}"><circle cx="272" cy="300" r="222" stroke-width="1.500" stroke-dasharray="3 9"/><circle cx="272" cy="300" r="240" stroke-width="3" stroke-dasharray="150 227"/></g>'
               f'<image href="data:image/webp;base64,{RETRATO}" x="24" y="70" width="496" height="606"/><rect x="24" y="70" width="496" height="606" fill="url(#lineas)"/>'
               '<g class="lee"><rect x="24" y="-40" width="496" height="110" fill="url(#pasada)"/><rect x="24" y="64" width="496" height="12" fill="#ff1428" opacity=".35"/><rect x="24" y="68.500" width="496" height="3" fill="#ff2a3c"/></g></g>'
               f'<path d="M24 100V70H54M490 70H520V100M520 646V676H490M54 676H24V646" fill="none" stroke="{c["amarillo"]}" stroke-width="3"/>')
    y, hasta = 84, 1170
    for n, (titulo, pares) in enumerate(t["bloques"]):
        tono = c[("amarillo", "rojo", "cobalto")[n]]
        x = 556 + medir(titulo, 19, MONO) + 14
        dibujo += texto(titulo, 556, y, 19, tono, MONO) + f'<path d="M{x:.0f} {y - 6}H{hasta}" stroke="{tono}" stroke-width="1.500" opacity=".6"/>'
        y += 31
        for clave, valor in pares:
            desde, fin = 556 + medir(clave, 17, MONO) + 10, hasta - medir(valor, 17, MONO) - 10
            dibujo += ('<g>' + texto(clave, 556, y, 17, c["tenue"], MONO) + texto(valor, hasta, y, 17, c["texto"], MONO, ancla="f")
                       + f'<path d="M{desde:.0f} {y - 4}H{fin:.0f}" stroke="{c["tenue"]}" stroke-width="1.500" stroke-dasharray="1.500 8" opacity=".6"/></g>')
            y += 31
        y += 21
    dibujo += f'<rect class="cursor" x="556" y="{y - 26}" width="10" height="20" fill="{c["amarillo"]}"/>'
    defs = (f'<radialGradient id="fondo" cy=".4"><stop offset="0" stop-color="{"#2338d6" if noche else "#ffe3a0"}" stop-opacity="{.55 if noche else 1}"/><stop offset="1" stop-color="{"#0a0e3a" if noche else "#f7e3bd"}" stop-opacity="{.35 if noche else .5}"/></radialGradient>'
            '<pattern id="lineas" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.300" fill="#050507" opacity=".26"/></pattern>'
            '<linearGradient id="pasada" x2="0" y2="1"><stop offset="0" stop-color="#ff1428" stop-opacity="0"/><stop offset="1" stop-color="#ff1428" stop-opacity=".5"/></linearGradient>'
            '<clipPath id="visor"><rect x="24" y="70" width="496" height="606"/></clipPath>')
    guardar(f"terminal-{idioma}", tema, ancho, alto, t["titulo"], dibujo, defs,
            "@keyframes lee{0%{transform:translateY(0)}70%,100%{transform:translateY(730px)}}@keyframes late{50%{opacity:0}}.lee{animation:lee 7s linear infinite}.cursor{animation:late 1.200s steps(1) infinite}")


def logros(tema, idioma):
    c, t, ancho, alto = TEMAS[tema], TEXTOS[idioma]["logros"], 1200, 270
    defs, dibujo = '<linearGradient id="b"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><clipPath id="h"><path d="M0-50L43-25V25L0 50L-43 25V-25Z"/></clipPath>', ""
    for clave, m in METALES.items():
        defs += f'<linearGradient id="{clave}" x2="1" y2="1"><stop offset="0" stop-color="{m[0]}"/><stop offset=".45" stop-color="{m[1]}"/><stop offset=".6" stop-color="{m[2]}"/><stop offset="1" stop-color="{m[3]}"/></linearGradient>'
    for g, (grupo, piezas) in enumerate(t["grupos"]):
        izquierda = g * 608
        dibujo += panel(izquierda, 0, 592, alto, c) + f'<rect x="{izquierda + 24}" y="24" width="7" height="24" fill="{c[("rojo", "cobalto")[g]]}"/>' + texto(grupo, izquierda + 43, 44, 23, c["texto"], MEDIA)
        for i, (metal, sigla, nombre, detalle) in enumerate(piezas):
            x, m = izquierda + 83 + i * 142, METALES[metal]
            dibujo += (f'<g transform="translate({x} 132)"><path d="M0-61L53-30.500V30.500L0 61L-53 30.500V-30.500Z" fill="{c["fondo"]}" stroke="{m[5]}" stroke-width="2"/>'
                       f'<path d="M0-50L43-25V25L0 50L-43 25V-25Z" fill="url(#{metal})"/><g clip-path="url(#h)"><path class="brillo" style="animation-delay:{(g * 4 + i) * .3:.2f}s" d="M-90 56L-58-56H-26L-58 56Z" fill="url(#b)"/></g></g>'
                       + texto(sigla, x, 144, 34, m[4], GRUESA, ancla="m") + texto(nombre, x, 222, 18.500, c["texto"], MEDIA, ancla="m") + texto(detalle, x, 246, 14, c["tenue"], MONO, ancla="m"))
    guardar(f"logros-{idioma}", tema, ancho, alto, t["titulo"], dibujo, defs,
            "@keyframes pasa{0%,50%{transform:translateX(0)}85%,100%{transform:translateX(160px)}}.brillo{animation:pasa 5s ease-in-out infinite}")


def aportes(tema, idioma):
    c, ancho, alto = TEMAS[tema], 1200, 122
    for clave, d in TEXTOS["aportes"].items():
        titulo, detalle, area = d[idioma]
        cifra = d["cifra"] if isinstance(d["cifra"], str) else d["cifra"][idioma]
        tono = c[{"investigacion": "rojo", "ambas": "amarillo", "desarrollo": "cobalto"}[d["linea"]]]
        cuerpo = min(48, 48 * 214 / medir(cifra, 48, GRUESA))
        dibujo = (panel(0, 0, ancho, alto, c) + f'<path d="M1 24V98" stroke="{tono}" stroke-width="6"/>' + texto(cifra, 32, 61 + cuerpo * .36, cuerpo, tono, GRUESA)
                  + f'<path d="M268 24V98" stroke="{c["borde"]}" stroke-width="1.500"/>' + texto(titulo, 292, 50, 23, c["texto"], MEDIA) + parrafo(detalle, 292, 78, 17, c["tenue"], 620, 22)
                  + texto(d["nombre"], 1096, 57, 19, c["texto"], MEDIA, ancla="f") + texto(area, 1096, 82, 14, c["tenue"], MONO, ancla="f"))
        if "logo" in d:
            dibujo += f'<image href="data:image/png;base64,{base64.b64encode(open(os.path.join(LOGOS, d["logo"]), "rb").read()).decode()}" x="1114" y="31" width="60" height="60"/>'
        else:
            dibujo += f'<rect x="1114" y="31" width="60" height="60" rx="14" fill="{c["fondo"]}" stroke="{c["borde"]}"/><path transform="translate(1126 43) scale(1.500)" fill="{c["texto"]}" d="{ICONOS["github"]}"/>'
        guardar(f"aporte-{clave}-{idioma}", tema, ancho, alto, f"{cifra}. {titulo}. {detalle}", dibujo)


def pila(tema, idioma):
    c, cuerpo, y = TEMAS[tema], "", 0
    grupos, tonos = PERFIL["herramientas"], ("rojo", "cobalto", "violeta", "amarillo", "cobalto", "rojo")
    for i in range(0, len(grupos), 2):
        filas = max(math.ceil(len(g["piezas"]) / 6) for g in grupos[i:i + 2])
        alto = 74 + filas * 96
        for j, grupo in enumerate(grupos[i:i + 2]):
            x = j * 608
            cuerpo += panel(x, y, 592, alto, c) + f'<rect x="{x + 24}" y="{y + 26}" width="7" height="24" fill="{c[tonos[i + j]]}"/>'
            cuerpo += texto(grupo["nombre"][idioma], x + 43, y + 46, 23, c["texto"], MEDIA)
            for k, clave in enumerate(grupo["piezas"]):
                cx, cy = x + 64 + k % 6 * 93, y + 74 + k // 6 * 96
                retraso = (k + (i + j) * 2) * .05
                cuerpo += (f'<g class="p" style="animation-delay:{retraso:.2f}s"><path transform="translate({cx - 20} {cy}) scale(1.667)" fill="{marca(clave, tema)}" d="{ICONOS[clave]}"/>'
                           + texto({"actions": "Actions", "avalonia": "Avalonia"}.get(clave, PERFIL["nombres"][clave]), cx, cy + 64, 16, c["tenue"], ancla="m") + "</g>")
        y += alto + 16
    guardar(f"pila-{idioma}", tema, 1200, y - 16, TEXTOS[idioma]["pila"], cuerpo, "", "@keyframes sale{from{opacity:0;transform:translateY(14px)}}.p{animation:sale .6s ease-out both}")


def botones(tema, idioma):
    c = TEMAS[tema]
    for clave, nombre in TEXTOS[idioma]["botones"].items():
        principal = clave == "web"
        tinta = "#15171e" if principal else c["texto"]
        color = tinta if principal else (marca(clave, tema) if clave in COLORES else c["rojo"])
        dibujo = {"web": MIRA, "investigacion": SOBRE, "personal": SOBRE, "cti": FICHA}.get(clave) or ICONOS[clave]
        ancho, alto = 300, 50
        borde = "#ffc20e" if principal else c["borde"]
        cuerpo = (f'<rect x="1" y="1" width="{ancho - 2}" height="{alto - 2}" rx="12" fill="{"#ffc20e" if principal else c["panel"]}" stroke="{borde}" stroke-width="1.500"/>'
                  f'<path d="M52 13V37" stroke="{tinta if principal else c["borde"]}" stroke-width="1.500" opacity="{.35 if principal else 1}"/>'
                  f'<path transform="translate(16.500 15) scale(.84)" fill="{color}" fill-rule="evenodd" d="{dibujo}"/>' + texto(nombre, 68, 31.5, 18, tinta, MEDIA))
        guardar(f"boton-{clave}-{idioma}", tema, ancho, alto, nombre, cuerpo)


def idiomas(tema):
    c = TEMAS[tema]
    for actual in ("en", "es"):
        for clave, nombre in (("en", "English"), ("es", "Español")):
            activo = actual == clave
            cuerpo = (f'<rect x="1" y="1" width="98" height="34" rx="17" fill="{c["texto"] if activo else c["panel"]}" stroke="{c["texto"] if activo else c["borde"]}" stroke-width="1.500"/>'
                      + texto(nombre, 50, 23.500, 16, c["fondo"] if activo else c["texto"], MEDIA, ancla="m"))
            guardar(f"idioma-{clave}-{'si' if activo else 'no'}", tema, 100, 36, nombre, cuerpo)


def proyectos(tema, idioma):
    c = TEMAS[tema]
    for clave, p in TEXTOS["proyectos"].items():
        cuerpo = panel(0, 0, 592, 208, c) + f'<path d="M24 1.500H568" stroke="{c[p["tono"]]}" stroke-width="3"/>'
        cuerpo += '<rect x="26" y="28" width="64" height="64" rx="14" fill="#fff"/>'
        if p["logo"]:
            datos = base64.b64encode(open(os.path.join(LOGOS, p["logo"]), "rb").read()).decode()
            cuerpo += f'<image x="32" y="34" width="52" height="52" href="data:image/png;base64,{datos}"/>'
        else:
            cuerpo += f'<path transform="translate(38 40) scale(1.667)" fill="{COLORES[p["icono"]]}" d="{ICONOS[p["icono"]]}"/>'
        cuerpo += texto(p["nombre"], 108, 57, 29, c["texto"], MEDIA) + texto(p["sello"][idioma], 108, 86, 18, c["tenue"])
        cuerpo += parrafo(p["texto"][idioma], 28, 126, 20, c["texto"], 540, 28)
        cuerpo += f'<circle cx="35" cy="183" r="7" fill="{p["color"]}"/>' + texto(p["lenguaje"], 50, 189, 17, c["tenue"], MEDIA)
        guardar(f"proyecto-{clave}-{idioma}", tema, 592, 208, p["nombre"], cuerpo)


def resultados(tema, idioma):
    c, t, cuerpo = TEMAS[tema], TEXTOS[idioma]["resultados"], ""
    for i in (0, 1):
        x = i * 608
        cuerpo += panel(x, 0, 592, 660, c) + texto(t["titulos"][i], x + 26, 48, 26, c["texto"], MEDIA) + parrafo(t["notas"][i], x + 26, 78, 18, c["tenue"], 540, 24)
    x0, x1, y0, y1 = 82, 560, 588, 124
    px = lambda v: x0 + (v + .5) / 1.5 * (x1 - x0)
    py = lambda v: y0 - (max(v, -.5) + .5) / 1.5 * (y0 - y1)
    cuerpo += f'<path d="M{px(-.5):.1f} {py(-.5):.1f}L{px(1):.1f} {py(1):.1f}V{y0}Z" fill="{c["rojo"]}" fill-opacity=".1"/>'
    for v in (-.5, 0, .5, 1):
        cuerpo += f'<path d="M{x0} {py(v):.1f}H{x1}" stroke="{c["guia"]}"/>' + texto(f"{v:.1f}", x0 - 10, py(v) + 6, 16, c["tenue"], ancla="f") + texto(f"{v:.1f}", px(v), y0 + 24, 16, c["tenue"], ancla="m")
    for i, (a, b, *_) in enumerate(RESULTADOS["comparaciones"]):
        cuerpo += f'<circle class="q" style="animation-delay:{(a + .5) * .8:.2f}s" cx="{px(a):.1f}" cy="{py(b):.1f}" r="4.500" fill="{c["rojo"] if a > b else c["cobalto"]}" fill-opacity=".62"/>'
    cuerpo += f'<path d="M{px(-.5):.1f} {py(-.5):.1f}L{px(1):.1f} {py(1):.1f}" stroke="{c["texto"]}" stroke-width="2"/>'
    cuerpo += f'<circle cx="{x0 + 18}" cy="142" r="6" fill="{c["cobalto"]}"/>' + texto(t["arriba"], x0 + 32, 148, 17, c["texto"], MEDIA)
    cuerpo += f'<circle cx="{x0 + 18}" cy="170" r="6" fill="{c["rojo"]}"/>' + texto(t["abajo"], x0 + 32, 176, 17, c["texto"], MEDIA)
    cuerpo += texto(t["ejex"], (x0 + x1) / 2, y0 + 52, 17, c["tenue"], ancla="m")
    cuerpo += f'<g transform="translate(30 {(y0 + y1) / 2}) rotate(-90)">{texto(t["ejey"], 0, 0, 17, c["tenue"], ancla="m")}</g>'
    e0, e1, arriba, paso = 752, 1160, 166, 38
    ex = lambda v: e0 + (v - .3) / .5 * (e1 - e0)
    x = 634
    for k, nombre in enumerate(t["metodos"]):
        cuerpo += simbolo(k, x + 6, 118, c) + texto(nombre, x + 19, 124, 16.500, c["texto"], MEDIA)
        x += medir(nombre, 16.500, MEDIA) + 40
    for v in (.3, .4, .5, .6, .7, .8):
        cuerpo += f'<path d="M{ex(v):.1f} 144V{y0}" stroke="{c["guia"]}"/>' + texto(f"{v:.1f}", ex(v), y0 + 24, 16, c["tenue"], ancla="m")
    for i, e in enumerate(sorted(RESULTADOS["estaciones"], key=lambda e: e["mlr"])):
        y, valores = arriba + i * paso, (e["mlr"], e["rf"], e["mlp"], e["clima"])
        cuerpo += texto(e["nombre"], e0 - 18, y + 6, 17.500, c["texto"], ancla="f")
        cuerpo += f'<path d="M{ex(min(valores)):.1f} {y}H{ex(max(valores)):.1f}" stroke="{c["borde"]}" stroke-width="7" stroke-linecap="round"/>'
        cuerpo += "".join(simbolo(k, ex(valores[k]), y, c) for k in (3, 1, 2, 0))
    cuerpo += texto(t["error"], (e0 + e1) / 2, y0 + 52, 17, c["tenue"], ancla="m")
    guardar(f"resultados-{idioma}", tema, 1200, 660, t["titulos"][0], cuerpo, "", "@keyframes sale{from{opacity:0}}.q{animation:sale .5s both}")


def simbolo(k, x, y, c):
    return (f'<circle cx="{x:.1f}" cy="{y}" r="8" fill="{c["rojo"]}" stroke="{c["panel"]}" stroke-width="2"/>',
            f'<path d="M{x:.1f} {y - 8}l8 8-8 8-8-8z" fill="{c["cobalto"]}" stroke="{c["panel"]}" stroke-width="2"/>',
            f'<rect x="{x - 6:.1f}" y="{y - 6}" width="12" height="12" fill="{c["amarillo"]}" stroke="{c["panel"]}" stroke-width="2"/>',
            f'<path d="M{x:.1f} {y - 8}v16" stroke="{c["texto"]}" stroke-width="3"/>')[k]


METALES = {
    "diamante": ("#f4fdff", "#9fe3f5", "#d9ccff", "#ffffff", "#12303d", "#6cc4de"),
    "oro": ("#fff0b0", "#e8a90c", "#ffd95a", "#c98a00", "#2b1d00", "#a87400"),
    "cobre": ("#ffd9bd", "#d0783f", "#f0a878", "#a9582a", "#2e1204", "#8f4a22"),
    "plata": ("#ffffff", "#b9bec9", "#e6e8ee", "#989eab", "#1b1f29", "#868c99"),
}


def sello(clave, d, dibujos):
    m = METALES[d["metal"]]
    corte = 74
    ancho = round(corte + medir(d["es"], 15, MEDIA) + 24)
    defs = (f'<linearGradient id="m" x2="1" y2="1"><stop offset="0" stop-color="{m[0]}"/><stop offset=".45" stop-color="{m[1]}"/><stop offset=".6" stop-color="{m[2]}"/><stop offset="1" stop-color="{m[3] if d["metal"] != "diamante" else "#a9e6f7"}"/></linearGradient>'
            '<linearGradient id="b"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="k"><path d="M10 1H{corte + 8}L{corte - 4} 33H10A9 9 0 0 1 1 24V10A9 9 0 0 1 10 1Z"/></clipPath>')
    facetas = "".join(f'<path d="M{x} 1L{x + 24} 33H{x + 48}Z" fill="#fff" opacity=".38"/>' for x in range(-10, corte, 52)) if d["metal"] == "diamante" else ""
    cuerpo = (f'<rect x="1" y="1" width="{ancho - 2}" height="32" rx="9" fill="#15151d"/>'
              f'<g clip-path="url(#k)"><rect width="{corte + 10}" height="34" fill="url(#m)"/>{facetas}<path class="brillo" d="M-46 34L-26 0H2L-18 34Z" fill="url(#b)"/></g>'
              f'<rect x="1" y="1" width="{ancho - 2}" height="32" rx="9" fill="none" stroke="{m[1]}" stroke-width="1.500"/>'
              + dibujos[d["icono"]].replace("{t}", m[4]) + texto(d["sello"], 33, 24, 20, m[4], GRUESA) + texto(d["es"], corte + 12, 22.500, 15, m[0], MEDIA))
    for idioma in ("en", "es"):
        guardar(f"insignia-{clave}", idioma, ancho, 34, f'Scopus {d["sello"]}', cuerpo, defs,
                f"@keyframes pasa{{0%,55%{{transform:translateX(0)}}85%,100%{{transform:translateX({corte + 60}px)}}}}.brillo{{animation:pasa {5 if d['metal'] != 'diamante' else 3.5}s ease-in-out infinite}}")


def insignias():
    dibujos = {
        "visto": '<path d="M12.500 17l4 4 7-8" fill="none" stroke="{t}" stroke-width="2.800" stroke-linecap="round" stroke-linejoin="round"/>',
        "reloj": '<circle cx="18" cy="17" r="6.500" fill="none" stroke="{t}" stroke-width="2.200"/><path d="M18 13.500V17l2.500 1.800" fill="none" stroke="{t}" stroke-width="2" stroke-linecap="round"/>',
        "medalla": '<path d="M18 9.500l2.200 4.700 5.100.6-3.800 3.500 1 5.100-4.500-2.500-4.500 2.500 1-5.100-3.800-3.500 5.100-.6z" fill="{t}"/>',
        "gema": '<path d="M13 10h10l4 5-9 10-9-10z" fill="#fff" stroke="{t}" stroke-width="1.500" stroke-linejoin="round"/><path d="M9 15h18M13 10l2.500 5L18 25l2.500-10L23 10M15.500 15L18 10l2.500 5" fill="none" stroke="{t}" stroke-width="1.100" stroke-linejoin="round"/><path d="M15.500 15h5L18 25z" fill="#8fdcf2" opacity=".8"/>',
    }
    for clave, d in TEXTOS["insignias"].items():
        if "sello" in d:
            sello(clave, d, dibujos)
            continue
        m = METALES[d["metal"]]
        for idioma in ("en", "es"):
            ancho = round(medir(d[idioma], 15.500, MEDIA)) + 47
            defs = (f'<linearGradient id="m" x2="1" y2="1"><stop offset="0" stop-color="{m[0]}"/><stop offset=".45" stop-color="{m[1]}"/><stop offset=".6" stop-color="{m[2]}"/><stop offset="1" stop-color="{m[3] if d["metal"] != "diamante" else "#a9e6f7"}"/></linearGradient>'
                    '<linearGradient id="b"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                    f'<clipPath id="k"><rect x="1" y="1" width="{ancho - 2}" height="32" rx="9"/></clipPath>')
            facetas = "".join(f'<path d="M{x} 1L{x + 24} 33H{x + 48}Z" fill="#fff" opacity=".38"/>' for x in range(-10, ancho, 52)) if d["metal"] == "diamante" else ""
            cuerpo = (f'<g clip-path="url(#k)"><rect width="{ancho}" height="34" fill="url(#m)"/>{facetas}'
                      f'<path class="brillo" d="M-46 34L-26 0H2L-18 34Z" fill="url(#b)"/></g>'
                      f'<rect x="1" y="1" width="{ancho - 2}" height="32" rx="9" fill="none" stroke="{m[5]}" stroke-width="1.500"/><path d="M10 2.700H{ancho - 10}" stroke="#fff" stroke-opacity=".8"/>'
                      + dibujos[d["icono"]].replace("{t}", m[4]) + texto(d[idioma], 34, 22.500, 15.500, m[4], MEDIA))
            guardar(f"insignia-{clave}", idioma, ancho, 34, d[idioma], cuerpo, defs,
                    f"@keyframes pasa{{0%,55%{{transform:translateX(0)}}85%,100%{{transform:translateX({ancho + 60}px)}}}}.brillo{{animation:pasa {5 if d['metal'] != 'diamante' else 3.5}s ease-in-out infinite}}")


os.makedirs(DESTINO, exist_ok=True)
for tema in TEMAS:
    idiomas(tema)
    for idioma in ("en", "es"):
        portada(tema, idioma)
        terminal(tema, idioma)
        logros(tema, idioma)
        aportes(tema, idioma)
        pila(tema, idioma)
        botones(tema, idioma)
        proyectos(tema, idioma)
        resultados(tema, idioma)
insignias()
