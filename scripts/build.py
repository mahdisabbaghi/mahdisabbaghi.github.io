"""Render data/*.json into index.html at the repo root. Run: python scripts/build.py"""
import json, html, datetime, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
load = lambda n: json.loads((ROOT / "data" / f"{n}.json").read_text())
profile, news, papers = load("profile"), load("news"), load("papers")
ME = profile["name"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

def month(d):
    y, m = d.split("-")[:2]
    return f"{MONTHS[int(m) - 1]} {y}"

def authors(lst):
    out = []
    for a in lst:
        star = a.endswith("*")
        name = html.escape(a.rstrip("*"))
        if name == ME:
            name = f"<b>{name}</b>"
        out.append(name + ("*" if star else ""))
    return ", ".join(out)

def paper(p):
    links = []
    if p.get("arxiv"):
        links.append(("paper", f"https://arxiv.org/abs/{p['arxiv']}"))
    order = ["code", "poster", "dataset", "website", "slides", "video"]
    for k in sorted(p.get("links", {}), key=lambda k: order.index(k) if k in order else 99):
        links.append((k, p["links"][k]))
    ln = "".join(f'<a class="pill" href="{html.escape(u)}">{k}</a>' for k, u in links)
    eq = '<span class="eq">(* equal contribution)</span>' if any(a.endswith("*") for a in p["authors"]) else ""
    return f"""
      <li class="row" id="{p['id']}">
        <div class="meta">{html.escape(p.get('tag', ''))}<span>{p['year']}</span></div>
        <div class="body">
          <a class="ptitle" href="{('https://arxiv.org/abs/' + p['arxiv']) if p.get('arxiv') else '#'}">{html.escape(p['title'])}</a>
          <div class="authors">{authors(p['authors'])}</div>
          <div class="venue"><i>{html.escape(p['venue'])}</i>{eq}</div>
          <div class="links">{ln}</div>
        </div>
      </li>"""

news_sorted = sorted(news, key=lambda n: n["date"], reverse=True)
SHOW = 6
news_html = "".join(f'<li class="row"><div class="meta">{month(n["date"])}</div><div class="body">{n["text"]}</div></li>' for n in news_sorted[:SHOW])
older = news_sorted[SHOW:]
if older:
    news_html += '<li><details><summary>Older news</summary><ul class="rows">' + "".join(
        f'<li class="row"><div class="meta">{month(n["date"])}</div><div class="body">{n["text"]}</div></li>' for n in older) + "</ul></details></li>"

sel = sorted([p for p in papers if p.get("selected")], key=lambda p: (p["year"], p.get("arxiv", "")), reverse=True)
papers_html = "".join(paper(p) for p in sel)
links_html = ' <span class="dot">·</span> '.join(f'<a href="{html.escape(l["href"])}">{l["label"]}</a>' for l in profile["links"])
bio_html = "".join(f"<p>{b}</p>" for b in profile["bio"])
try:
    _d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "data"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    _d = datetime.date.fromisoformat(_d) if _d else datetime.date.today()
except Exception:
    _d = datetime.date.today()
updated = _d.strftime("%B %-d, %Y")
jsonld = json.dumps({
    "@context": "https://schema.org", "@type": "Person", "name": ME,
    "url": "https://mahdisabbaghi.github.io/", "image": "https://mahdisabbaghi.github.io/assets/photo.jpg",
    "jobTitle": "PhD student", "affiliation": {"@type": "CollegeOrUniversity", "name": "University of Pennsylvania"},
    "alumniOf": {"@type": "CollegeOrUniversity", "name": "Sharif University of Technology"},
    "knowsAbout": ["Large language models", "Post-training", "Reinforcement learning", "Distillation", "AI safety"],
    "sameAs": [l["href"] for l in profile["links"] if l["href"].startswith("http")],
})

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{ME} · University of Pennsylvania</title>
<link rel="canonical" href="https://mahdisabbaghi.github.io/">
<script type="application/ld+json">{jsonld}</script>
<meta name="description" content="{ME} is a PhD student at the University of Pennsylvania working on post-training of large language models: reinforcement learning, distillation and fine-tuning.">
<meta property="og:title" content="{ME}">
<meta property="og:description" content="PhD student at UPenn working on post-training of large language models.">
<meta property="og:image" content="https://mahdisabbaghi.github.io/assets/photo.jpg">
<meta property="og:url" content="https://mahdisabbaghi.github.io/">
<meta property="og:type" content="profile">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='7' fill='%23011F5B'/><text x='16' y='22' font-family='Georgia' font-size='17' fill='white' text-anchor='middle'>MS</text></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap" rel="stylesheet">
<style>
:root {{ --ink:#1a1a1a; --muted:#6b6b6b; --faint:#9a9a9a; --rule:#e8e8e6; --bg:#fdfdfc; --accent:#1d4e9e; --pill:#f2f2f0; }}
@media (prefers-color-scheme: dark) {{ :root {{ --ink:#ececea; --muted:#a3a3a0; --faint:#77777a; --rule:#2a2a2c; --bg:#141415; --accent:#8db4f2; --pill:#222224; }} }}
* {{ box-sizing:border-box; }}
html {{ -webkit-text-size-adjust:100%; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:15.5px/1.65 Inter, system-ui, -apple-system, sans-serif; }}
main {{ max-width:760px; margin:0 auto; padding:72px 28px 56px; }}
a {{ color:var(--accent); text-decoration:none; }}
a:hover {{ text-decoration:underline; text-underline-offset:3px; }}
header {{ display:grid; grid-template-columns:1fr 168px; gap:44px; align-items:start; }}
h1 {{ font-family:"Source Serif 4", Georgia, serif; font-weight:600; font-size:38px; line-height:1.1; letter-spacing:-0.01em; margin:0 0 6px; }}
.role {{ color:var(--muted); margin:0 0 22px; }}
.bio p {{ margin:0 0 12px; }}
.contact {{ margin-top:18px; font-size:14.5px; }}
.contact a {{ white-space:nowrap; }}
.dot {{ color:var(--faint); margin:0 5px; }}
.photo {{ width:168px; aspect-ratio:4/5; object-fit:cover; border-radius:4px; margin-top:6px; }}
h2 {{ font-family:"Source Serif 4", Georgia, serif; font-weight:600; font-size:22px; margin:60px 0 14px; padding-bottom:10px; border-bottom:1px solid var(--rule); }}
ul.rows, .rows ul {{ list-style:none; margin:0; padding:0; }}
.row {{ display:grid; grid-template-columns:96px 1fr; gap:20px; padding:9px 0; }}
.meta {{ font-size:12.5px; letter-spacing:.02em; color:var(--faint); padding-top:3px; font-variant-numeric:tabular-nums; }}
.papers .row {{ padding:14px 0; }}
.papers .meta {{ color:var(--accent); font-weight:600; text-transform:uppercase; font-size:11.5px; letter-spacing:.06em; }}
.papers .meta span {{ display:block; color:var(--faint); font-weight:400; margin-top:2px; }}
.ptitle {{ color:var(--ink); font-weight:600; }}
.authors {{ color:var(--muted); font-size:14.5px; margin-top:2px; }}
.authors b {{ color:var(--ink); font-weight:600; }}
.venue {{ font-size:14.5px; color:var(--muted); }}
.eq {{ margin-left:8px; font-size:12.5px; color:var(--faint); white-space:nowrap; }}
.links {{ margin-top:7px; display:flex; flex-wrap:wrap; gap:6px; }}
.pill {{ font-size:12px; line-height:1; padding:6px 10px; border-radius:999px; background:var(--pill); color:var(--ink); }}
.pill:hover {{ text-decoration:none; background:var(--accent); color:var(--bg); }}
details summary {{ cursor:pointer; color:var(--muted); font-size:14px; padding:10px 0 4px 116px; }}
.more {{ margin:10px 0 0 116px; font-size:14.5px; }}
footer {{ margin-top:72px; padding-top:16px; border-top:1px solid var(--rule); color:var(--faint); font-size:12.5px; }}
@media (max-width:640px) {{
  main {{ padding:44px 20px 40px; }}
  header {{ grid-template-columns:minmax(0,1fr); gap:20px; }}
  .photo {{ grid-row:1; width:132px; }}
  h1 {{ font-size:32px; }}
  .row {{ grid-template-columns:minmax(0,1fr); gap:2px; }}
  .papers .meta span {{ display:inline; margin-left:6px; }}
  details summary, .more {{ padding-left:0; margin-left:0; }}
}}
</style>
</head>
<body>
<main>
  <header>
    <div>
      <h1>{ME}</h1>
      <p class="role">{html.escape(profile['title'])}</p>
      <div class="bio">{bio_html}</div>
      <div class="contact">{links_html}</div>
    </div>
    <img class="photo" src="{profile['photo']}" alt="Photo of {ME}">
  </header>

  <section>
    <h2>News</h2>
    <ul class="rows">{news_html}</ul>
  </section>

  <section class="papers">
    <h2>Selected Papers</h2>
    <ul class="rows">{papers_html}</ul>
    <p class="more">Full list on <a href="{profile['scholar']}">Google Scholar</a>.</p>
  </section>

  <footer>Last updated {updated}</footer>
</main>
</body>
</html>
"""

(ROOT / "index.html").write_text(page)
(ROOT / ".nojekyll").write_text("")
(ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://mahdisabbaghi.github.io/sitemap.xml\n")
(ROOT / "sitemap.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://mahdisabbaghi.github.io/</loc><lastmod>{_d.isoformat()}</lastmod></url>
</urlset>
""")
print("built index.html:", len(sel), "papers,", len(news), "news")
