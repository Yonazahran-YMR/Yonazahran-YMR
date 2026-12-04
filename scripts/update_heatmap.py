import json, os, urllib.request

USER = "Yonazahran-YMR"
OUT = "assets/heatmap.svg"
F = "font-family=\"'SF Mono',Consolas,'Courier New',monospace\""
COLORS = ["#161616", "#3a3a3a", "#6b6b6b", "#a8a8a8", "#ffffff"]

def fetch():
    q = "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"l": USER}}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"], "User-Agent": "heatmap"})
    with urllib.request.urlopen(req, timeout=30) as r:
        cal = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]]

def render(total, weeks):
    mx = max((c for w in weeks for c in w), default=0) or 1
    def lvl(c):
        if c == 0: return 0
        r = c / mx
        return 1 if r <= .25 else 2 if r <= .5 else 3 if r <= .75 else 4
    cell, gap = 12, 3
    gw = len(weeks) * (cell + gap) - gap
    x0 = (900 - gw) / 2
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 200" width="900" height="200">',
         '<rect width="900" height="200" rx="14" fill="#070707" stroke="#262626"/>',
         f'<text x="32" y="40" {F} font-size="11" fill="#fff" fill-opacity=".4" letter-spacing="3">ACTIVITY</text>',
         f'<text x="868" y="40" {F} font-size="12" fill="#fff" fill-opacity=".6" text-anchor="end">{total if total is not None else "syncs weekly"}{" contributions this year" if total is not None else ""}</text>']
    for i, w in enumerate(weeks):
        for j, c in enumerate(w):
            o.append(f'<rect x="{x0 + i*(cell+gap):.0f}" y="{62 + j*(cell+gap)}" width="{cell}" height="{cell}" rx="2" fill="{COLORS[lvl(c)]}"/>')
    o.append("</svg>")
    return "\n".join(o)

if __name__ == "__main__":
    total, weeks = fetch()
    open(OUT, "w", encoding="utf-8").write(render(total, weeks))
    print("heatmap written:", total)
