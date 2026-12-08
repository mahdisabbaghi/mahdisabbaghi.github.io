"""Nightly sync: new arXiv papers -> papers.json (+ a news item); code links from GitHub READMEs.
Run: python scripts/update.py"""
import json, re, datetime, pathlib, urllib.request, urllib.parse
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data"
load = lambda n: json.loads((D / f"{n}.json").read_text())
profile, news, papers = load("profile"), load("news"), load("papers")
NS = {"a": "http://www.w3.org/2005/Atom"}

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "smahdi.github.io-updater"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:40]

changed = False
known = {p.get("arxiv") for p in papers}

# 1) New arXiv papers by this author
q = urllib.parse.urlencode({"search_query": f'au:"{profile["arxiv_author"]}"', "max_results": 100, "sortBy": "submittedDate"})
feed = ET.fromstring(get("http://export.arxiv.org/api/query?" + q))
for e in feed.findall("a:entry", NS):
    aid = re.sub(r"v\d+$", "", e.find("a:id", NS).text.rsplit("/abs/", 1)[1])
    if aid in known:
        continue
    title = " ".join(e.find("a:title", NS).text.split())
    pub = e.find("a:published", NS).text[:10]
    names = [a.find("a:name", NS).text for a in e.findall("a:author", NS)]
    pid = slug(title)
    papers.insert(0, {"id": pid, "arxiv": aid, "title": title, "authors": names, "venue": "arXiv preprint",
                      "year": int(pub[:4]), "tag": "Preprint", "selected": True, "links": {}, "auto": True})
    news.insert(0, {"date": pub[:7], "text": f'New preprint: <a href="#{pid}">{title}</a>.', "auto": True})
    known.add(aid)
    changed = True
    print("new paper:", aid, title)

# 2) Code links: any of my repos whose README cites the paper's arXiv id
try:
    repos = json.loads(get(f"https://api.github.com/users/{profile['github_user']}/repos?per_page=100"))
    for r in repos:
        if r.get("fork"):
            continue
        try:
            readme = get(f"https://raw.githubusercontent.com/{r['full_name']}/HEAD/README.md").decode("utf8", "ignore")
        except Exception:
            continue
        ids = set(re.findall(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", readme))
        for p in papers:
            if p.get("arxiv") in ids and "code" not in p.setdefault("links", {}):
                p["links"]["code"] = r["html_url"]
                changed = True
                print("code link:", p["id"], r["html_url"])
except Exception as ex:
    print("github sync skipped:", ex)

if changed:
    (D / "papers.json").write_text(json.dumps(papers, indent=2, ensure_ascii=False) + "\n")
    (D / "news.json").write_text(json.dumps(news, indent=2, ensure_ascii=False) + "\n")
print("changed" if changed else "no changes")
