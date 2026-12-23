"""Empirical submission->acceptance from PubMed article history (received/accepted dates)."""
import sys, time, json, urllib.request, urllib.parse, statistics, datetime as dt
import xml.etree.ElementTree as ET
E="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: return r.read()
        except Exception as e:
            time.sleep(3*(i+1))
    raise RuntimeError(url)
def d(node):
    try: return dt.date(int(node.findtext("Year")), int(node.findtext("Month")), int(node.findtext("Day")))
    except Exception: return None
def journal(ta, mindate="2025/07/01", maxdate="2026/12/31", n=400):
    q=urllib.parse.urlencode({"db":"pubmed","term":f'"{ta}"[ta] AND journal article[pt] NOT review[pt]',"mindate":mindate,"maxdate":maxdate,"datetype":"pdat","retmax":n,"retmode":"json","sort":"pub_date"})
    ids=json.loads(get(E+"esearch.fcgi?"+q))["esearchresult"]["idlist"]; time.sleep(0.4)
    durs=[]
    for k in range(0,len(ids),200):
        x=get(E+"efetch.fcgi?"+urllib.parse.urlencode({"db":"pubmed","id":",".join(ids[k:k+200]),"retmode":"xml"})); time.sleep(0.4)
        for art in ET.fromstring(x).iter("PubmedArticle"):
            h={p.get("PubStatus"):d(p) for p in art.iter("PubMedPubDate")}
            if h.get("received") and h.get("accepted"):
                v=(h["accepted"]-h["received"]).days
                if 0<=v<1500: durs.append(v)
    if not durs: return {"journal":ta,"n_ids":len(ids),"n_with_history":0}
    s=sorted(durs); q=lambda p:s[int(p*(len(s)-1))]
    return {"journal":ta,"n_ids":len(ids),"n_with_history":len(s),"median_days":statistics.median(s),"p25":q(.25),"p75":q(.75),
            "frac_le_60":round(sum(v<=60 for v in s)/len(s),3),"frac_le_72":round(sum(v<=72 for v in s)/len(s),3)}
if __name__=="__main__":
    for ta in sys.argv[1:]:
        try: print(json.dumps(journal(ta)),flush=True)
        except Exception as e: print(json.dumps({"journal":ta,"error":str(e)}),flush=True)
