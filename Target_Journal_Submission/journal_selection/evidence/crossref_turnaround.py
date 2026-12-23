import sys, json, time, urllib.request, urllib.parse, statistics, datetime as dt
def get(u):
    for i in range(6):
        try:
            req=urllib.request.Request(u,headers={"User-Agent":"journal-turnaround-check/0.1"})
            with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
        except Exception as e: time.sleep(10*(i+1))
    raise RuntimeError(u)
def p(s):
    for f in ("%d %B %Y","%Y-%m-%d"):
        try: return dt.datetime.strptime(s.strip(),f).date()
        except: pass
for arg in sys.argv[1:]:
    name, issn = arg.split("=")
    u=f"https://api.crossref.org/journals/{issn}/works?"+urllib.parse.urlencode({"filter":"from-pub-date:2025-07-01,type:journal-article","rows":400,"select":"DOI,assertion"})
    try: items=get(u)["message"]["items"]
    except Exception as e: print(json.dumps({"journal":name,"error":str(e)})); continue
    ds=[]
    for it in items:
        a={x.get("name"):x.get("value") for x in it.get("assertion",[]) if x.get("value")}
        if "received" in a and "accepted" in a:
            r,c=p(a["received"]),p(a["accepted"])
            if r and c and 0<=(c-r).days<1500: ds.append((c-r).days)
    if ds:
        s=sorted(ds); q=lambda x:s[int(x*(len(s)-1))]
        print(json.dumps({"journal":name,"n":len(items),"n_hist":len(s),"median_days":statistics.median(s),"p25":q(.25),"p75":q(.75),"frac_le_60":round(sum(v<=60 for v in s)/len(s),3),"frac_le_72":round(sum(v<=72 for v in s)/len(s),3)}),flush=True)
    else: print(json.dumps({"journal":name,"n":len(items),"n_hist":0}),flush=True)
    time.sleep(4)
