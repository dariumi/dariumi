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
def card(r,status):
    name=esc(r["name"])
    desc=r.get("description") or config["descriptions"].get(r["name"],"An independent project")
    import textwrap
    chunks=textwrap.wrap(desc,width=48)[:3]
    colors={"New":"#f5c77d","Active":"#8cddd0","Maintained":"#c7a6fa","Quiet":"#b9a9c5","Experimental":"#f5c77d","On hold":"#b9a9c5","Archived":"#b9a9c5"}
    color=colors[status]
    body="".join(f'<text x="20" y="{83+i*17}" fill="#e1d5e5" font-size="12">{esc(t)}</text>' for i,t in enumerate(chunks))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="160" viewBox="0 0 360 160"><rect x="1" y="1" width="358" height="158" rx="15" fill="#241e30" stroke="#58445e"/><path d="M20 17h45" stroke="{color}" stroke-width="3" stroke-linecap="round"/><g font-family="Verdana,sans-serif"><text x="20" y="42" font-size="17" font-weight="bold" fill="#f6e8f4">{name}</text><text x="20" y="61" font-size="10" fill="{color}">{esc(status.upper())} · {esc(r.get("language") or "PROJECT")}</text>{body}<text x="20" y="145" font-size="10" fill="#b9a9c5">Updated {r["pushed_at"][:10]} · ★ {r.get("stargazers_count",0)}</text></g></svg>'
recent=sorted([(r,k) for k,rows in groups.items() for r in rows if not r["archived"]],key=lambda pair:pair[0]["pushed_at"],reverse=True)
out=ROOT/"assets/generated"
out.mkdir(exist_ok=True)
for old in out.glob("project-*.svg"): old.unlink()
lines=['<div align="center">','']
if season=="winter" and (ROOT/"assets/winter.png").exists():
    lines+=['<img src="assets/garland.svg" width="100%" alt="Festive lights">','','<img src="assets/winter.png" width="100%" alt="Daria in her winter workshop">','']
lines+=["# Daria's little universe","",greeting,"","**Machine learning · Voice · Privacy · Creative systems**","","[Website](https://arkonova.network) · [Repositories](https://github.com/dariumi?tab=repositories)","","</div>","","## ✦ Inside the workshop","","> **Daria · "+mood+"** — "+note,""]
total=sum(map(len,groups.values()))
segments=[]; x=20
palette=["#f5c77d","#8cddd0","#c7a6fa","#b9a9c5","#ee9fc6","#8a829c","#696478"]
for (k,rows),color in zip(groups.items(),palette):
    w=680*len(rows)/max(total,1)
    if w: segments.append(f'<rect x="{x}" y="45" width="{w}" height="12" fill="{color}"/>')
    x+=w
summary=f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="100" viewBox="0 0 720 100"><rect width="720" height="100" rx="14" fill="#241e30"/><g font-family="Verdana,sans-serif"><text x="20" y="29" fill="#f6e8f4" font-size="15">{total} public projects · {len(groups["New"])} new · {len(groups["Active"])} active</text>{"".join(segments)}<text x="20" y="80" fill="#cbbbd1" font-size="12">{len(groups["Maintained"])} recent · {len(groups["Quiet"])} quiet · based on last push</text></g></svg>'
(out/"activity.svg").write_text(summary)
lines+=['<img src="assets/generated/activity.svg" width="100%" alt="Public project activity summary">',"","## ✧ Latest creations","","<div align=\"center\">",""]
for i,(r,k) in enumerate(recent[:6]):
    path=f"assets/generated/project-{i}.svg"
    (ROOT/path).write_text(card(r,k))
    lines.append(f'<a href="{esc(r["html_url"])}"><img src="{path}" width="48%" alt="{esc(r["name"])} — {esc(k)}"></a>')
    if i%2==1: lines.append("")
lines+=["","</div>","","## ♡ Daria's diary",""]
for r,k in recent[:3]: lines.append(f'- **{r["pushed_at"][:10]}** · [{r["name"]}]({r["html_url"]}) — repository update')
lines+=["","<details>","<summary>Explore the entire project universe</summary>",""]
for k,rows in groups.items():
    if rows:
        lines += [f"**{k} · {len(rows)}**",""]+[f'- [{r["name"]}]({r["html_url"]})' for r in rows]+[""]
lines+=["</details>","","---","","<div align=\"center\">","",f"<sub>Made with care ♡ · Refreshed {now:%Y-%m-%d} UTC</sub>","","</div>",""]
(ROOT/"README.md").write_text("\n".join(lines),encoding="utf-8")
