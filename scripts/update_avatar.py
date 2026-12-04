import base64, os, re, urllib.request

USER = "Yonazahran-YMR"
SVG = "assets/solar.svg"

if os.environ.get("AVATAR_FILE"):  # local testing only
    raw = open(os.environ["AVATAR_FILE"], "rb").read()
    mime = "image/png"
else:
    req = urllib.request.Request(f"https://github.com/{USER}.png?size=120", headers={"User-Agent": "avatar-sync"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw, mime = r.read(), r.headers.get_content_type()

uri = f"data:{mime};base64," + base64.b64encode(raw).decode()
svg = open(SVG, encoding="utf-8").read()
img = (f'<!--AVATAR--><image href="{uri}" x="420" y="210" width="60" height="60" '
       f'preserveAspectRatio="xMidYMid slice" clip-path="url(#c)" filter="url(#bw)"/><!--/AVATAR-->')
new, n = re.subn(r"<!--AVATAR-->.*?<!--/AVATAR-->", lambda m: img, svg, flags=re.S)
assert n == 1, "avatar markers not found in solar.svg"
open(SVG, "w", encoding="utf-8").write(new)
print("avatar embedded,", len(raw), "bytes")
