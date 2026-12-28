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
season="winter" if now.month in (12,1,2) else "spring" if now.month in (3,4,5) else "summer" if now.month in (6,7,8) else "autumn"
greeting={"winter":"❄️ Happy winter! Make yourself a cup of cocoa.","spring":"🌸 New season, new ideas.","summer":"☀️ Sunny days and fresh builds.","autumn":"🍂 Cozy evenings and little experiments."}[season]
mood="Excited" if groups["New"] else "Focused" if groups["Active"] else "Relaxed"
note={"Excited":"Something new is taking shape!","Focused":"There is fresh code in the workshop.","Relaxed":"A quiet moment to explore and recharge."}[mood]
def esc(s): return html.escape(str(s or ""),quote=True)
art={
"Vox":("#82d9d4","Voice inference",'<path d="M0 25h8l6-18 10 36 10-30 8 12h12"/>'),
"codex-browser-bridge":("#b8a2f5","Browser automation",'<rect x="2" y="5" width="50" height="38" rx="6"/><path d="M2 15h50 M18 25l-6 6 6 6 M35 25l6 6-6 6"/>'),
"DariaOS-assets":("#f4b4d2","Themes & assets",'<rect x="3" y="5" width="48" height="38" rx="6"/><circle cx="36" cy="16" r="4"/><path d="M5 38l14-16 12 12 7-7 12 11"/>'),
"Daria":("#f4a9c8","AI companion",'<path d="M27 44C-20 15 13-9 27 13 41-9 74 15 27 44Z"/>'),
"veil":("#9dd8c2","Private networking",'<path d="M27 3l22 9v14q0 13-22 23Q5 39 5 26V12Z M18 25l7 7 13-15"/>'),
"Daphne":("#e8c18c","Data processing",'<ellipse cx="27" cy="10" rx="22" ry="7"/><path d="M5 10v30q22 15 44 0V10 M5 25q22 15 44 0"/>')}
def card(r,status):
    color,desc,shape=art.get(r["name"],("#b8a2f5",r.get("language") or "Independent project",'<path d="M27 2l24 13v25L27 53 3 40V15Z M3 15l24 13 24-13 M27 28v25"/>'))
    label={"Maintained":"RECENT","Quiet":"QUIET"}.get(status,status.upper())
    name=esc(r["name"])
    size=min(21, int(250/max(len(r["name"]),1)*1.6))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="106" viewBox="0 0 360 106"><defs><linearGradient id="bg"><stop stop-color="#211c30"/><stop offset="1" stop-color="#38283e"/></linearGradient></defs><rect x="1" y="1" width="358" height="104" rx="14" fill="url(#bg)" stroke="{color}" stroke-opacity=".45"/><circle cx="309" cy="53" r="39" fill="{color}" opacity=".09"/><g transform="translate(282 27)" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">{shape}</g><g font-family="Verdana,sans-serif"><text x="16" y="32" font-size="{size}" font-weight="bold" fill="#fff1fa">{name}</text><text x="17" y="53" font-size="12" fill="#e1d5e5">{esc(desc[:32])}</text><circle cx="21" cy="78" r="3" fill="{color}"/><text x="30" y="82" font-size="10" fill="{color}">{esc(label)} · ★ {r.get("stargazers_count",0)}</text></g></svg>'
recent=sorted([(r,k) for k,rows in groups.items() for r in rows if not r["archived"]],key=lambda p:p[0]["pushed_at"],reverse=True)
out=ROOT/"assets/generated"
out.mkdir(exist_ok=True)
lines=['<div align="center">','']
if season=="winter" and (ROOT/"assets/winter.png").exists():
    lines+=['<img src="assets/garland.svg" width="100%" alt="Festive lights">','<img src="assets/winter.png" width="72%" alt="Daria in her winter workshop">','']
lines+=["**Daria's little universe**","","Machine learning · Voice · Creative systems","",""]
for i,(r,k) in enumerate(recent[:6]):
    path=f"assets/generated/project-{i}.svg"
    (ROOT/path).write_text(card(r,k))
    lines.append(f'<a href="{esc(r["html_url"])}"><img src="{path}" width="48%" alt="{esc(r["name"])} — {esc(k)}"></a>')
lines+=["","[All projects](https://github.com/dariumi?tab=repositories) · [Website](https://arkonova.network)","","</div>",""]
(ROOT/"README.md").write_text("\n".join(lines),encoding="utf-8")
