"""Gera assets/contribuicoes.svg com os números reais de contribuições do GitHub."""
import json, os, urllib.request

USER = os.environ.get("GH_USER", "kennedy-hkdv")
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount contributionLevel date weekday}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def br(n):
    return f"{n:,}".replace(",", ".")


def render(cal):
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    total = cal["totalContributions"]
    active = sum(d["contributionCount"] > 0 for d in days)
    month = sum(d["contributionCount"] for d in days[-30:])
    colors = {"NONE": "#161b22", "FIRST_QUARTILE": "#0e4429", "SECOND_QUARTILE": "#006d32",
              "THIRD_QUARTILE": "#26a641", "FOURTH_QUARTILE": "#39d353"}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="840" height="220" viewBox="0 0 840 220" '
           f'role="img" aria-label="{br(total)} contribuições no último ano">',
           '<rect width="840" height="220" rx="10" fill="#0d1117"/>',
           '<g font-family="Segoe UI, Ubuntu, sans-serif" text-anchor="middle">']
    for x, value, label in ((140, total, "contribuições no último ano"),
                            (420, month, "nos últimos 30 dias"),
                            (700, active, "dias com atividade")):
        out.append(f'<text x="{x}" y="52" font-size="34" font-weight="700" fill="#58a6ff">{br(value)}</text>')
        out.append(f'<text x="{x}" y="76" font-size="13" fill="#c9d1d9">{label}</text>')
    out.append("</g>")
    left = (840 - len(weeks) * 15) / 2
    for i, week in enumerate(weeks):
        for d in week["contributionDays"]:
            out.append(f'<rect x="{left + i * 15:.1f}" y="{100 + d["weekday"] * 15}" width="12" height="12" '
                       f'rx="2" fill="{colors[d["contributionLevel"]]}"/>')
    out.append("</svg>\n")
    return "\n".join(out)


if __name__ == "__main__":
    svg = render(fetch())
    os.makedirs("assets", exist_ok=True)
    with open("assets/contribuicoes.svg", "w", encoding="utf-8") as f:
        f.write(svg)
