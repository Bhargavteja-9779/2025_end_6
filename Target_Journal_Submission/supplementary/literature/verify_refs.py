"""Verify every candidate reference against Crossref (DOI) or OpenAlex (title search). Output: verified_refs.json"""
import json, time, urllib.request, urllib.parse, sys, re
UA={"User-Agent":"reference-verifier/0.1"}
def get(u):
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            time.sleep(5*(i+1))
        except Exception: time.sleep(5*(i+1))
    return None
cands=json.load(open("candidate_refs.json"))
out=[]
for c in cands:
    rec={"key":c["key"],"claimed":c}
    if c.get("doi"):
        m=get("https://api.crossref.org/works/"+urllib.parse.quote(c["doi"]))
        if m:
            m=m["message"]; rec.update(status="verified_doi", title=(m.get("title") or [""])[0], container=(m.get("container-title") or [""])[0],
                year=(m.get("issued",{}).get("date-parts") or [[None]])[0][0], volume=m.get("volume"), issue=m.get("issue"), page=m.get("page"),
                authors=[(a.get("family"),a.get("given")) for a in m.get("author",[])], doi=m.get("DOI"), publisher=m.get("publisher"), type=m.get("type"))
        else: rec["status"]="DOI_NOT_FOUND"
    else:
        q=urllib.parse.urlencode({"search":c["title"],"per-page":3})
        r=get("https://api.openalex.org/works?"+q)
        best=None
        for w in (r or {}).get("results",[]):
            t=(w.get("title") or "").lower(); ct=c["title"].lower()
            if re.sub(r"\W","",t)[:60]==re.sub(r"\W","",ct)[:60]: best=w; break
        if best:
            rec.update(status="verified_openalex", title=best["title"], year=best.get("publication_year"),
                container=((best.get("primary_location") or {}).get("source") or {}).get("display_name"),
                authors=[(a["author"]["display_name"],) for a in best.get("authorships",[])], doi=(best.get("doi") or "").replace("https://doi.org/",""), openalex=best["id"])
        else: rec["status"]="NOT_VERIFIED" if not c.get("grey") else "grey_literature_unverifiable"
    out.append(rec); print(rec["key"], rec["status"], "|", str(rec.get("title"))[:90], "|", rec.get("container"), rec.get("year"), flush=True)
    time.sleep(1.2)
json.dump(out,open("verified_refs.json","w"),indent=1)
