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
lines=["<div align=\"center\">","","# dariumi · Daria's little universe","",greeting,"","Local intelligence · Privacy · Systems · Interfaces","","</div>","","> **Daria · "+mood+"** — "+note,"","## Project universe","", "Activity labels reflect repository pushes, not a promise of ongoing support.",""]
if season=="winter" and (ROOT/"assets/winter.png").exists():
    lines[2:2]=['<img src="assets/garland.svg" width="100%" alt="Festive lights">','','<img src="assets/winter.png" width="100%" alt="Daria in her winter workshop">','']
icons={"New":"✨","Active":"🟢","Maintained":"🟣","Quiet":"🌙","Experimental":"🧪","On hold":"⏸️","Archived":"📦"}
def safe(s): return html.escape(str(s or ""),quote=False).replace("|","&#124;").replace("\n"," ").replace("[","&#91;").replace("]","&#93;").replace("*","&#42;").replace("_","&#95;").replace("`","&#96;")
recent=sorted([r for rows in groups.values() for r in rows if not r["archived"]],key=lambda r:r["pushed_at"] or "",reverse=True)
lines.extend(["## Latest work","","Most recently updated public projects (regardless of activity status).",""])
for r in recent[:4]:
    lines.append(f"- **[{safe(r['name'])}]({r['html_url']})** — {safe(r['description'] or 'Public project')} · {(r['pushed_at'] or r['created_at'])[:10]}")
lines.extend(["","<details>","<summary>Explore all projects</summary>",""])
for status,rows in groups.items():
    if not rows: continue
    lines.extend([f"### {icons[status]} {status} · {len(rows)}","","| Project | Description | Last push (UTC) |","| :--- | :--- | :--- |"])
    for r in rows:
        lines.append(f"| [{safe(r['name'])}]({r['html_url']}) | {safe(r['description'] or config['descriptions'].get(r['name'],'—'))} | {(r['pushed_at'] or r['created_at'])[:10]} |")
    lines.append("")
lines.extend(["</details>","","## Daria's diary","","Recent repository updates:",""])
for r in sorted([r for rows in groups.values() for r in rows],key=lambda r:r["pushed_at"] or "",reverse=True)[:5]:
    lines.append(f"- {(r['pushed_at'] or r['created_at'])[:10]} · [{safe(r['name'])}]({r['html_url']})")
lines.extend(["","---","","<div align=\"center\">","","<sub>Automatically refreshed · "+now.strftime("%Y-%m-%d")+" UTC · <a href=\"https://github.com/dariumi?tab=repositories\">Explore repositories</a></sub>","","</div>",""])
(ROOT/"README.md").write_text("\n".join(lines),encoding="utf-8")
