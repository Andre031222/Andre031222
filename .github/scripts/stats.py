import json, os, sys, urllib.request

USER, OUT = sys.argv[1], sys.argv[2]
TOKEN = os.environ["GITHUB_TOKEN"]

QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    createdAt
    contributionsCollection {
      totalCommitContributions restrictedContributionsCount
      totalPullRequestContributions totalIssueContributions
      contributionCalendar { totalContributions }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, after: $cursor, privacy: PUBLIC) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
  }
}"""


def gql(variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


cursor, repos, first = None, [], None
while True:
    u = gql({"login": USER, "cursor": cursor})
    first = first or u
    repos += u["repositories"]["nodes"]
    page = u["repositories"]["pageInfo"]
    if not page["hasNextPage"]:
        break
    cursor = page["endCursor"]

cc = first["contributionsCollection"]
langs = {}
for r in repos:
    for e in r["languages"]["edges"]:
        n = e["node"]["name"]
        if n in ("Jupyter Notebook", "TeX", "HTML", "CSS", "Makefile", "Dockerfile", "Shell", "Batchfile", "BibTeX Style", "Procfile", "PowerShell", "PostScript", "Roff", "Mustache"):
            continue
        size, color = langs.get(n, (0, e["node"]["color"] or "#8b949e"))
        langs[n] = (size + e["size"], color)

TEMAS = {
    "dark": {"panel": "#101015", "borde": "#2c2b33", "texto": "#ffffff", "tenue": "#b4b1bb", "tonos": ["#ffc20e", "#ff5a36", "#7385ff"]},
    "light": {"panel": "#fffaf0", "borde": "#e2d5bf", "texto": "#15171e", "tenue": "#5d5a55", "tonos": ["#c25a00", "#c8371b", "#2338d6"]},
}
IDIOMAS = {
    "en": ["contributions in the last year", "commits, private work included", "public repositories", "Code by language, public repositories"],
    "es": ["contribuciones en el último año", "commits, con el trabajo privado", "repositorios públicos", "Código por lenguaje, repositorios públicos"],
}
LETRA = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
ESTILO = ("@keyframes crece{from{transform:scaleX(0)}}@keyframes sube{from{opacity:0;transform:translateY(12px)}}"
          ".b{animation:crece 1.4s ease-out both}.n{animation:sube .8s ease-out both}@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
cifras = [cc["contributionCalendar"]["totalContributions"], cc["totalCommitContributions"] + cc["restrictedContributionsCount"], first["repositories"]["totalCount"]]
top = sorted(langs.items(), key=lambda par: -par[1][0])[:7]
total = sum(size for _, (size, _) in langs.items()) or 1
visible = sum(size for _, (size, _) in top) or 1

for tema, c in TEMAS.items():
    for idioma, textos in IDIOMAS.items():
        cuerpo = ""
        for i, valor in enumerate(cifras):
            x = i * 405.33
            numero = f"{valor:,}" if idioma == "en" or valor < 10000 else f"{valor:,}".replace(",", " ")
            if idioma == "es" and valor < 10000:
                numero = str(valor)
            cuerpo += (f'<rect x="{x + 1:.1f}" y="1" width="387" height="128" rx="16" fill="{c["panel"]}" stroke="{c["borde"]}" stroke-width="1.5"/>'
                       f'<g class="n" style="animation-delay:{i * .15}s"><text x="{x + 26:.1f}" y="70" font-size="52" font-weight="800" fill="{c["tonos"][i]}">{numero}</text>'
                       f'<text x="{x + 26:.1f}" y="104" font-size="20" fill="{c["texto"]}">{textos[i]}</text></g>')
        cuerpo += (f'<rect x="1" y="147" width="1198" height="182" rx="16" fill="{c["panel"]}" stroke="{c["borde"]}" stroke-width="1.5"/>'
                   f'<text x="26" y="186" font-size="22" font-weight="700" fill="{c["texto"]}">{textos[3]}</text><g class="b">')
        x = 26
        for nombre, (size, color) in top:
            ancho = 1148 * size / visible
            cuerpo += f'<rect x="{x:.1f}" y="206" width="{max(ancho - 3, 2):.1f}" height="24" rx="3" fill="{color}"/>'
            x += ancho
        cuerpo += "</g>"
        for i, (nombre, (size, color)) in enumerate(top):
            x = 26 + i * 165
            cuerpo += (f'<circle cx="{x + 7}" cy="263" r="7" fill="{color}"/>'
                       f'<text x="{x + 22}" y="270" font-size="20" font-weight="600" fill="{c["texto"]}">{nombre}</text>'
                       f'<text x="{x + 22}" y="298" font-size="19" fill="{c["tenue"]}">{100 * size / total:.1f} %</text>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 330" width="1200" height="330" role="img" aria-label="{textos[0]}" '
               f'font-family="{LETRA}"><style>{ESTILO}</style>{cuerpo}</svg>')
        open(os.path.join(OUT, f"actividad-{idioma}-{tema}.svg"), "w").write(svg)
print("ok", len(repos), "repos")
