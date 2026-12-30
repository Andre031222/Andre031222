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
    "dark": {"texto": "#fff", "tenue": "#a6a6a6", "borde": "#333"},
    "light": {"texto": "#000", "tenue": "#595959", "borde": "#d4d4d4"},
}
LETRA = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
ANCHO, ALTO = 1200, 250
cifras = [
    (cc["contributionCalendar"]["totalContributions"], "contributions in the last year"),
    (cc["totalCommitContributions"] + cc["restrictedContributionsCount"], "commits, private work included"),
    (first["repositories"]["totalCount"], "public repositories"),
]
top = sorted(langs.items(), key=lambda par: -par[1][0])[:7]
total = sum(size for _, (size, _) in top) or 1

for tema, c in TEMAS.items():
    cuerpo = ""
    for i, (valor, nombre) in enumerate(cifras):
        x = i * 410
        cuerpo += (f'<text x="{x}" y="52" font-size="52" font-weight="700" fill="{c["texto"]}">{valor:,}</text>'
                   f'<text x="{x}" y="86" font-size="20" fill="{c["tenue"]}">{nombre}</text>')
    x = 0
    for nombre, (size, color) in top:
        ancho = ANCHO * size / total
        cuerpo += f'<rect x="{x:.1f}" y="136" width="{max(ancho - 3, 1):.1f}" height="18" fill="{color}"/>'
        x += ancho
    for i, (nombre, (size, color)) in enumerate(top):
        x = i * 172
        cuerpo += (f'<rect x="{x}" y="186" width="14" height="14" fill="{color}"/>'
                   f'<text x="{x + 24}" y="200" font-size="20" font-weight="600" fill="{c["texto"]}">{nombre}</text>'
                   f'<text x="{x + 24}" y="228" font-size="18" fill="{c["tenue"]}">{100 * size / total:.1f}%</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ANCHO} {ALTO}" width="{ANCHO}" height="{ALTO}" '
           f'role="img" aria-label="GitHub activity and languages" font-family="{LETRA}">{cuerpo}</svg>')
    open(os.path.join(OUT, f"actividad-{tema}.svg"), "w").write(svg)
print("ok", len(repos), "repos")
