import os, json, urllib.request, datetime as dt, html, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
now=dt.datetime.now(dt.timezone.utc)
def api(path):
    req=urllib.request.Request("https://api.github.com"+path,headers={"Accept":"application/vnd.github+json","Authorization":"Bearer "+os.environ["GITHUB_TOKEN"],"User-Agent":"dariumi-profile"})
    with urllib.request.urlopen(req,timeout=30) as r: return json.load(r)
def age(s): return (now-dt.datetime.fromisoformat(s.replace("Z","+00:00"))).days
repos=[]
for page in range(1,101):
    batch=api(f"/users/dariumi/repos?type=owner&per_page=100&page={page}")
    repos.extend(r for r in batch if not r["private"] and not r["fork"] and r["name"].lower()!="dariumi")
    if len(batch)<100: break
else: raise RuntimeError("Pagination limit exceeded")
config=json.loads((ROOT/"profile.json").read_text())
groups={k:[] for k in ["New","Active","Maintained","Quiet","Experimental","On hold","Archived"]}
for r in repos:
    if r["name"] in config["exclude"]: continue
    days=age(r["pushed_at"] or r["created_at"])
    status="Archived" if r["archived"] else config["overrides"].get(r["name"]) or ("New" if age(r["created_at"])<=30 else "Active" if days<=14 else "Maintained" if days<=60 else "Quiet")
    groups[status].append(r)
for rows in groups.values(): rows.sort(key=lambda r:r["pushed_at"] or "",reverse=True)
from math import sin
from collections import Counter

art = {
    "codex-browser-bridge": "bridge", "Vox": "microphone",
    "DariaOS-assets": "aurora", "Daria": "cat",
    "veil": "shield", "Daphne": "book",
}
recent = sorted(((r,k) for k,rows in groups.items() for r in rows if not r["archived"]),
                key=lambda pair: pair[0]["pushed_at"] or "", reverse=True)[:6]
languages = Counter(r["language"] for r,_ in recent if r.get("language"))
order = [lang for lang,_ in languages.most_common(6)]
out = ROOT / "assets/generated"
out.mkdir(exist_ok=True)
esc = html.escape

def ornament(lang):
    if lang == "Python":
        return ''.join(f'<path transform="rotate({a})" fill="{c}" fill-rule="evenodd" d="M-1 -18Q-11 -18 -11 -13V-9H0V-7H-14Q-21 -7 -19 3Q-18 9 -12 9H-10V5Q-10 -1 -4 -1H5Q10 -1 10 -7V-13Q10 -18 -1 -18 M-6 -15a1.6 1.6 0 1 0 .1 0"/>' for a,c in [(0,"#96d9ff"),(180,"#ffe096")])
    label = {"JavaScript":"JS","TypeScript":"TS","Rust":"R","HTML":"5"}.get(lang,lang[:3])
    shape = {"JavaScript":'<rect x="-16" y="-16" width="32" height="32" rx="4" fill="#ffdb83"/>',
             "C++":'<path d="M0 -21L18 -10V10L0 21L-18 10V-10Z" fill="#99ccff"/>',
             "Rust":'<circle r="17" fill="#ffc2a6" stroke="#ffc2a6" stroke-width="6" stroke-dasharray="4 3"/>'}.get(lang,'<circle r="18" fill="#ffbada"/>')
    size = 16 if len(label)>2 else 21
    return shape + f'<text text-anchor="middle" y="7" font-family="DejaVu Sans,sans-serif" font-weight="bold" font-size="{size}" fill="#302038">{esc(label)}</text>'

def strand(side, langs):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 400">',
             '<defs><radialGradient id="light"><stop stop-color="#ffdcaa" stop-opacity=".85"/><stop offset="1" stop-color="#ff99b8" stop-opacity="0"/></radialGradient></defs>',
             '<style>@media(prefers-reduced-motion:no-preference){.spark{animation:lit 3s ease-in-out infinite alternate}@keyframes lit{to{opacity:.32}}}</style>']
    def x(y):
        return round(54 + (1 if side else -1)*20*sin(y*.032))
    wire = " ".join(f"{x(y)},{y}" for y in range(0,387,3))
    parts.append(f'<polyline points="{wire}" stroke="#c68e81" stroke-width="2" fill="none"/>')
    positions = [round(390*(i+.5)/len(langs)) for i in range(len(langs))]
    for i,y in enumerate(range(12,390,22)):
        if any(abs(y-p)<36 for p in positions): continue
        color = ["#ffd890","#ffaacb","#a9e3ea"][i%3]
        parts.append(f'<g class="spark" style="animation-delay:-{(i*7+side)%13*.4}s" transform="translate({x(y)} {y})"><circle r="21" fill="url(#light)"/><circle r="5" fill="{color}"/><path d="M0 -12V12M-9 0H9" stroke="#fff1ce" stroke-width="1.6"/></g>')
    for y,lang in zip(positions,langs):
        parts.append(f'<g transform="translate({x(y)} {y})"><circle class="spark" r="44" fill="url(#light)"/><rect x="-7" y="-34" width="14" height="9" rx="3" fill="#ffd6a2"/><circle r="28" fill="#34233d" stroke="#ffd0b6" stroke-width="2"/>{ornament(lang)}<path d="M-21 -11Q-17 -20 -8 -22" fill="none" stroke="#fff3db" stroke-width="3" stroke-linecap="round"/></g>')
    return "\n".join(parts+["</svg>"])

lines = ['<div align="center">','']
for i,side in enumerate(["left","right"]):
    langs = order[i::2]
    (out/f"{side}.svg").write_text(strand(i,langs))
    url = "https://github.com/dariumi?tab=repositories"
    lines.append(f'<a href="{url}"><img width="13%" src="assets/generated/{side}.svg" alt="Projects · {esc(", ".join(langs))}"></a>')
    if not i:
        lines.append('<a href="https://arkonova.network"><img width="72%" src="assets/winter.png" alt="Daria · Arkonova"></a>')
lines.append("<br>")
for r,status in recent:
    name = r["name"]
    title = esc(f"{name} · {status}")
    src = f"assets/gallery/{art[name]}.webp" if name in art else "assets/winter.png"
    lines.append(f'<a href="{esc(r["html_url"])}" title="{title}"><img width="16%" src="{src}" alt="{title}"></a>')
lines.extend(["","</div>",""])
(ROOT/"README.md").write_text("\n".join(lines).replace("</a>\n<a", "</a><a"),encoding="utf-8")

