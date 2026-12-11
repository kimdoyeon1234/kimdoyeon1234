"""Most-used languages by commits (including org repos), rendered as an SVG card."""
import json, os, sys, urllib.request
from html import escape

USER = os.environ["USERNAME"]
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "profile/langs.svg"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      commitContributionsByRepository(maxRepositories: 100) {
        repository { nameWithOwner primaryLanguage { name color } }
        contributions { totalCount }
      }
    }
  }
}"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
)
data = json.load(urllib.request.urlopen(req))
repos = data["data"]["user"]["contributionsCollection"]["commitContributionsByRepository"]

totals, colors = {}, {}
for r in repos:
    lang = r["repository"]["primaryLanguage"]
    if not lang:
        continue
    totals[lang["name"]] = totals.get(lang["name"], 0) + r["contributions"]["totalCount"]
    colors[lang["name"]] = lang["color"] or "#8b949e"

top = sorted(totals.items(), key=lambda x: -x[1])[:6]
total = sum(v for _, v in top) or 1

W, H = 467, 195
x, bar, rows = 25.0, [], []
for name, v in top:
    w = 417 * v / total
    bar.append(f'<rect x="{x:.1f}" y="58" width="{w:.1f}" height="10" fill="{colors[name]}"/>')
    x += w
for i, (name, v) in enumerate(top):
    cx = 25 + (i % 2) * 215
    cy = 98 + (i // 2) * 30
    rows.append(
        f'<circle cx="{cx + 6}" cy="{cy - 4}" r="6" fill="{colors[name]}"/>'
        f'<text x="{cx + 20}" y="{cy}" class="lang">{escape(name)}</text>'
        f'<text x="{cx + 185}" y="{cy}" class="pct" text-anchor="end">{100 * v / total:.1f}%</text>'
    )

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <style>
    .title {{ font: 600 18px 'Segoe UI', Ubuntu, sans-serif; fill: #FF7A1A; }}
    .sub   {{ font: 400 11px 'Segoe UI', Ubuntu, sans-serif; fill: #8b949e; }}
    .lang  {{ font: 400 13px 'Segoe UI', Ubuntu, sans-serif; fill: #c9d1d9; }}
    .pct   {{ font: 600 13px 'Segoe UI', Ubuntu, sans-serif; fill: #c9d1d9; }}
  </style>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="#0D1117" stroke="#30363D"/>
  <text x="25" y="35" class="title">Most Used Languages</text>
  <text x="{W - 25}" y="35" class="sub" text-anchor="end">by commits · last 12 months</text>
  <clipPath id="c"><rect x="25" y="58" width="417" height="10" rx="5"/></clipPath>
  <g clip-path="url(#c)">{"".join(bar)}</g>
  {"".join(rows)}
</svg>'''

os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
open(OUT, "w").write(svg)
print(top)
