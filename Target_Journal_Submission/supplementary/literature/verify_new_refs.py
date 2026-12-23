"""Verify references added after the first verification pass (Crossref DOI or arXiv id); merge into verified_refs.json."""
import json, time, urllib.request, urllib.parse, re
UA = {"User-Agent": "reference-verifier/0.1"}
def get(u, js=True):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r: return json.load(r) if js else r.read().decode()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(5 * (i + 1))
        except Exception: time.sleep(5 * (i + 1))
cands = json.load(open("candidate_refs.json")); ver = json.load(open("verified_refs.json")); done = {v["key"] for v in ver}
for c in cands:
    if c["key"] in done: continue
    rec = {"key": c["key"], "claimed": c}
    if c.get("doi"):
        m = get("https://api.crossref.org/works/" + urllib.parse.quote(c["doi"]))
        if m:
            m = m["message"]; rec.update(status="verified_doi", title=(m.get("title") or [""])[0], container=(m.get("container-title") or [""])[0],
                year=(m.get("issued", {}).get("date-parts") or [[None]])[0][0], volume=m.get("volume"), issue=m.get("issue"), page=m.get("page"),
                article_number=m.get("article-number"), authors=[(a.get("family"), a.get("given")) for a in m.get("author", [])], doi=m.get("DOI"),
                publisher=m.get("publisher"), type=m.get("type"))
        else: rec["status"] = "DOI_NOT_FOUND"
    elif c.get("arxiv"):
        x = get("http://export.arxiv.org/api/query?id_list=" + c["arxiv"], js=False) or ""
        t = re.findall(r"<entry>.*?<title>(.*?)</title>", x, re.S)
        au = re.findall(r"<name>(.*?)</name>", x)
        if t: rec.update(status="verified_arxiv", title=" ".join(t[0].split()), authors=[(a,) for a in au], container="arXiv:" + c["arxiv"],
                         year=int("20" + c["arxiv"][:2]))
        else: rec["status"] = "NOT_VERIFIED"
    else: rec["status"] = "grey_literature_unverifiable"
    ver.append(rec); print(rec["key"], rec["status"], "|", str(rec.get("title"))[:100], "|", rec.get("container"), rec.get("year"), rec.get("authors", [])[:3], flush=True)
    time.sleep(1.5)
json.dump(ver, open("verified_refs.json", "w"), indent=1)
