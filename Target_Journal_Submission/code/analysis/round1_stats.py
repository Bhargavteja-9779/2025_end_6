"""Internal review round 1 (exploratory; DEVIATIONS.md D22-D25): summaries and tests.
Reads results of experiments/round1_additions.py (D22-D24) and stored study 1-3 results (D25).
Writes results/round1_statistics.json and tables/table_r1_*.csv|md."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
from avopv.statistics.tests import across_scenarios, within_scenario, holm, hodges_lehmann
from avopv.evaluation.metrics import clopper_pearson, per_rep_change
from avopv.utils import PATHS, save_json

R, T = PATHS["results"], PATHS["tables"]; P0, ALPHA, BUD = 0.10, 0.05, 0.05
if not os.path.exists(os.path.join(R, "r1_ramp_summary.csv")): sys.exit(0)
rd = lambda n: pd.read_csv(os.path.join(R, n)); out = {}


def md(df, name, ff=3):
    df.to_csv(os.path.join(T, f"{name}.csv"), index=False)
    with open(os.path.join(T, f"{name}.md"), "w") as fh: fh.write(df.to_markdown(index=False, floatfmt=f".{ff}f"))


def tests_rec(df, ref, comps, units):
    t = across_scenarios(df, ref, comps, "rmd", units); return t.to_dict("records")


u2, u3 = rd("rep_units.csv"), rd("rep3_units.csv"); sc1 = rd("scenarios.csv")
h1 = sc1.loc[sc1.rate_tgt > P0, "unit"].tolist(); h2 = u2.loc[u2.harmful, "unit"].tolist(); h3 = u3.loc[u3.harmful, "unit"].tolist(); h23 = h2 + h3
m2, m3 = rd("rep_main_summary.csv"), rd("rep3_main_summary.csv"); m23 = pd.concat([m2, m3], ignore_index=True)

# ---- D22 detector threshold ------------------------------------------------------------------------------------
db = rd("r1_detector_boundary.csv"); rows = []
for (m, h), g in db.groupby(["method", "horizon"]):
    k = int(round((g.fa * g.n).sum())); n = int(g.n.sum()); lo, hi = clopper_pearson(k, n)
    rows.append(dict(method=m, horizon=int(h), fa=k / n, lo=lo, hi=hi, max_unit=float(g.fa.max()), n=n))
dbp = pd.DataFrame(rows); out["det_boundary"] = dbp.to_dict("records")
lp = rd("r1_detector_longpre.csv"); hl = lp.scenario.unique().tolist()
lt = across_scenarios(lp, "B4-cusum-50k", ["AV-A-det50k", "AV-U-det50k", "AV-A-det", "AV-U-det", "AV-A"], "rmd", hl)
out["det_longpre_tests"] = lt.to_dict("records"); out["det_longpre_n"] = len(hl)
lm = lp.groupby("method").agg(rmd_mean=("rmd", "mean"), power_mean=("power", "mean"), fa_pre_max=("fa_pre", "max")).reset_index()
tab = dbp[dbp.horizon.isin([2000, 20000])].pivot(index="method", columns="horizon", values="fa").rename(columns={2000: "fa_boundary_2000", 20000: "fa_boundary_20000"}).reset_index()
tab = tab.merge(lm, on="method", how="right")
d = lt.set_index("comparator")
tab["vs_B4_50k_faster"] = tab.method.map(lambda m: int(d.loc[m, "n_ref_worse"]) if m in d.index else np.nan)   # comparator faster than B4-50k
tab["vs_B4_50k_slower"] = tab.method.map(lambda m: int(d.loc[m, "n_ref_better"]) if m in d.index else np.nan)
tab["holm_p"] = tab.method.map(lambda m: float(d.loc[m, "holm_p"]) if m in d.index else np.nan)
order = ["AV-A", "AV-A-det", "AV-U-det", "AV-A-det50k", "AV-U-det50k", "B4-cusum-50k"]
tab = tab.set_index("method").loc[order].reset_index(); md(tab, "table_r1_detector"); out["det_table"] = tab.to_dict("records")

# ---- D23 gradual drift -----------------------------------------------------------------------------------------
rp = rd("r1_ramp_summary.csv"); rp["unit"] = rp.scenario
r23 = rp[rp.study.isin([2, 3])]; r1 = rp[rp.study == 1]
t23 = across_scenarios(r23, "AV-U-lab", ["B4-cusum-50k", "B9-PR-CMEB"], "rmd"); out["ramp_23"] = t23.to_dict("records")
t1 = across_scenarios(r1, "AV-U-lab", ["B4-cusum-50k", "B9-PR-CMEB"], "rmd"); out["ramp_1"] = t1.to_dict("records")
ta = across_scenarios(rp, "AV-A", ["B4-cusum-50k"], "rmd"); out["ramp_AV_A_all"] = ta.to_dict("records")
rt = rp.groupby(["study", "method"]).agg(units=("scenario", "nunique"), rmd_mean=("rmd", "mean"), power_mean=("power", "mean"), fa_pre_max=("fa_pre", "max")).reset_index()
ts = []
for s, g in rp.groupby("study"):
    t = across_scenarios(g, "AV-U-lab", ["AV-A", "B4-cusum-50k", "B9-PR-CMEB"], "rmd")
    for r in t.itertuples(): ts.append(dict(study=s, method=r.comparator, ulab_faster=r.n_ref_better, ties=r.n_ties, ulab_slower=r.n_ref_worse, hl=r.hl_diff))
rt = rt.merge(pd.DataFrame(ts), on=["study", "method"], how="left"); md(rt, "table_r1_ramp"); out["ramp_table"] = rt.to_dict("records")
out["ramp_fa_pre_max"] = float(rp.fa_pre.max())
# abrupt-change comparison on the same units (stored main results)
out["abrupt_23"] = across_scenarios(m23, "AV-U-lab", ["B4-cusum-50k", "B9-PR-CMEB"], "rmd", h23).to_dict("records")

# ---- D24 tablets with an analytical limit ----------------------------------------------------------------------
tl = rd("r1_tablet_limit.csv"); out["tablet"] = dict(lam=float(tl.lam.iloc[0]), lam_prereg=float(tl.lam_prereg.iloc[0]), mean_ref=float(tl.mean_ref_val.iloc[0]),
                                                      rate_in=float(tl.rate_in.iloc[0]), rate_tgt=float(tl.rate_tgt.iloc[0]),
                                                      alarm_any=tl.set_index("method").alarm_any.to_dict(), rmd=tl.set_index("method").rmd.to_dict())

# ---- D25a: per-unit significance and size of the study 2-3 differences ------------------------------------------
pr = pd.concat([per_rep_change(pd.read_csv(os.path.join(R, "raw", f))) for f in ("rep_main.csv.gz", "rep3_main.csv.gz")], ignore_index=True)
pv = m23.pivot(index="scenario", columns="method", values="rmd").loc[h23]; pw = m23.pivot(index="scenario", columns="method", values="power").loc[h23]
for c in ("B4-cusum-50k", "B9-PR-CMEB"):
    ws = pd.DataFrame([dict(scenario=u, **within_scenario(pr[pr.scenario == u], "AV-U-lab", c)) for u in h23])
    dlt = (pv["AV-U-lab"] - pv[c])
    out[f"d25a_{c}"] = dict(n=len(h23), sig_faster=int((ws.ci_hi < 0).sum()), sig_slower=int((ws.ci_lo > 0).sum()),
                            faster_ge20=int((dlt <= -1 / BUD).sum()), faster_lt20=int(((dlt < 0) & (dlt > -1 / BUD)).sum()), ties=int((dlt == 0).sum()),
                            slower=int((dlt > 0).sum()), refs_gain_median=float(np.median(-dlt * BUD)), refs_gain_max=float(np.max(-dlt * BUD)),
                            both_power_lt02=int(((pw["AV-U-lab"] < 0.2) & (pw[c] < 0.2)).sum()), ulab_power_lt02=int((pw["AV-U-lab"] < 0.2).sum()),
                            power_mean_ulab=float(pw["AV-U-lab"].mean()), power_mean_comp=float(pw[c].mean()))

# ---- D25b: study 1 with the corn units collapsed into clusters ---------------------------------------------------
x1 = pd.concat([rd("exp_main_summary.csv"), rd("exp_x_main_summary.csv")], ignore_index=True)
p1 = x1[x1.scenario.isin(h1)].pivot_table(index="scenario", columns="method", values="rmd")
cl2 = p1.index.map(lambda u: u.split("-")[0] if u.startswith(("S14", "S15")) else u); cl1 = p1.index.map(lambda u: "corn" if u.startswith(("S14", "S15")) else u)
rows = []
for lab, cl in (("two_corn_clusters", cl2), ("one_corn_cluster", cl1)):
    rr = []
    for ref in ("AV-A", "AV-U-lab"):
        dd = (p1[ref] - p1["B4-cusum-50k"]).groupby(cl).mean().to_numpy(); nz = dd[dd != 0]
        rr.append(dict(clustering=lab, reference=ref, comparator="B4-cusum-50k", n=len(dd), better=int((dd < 0).sum()), ties=int((dd == 0).sum()),
                       worse=int((dd > 0).sum()), hl=hodges_lehmann(dd), p=float(wilcoxon(nz, method="exact").pvalue) if len(nz) else 1.0))
    hp = holm([r["p"] for r in rr]); [r.update(holm_p=float(h)) for r, h in zip(rr, hp)]; rows += rr
out["d25b"] = rows; out["d25b_n_corn_harm"] = int(sum(u.startswith(("S14", "S15")) for u in h1))

# ---- D25c: planning rule on real units --------------------------------------------------------------------------
def kl(p, q): return p * np.log(p / q) + (1 - p) * np.log((1 - p) / (1 - q))
uu = pd.concat([u2.assign(study=2), u3.assign(study=3)], ignore_index=True).set_index("unit")
g = pr[(pr.method == "AV-U-lab") & pr.scenario.isin(h23) & ~pr.false_alarm_pre]
rows = []
for u, gg in g.groupby("scenario"):
    pw_ = gg.detected.mean()
    if pw_ < 0.8: continue
    p1_ = float(uu.loc[u, "rate_tgt"]); bound = np.log(1 / ALPHA) / kl(p1_, P0); det = gg[gg.detected]
    rows.append(dict(unit=u, study=int(uu.loc[u, "study"]), p1=p1_, power=pw_, bound=bound, refs_mean=float(det.refs_to_detect.mean()),
                     refs_median=float(det.refs_to_detect.median()), ratio_mean=float(det.refs_to_detect.mean() / bound), ratio_median=float(det.refs_to_detect.median() / bound)))
pl = pd.DataFrame(rows).sort_values("p1"); md(pl, "table_r1_planning_real", 2); out["d25c"] = pl.to_dict("records")
mid = pl[(pl.p1 >= 0.2) & (pl.p1 <= 0.8)]
out["d25c_summary"] = dict(n=len(pl), ratio_mean_min=float(pl.ratio_mean.min()), ratio_mean_max=float(pl.ratio_mean.max()),
                           ratio_median_min=float(pl.ratio_median.min()), ratio_median_max=float(pl.ratio_median.max()),
                           n_mid=len(mid), mid_ratio_mean_min=float(mid.ratio_mean.min()) if len(mid) else np.nan, mid_ratio_mean_max=float(mid.ratio_mean.max()) if len(mid) else np.nan,
                           p1_min=float(pl.p1.min()), p1_max=float(pl.p1.max()))
save_json(out, os.path.join(R, "round1_statistics.json"))
print(json.dumps({k: v for k, v in out.items() if k.startswith(("d25a", "d25b", "d25c_summary", "tablet", "ramp_23", "ramp_1"))}, indent=1, default=str))
