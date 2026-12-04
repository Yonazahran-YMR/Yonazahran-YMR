import json, os, urllib.request

USER = "Yonazahran-YMR"
OUT = "assets/languages.svg"
F = "font-family=\"'SF Mono',Consolas,'Courier New',monospace\""

def api(path):
    h = {"User-Agent": "stack-scan", "Accept": "application/vnd.github+json"}
    if os.environ.get("GH_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, headers=h), timeout=30) as r:
        return json.load(r)

def collect():
    if os.environ.get("MOCK"):
        return json.loads(os.environ["MOCK"])
    totals = {}
    for repo in api(f"/users/{USER}/repos?per_page=100&type=owner"):
        if repo["fork"]:
            continue
        for lang, n in api(f"/repos/{USER}/{repo['name']}/languages").items():
            totals[lang] = totals.get(lang, 0) + n
    return totals

def render(totals):
    rows = sorted(totals.items(), key=lambda kv: -kv[1])[:5]
    total = sum(v for _, v in rows) or 1
    shades = ["#ffffff", "#c9c9c9", "#9a9a9a", "#707070", "#505050"]
    H = 120 + 38 * len(rows)
    t = lambda x, y, s, tx, op=1, anc="start", w="400": (
        f'<text x="{x}" y="{y}" {F} font-size="{s}" font-weight="{w}" fill="#fff" fill-opacity="{op}" text-anchor="{anc}">{tx}</text>')
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {H}" width="900" height="{H}">',
         f'<rect width="900" height="{H}" rx="14" fill="#070707" stroke="#262626"/>',
         t(32, 48, 22, "Language Stack", 1, w="700"),
         t(32, 70, 11, "repository weighted technologies", .5),
         t(868, 48, 12, "&gt; stack.scan", .6, "end")]
    for i, (name, n) in enumerate(rows):
        y = 112 + i * 38
        p = max(1, round(100 * n / total))
        o.append(f'<circle cx="40" cy="{y-4}" r="5" fill="{shades[i]}"/>')
        o.append(t(58, y, 13, name, 1, w="700"))
        o.append(t(250, y, 13, f"{p}%", .8, "end", "700"))
        o.append(f'<rect x="280" y="{y-10}" width="588" height="9" rx="4.5" fill="#1a1a1a"/>')
        o.append(f'<rect x="280" y="{y-10}" width="{max(9, 588*n/total):.0f}" height="9" rx="4.5" fill="{shades[i]}"/>')
    o.append("</svg>")
    return "\n".join(o)

if __name__ == "__main__":
    totals = collect()
    assert totals, "no language data"
    open(OUT, "w", encoding="utf-8").write(render(totals))
    print("languages written:", totals)
