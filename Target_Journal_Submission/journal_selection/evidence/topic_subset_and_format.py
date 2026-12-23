"""Topic-matched (chemometrics/ML, excluding fluorescent-probe chemistry) acceptance times and abstract-format check
for Analytica Chimica Acta and Talanta, from PubMed article-history dates. Run: python topic_subset_and_format.py"""
import json, time, urllib.request, urllib.parse, statistics, datetime as dt, collections
import xml.etree.ElementTree as ET
E="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
def get(u):
    for i in range(5):
        try:
            with urllib.request.urlopen(u,timeout=60) as r: return r.read()
        except Exception: time.sleep(3*(i+1))
def d(n):
    try: return dt.date(int(n.findtext("Year")),int(n.findtext("Month")),int(n.findtext("Day")))
    except Exception: return None
TOPIC='(chemometric*[tiab] OR "partial least squares"[tiab] OR "multivariate calibration"[tiab] OR "machine learning"[tiab] OR "calibration transfer"[tiab] OR "conformal"[tiab]) AND (spectroscop*[tiab] OR spectra[tiab] OR spectral[tiab])'
EXCL='NOT (probe[ti] OR fluorescen*[ti] OR aptasensor[ti] OR "fluorescent"[ti])'
out={}
for ta in ["Anal Chim Acta","Talanta"]:
    q=urllib.parse.urlencode({"db":"pubmed","term":f'"{ta}"[ta] AND {TOPIC} {EXCL} AND journal article[pt] NOT review[pt]',"mindate":"2024/01/01","maxdate":"2026/12/31","datetype":"pdat","retmax":600,"retmode":"json"})
    ids=json.loads(get(E+"esearch.fcgi?"+q))["esearchresult"]["idlist"]; time.sleep(.4)
    durs=[]; labels=collections.Counter(); n_abs=0; titles=[]
    for k in range(0,len(ids),200):
        x=get(E+"efetch.fcgi?"+urllib.parse.urlencode({"db":"pubmed","id":",".join(ids[k:k+200]),"retmode":"xml"})); time.sleep(.4)
        for a in ET.fromstring(x).iter("PubmedArticle"):
            h={p.get("PubStatus"):d(p) for p in a.iter("PubMedPubDate")}
            ab=a.findall(".//Abstract/AbstractText")
            if ab: n_abs+=1; labels.update({(t.get("Label") or "<unlabelled>") for t in ab})
            if h.get("received") and h.get("accepted"):
                v=(h["accepted"]-h["received"]).days
                if 0<=v<1500: durs.append(v); titles.append((v,a.findtext(".//ArticleTitle")))
    s=sorted(durs); q_=lambda p:s[int(p*(len(s)-1))]
    out[ta]={"n_topic_papers":len(ids),"n_with_history":len(s),"median_days":statistics.median(s),"p25":q_(.25),"p75":q_(.75),
             "frac_le_60":round(sum(v<=60 for v in s)/len(s),3),"frac_le_72":round(sum(v<=72 for v in s)/len(s),3),
             "abstract_section_labels(top)":labels.most_common(8),"n_with_abstract":n_abs,"example_titles":[t for _,t in titles[:12]]}
json.dump(out,open("topic_subset_and_format.json","w"),indent=1); print(json.dumps(out,indent=1))
