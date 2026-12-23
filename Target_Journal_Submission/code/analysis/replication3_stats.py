"""Study 3 analysis exactly as fixed in PREREGISTRATION_3.md sections 4-5."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
from avopv.statistics.tests import across_scenarios, holm
from avopv.evaluation.metrics import clopper_pearson
from avopv.utils import PATHS, save_json

R, T = PATHS["results"], PATHS["tables"]; ALPHA = 0.05
units = pd.read_csv(os.path.join(R, "rep3_units.csv")); main = pd.read_csv(os.path.join(R, "rep3_main_summary.csv"))
val = pd.read_csv(os.path.join(R, "rep3_validity_summary.csv")); lng = pd.read_csv(os.path.join(R, "rep3_long_summary.csv"))
chr_ = pd.read_csv(os.path.join(R, "rep3_chrono_summary.csv")); cpool = pd.read_csv(os.path.join(R, "rep3_chrono_pool.csv"))
harm = units.loc[units.harmful, "unit"].tolist(); ben = units.loc[~units.harmful, "unit"].tolist()
hA = units.loc[units.harmful & (units.part == "soil"), "unit"].tolist(); hB = units.loc[units.harmful & (units.part == "mango"), "unit"].tolist()
out = {"n_units": len(units), "n_harmful": len(harm), "n_benign": len(ben), "n_harm_soil": len(hA), "n_harm_mango": len(hB),
       "n_soil": int((units.part == "soil").sum()), "n_mango": int((units.part == "mango").sum())}


def md(df, name, ff=3):
    df.to_csv(os.path.join(T, f"{name}.csv"), index=False)
    with open(os.path.join(T, f"{name}.md"), "w") as fh: fh.write(df.to_markdown(index=False, floatfmt=f".{ff}f"))


def pooled(df):
    rows = []
    for m, g in df.groupby("method"):
        k = int(round((g.fa * g.n).sum())); n = int(g.n.sum()); lo, hi = clopper_pearson(k, n)
        rows.append(dict(method=m, alarms=k, n=n, fa=k / n, lo=lo, hi=hi, max_unit=float(g.fa.max()), valid=bool(hi <= ALPHA + 0.01 or k / n <= ALPHA)))
    return pd.DataFrame(rows)


# D1
d1 = pooled(val); md(d1, "table_rep3_validity", 4); out["D1"] = d1.to_dict("records")
out["D1_pass"] = bool(d1.set_index("method").loc[["AV-U-lab", "AV-A"], "valid"].all())
# D2, D3 primary
prim = across_scenarios(main, "AV-U-lab", ["B4-cusum-50k", "B9-PR-CMEB"], "rmd", harm); md(prim, "table_rep3_primary"); out["primary"] = prim.to_dict("records")
pi = prim.set_index("comparator")
out["D2_pass"] = bool(pi.loc["B4-cusum-50k", "holm_p"] < 0.05 and pi.loc["B4-cusum-50k", "hl_diff"] < 0)
out["D3_pass"] = bool(pi.loc["B9-PR-CMEB", "holm_p"] < 0.05 and pi.loc["B9-PR-CMEB", "hl_diff"] < 0)
# S1-S3 secondary family
sec = []
for part, hh in (("soil", hA), ("mango", hB)):
    if len(hh) >= 6:
        t = across_scenarios(main, "AV-U-lab", ["B4-cusum-50k", "B9-PR-CMEB"], "rmd", hh); t["test"] = f"S{1 if part == 'soil' else 2} {part}"; sec.append(t)
    else:
        out[f"note_{part}"] = f"{len(hh)} harmful units: underpowered, not tested"
pv = main[main.scenario.isin(harm)].pivot(index="scenario", columns="method", values="rmd").join(units.set_index("unit")[["part", "source", "prop", "instrument"]])
pv["cluster"] = np.where(pv.part == "soil", pv.source + "/" + pv.prop, "inst" + pv.instrument.astype(str))
cl = []
for comp in ("B4-cusum-50k", "B9-PR-CMEB"):
    dd = (pv["AV-U-lab"] - pv[comp]).groupby(pv["cluster"]).mean()
    cl.append(dict(test="S3 clusters", reference="AV-U-lab", comparator=comp, n_scenarios=len(dd), n_ref_better=int((dd < 0).sum()), n_ties=int((dd == 0).sum()),
                   n_ref_worse=int((dd > 0).sum()), hl_diff=float(np.median(dd)), wilcoxon_p=float(wilcoxon(dd[dd != 0], method="exact").pvalue)))
sec = pd.concat(sec + [pd.DataFrame(cl)], ignore_index=True); sec["holm_p"] = holm(sec.wilcoxon_p.to_numpy())
md(sec, "table_rep3_secondary"); out["secondary"] = sec.to_dict("records")
# S4 long-horizon validity of B10 (and AV-U-lab), in-domain random order
s4 = pooled(lng); md(s4, "table_rep3_long", 4); out["S4"] = s4.to_dict("records")
out["S4_B10_exceeds_alpha"] = bool(s4.set_index("method").loc["B10-iso12099", "lo"] > ALPHA)
# S5 specificity
sp = main[main.scenario.isin(ben)].copy(); sp["alarm_any"] = sp.fa_pre + (1 - sp.fa_pre) * sp.power.fillna(0)
md(sp.pivot(index="scenario", columns="method", values="alarm_any").reset_index(), "table_rep3_specificity")
out["S5_mean_alarm_benign"] = sp.groupby("method").alarm_any.mean().to_dict()
# S6 real time order (mango)
c6 = chr_.pivot(index="method", columns="order", values="fa").reset_index(); md(c6, "table_rep3_chrono", 4)
out["S6"] = c6.to_dict("records"); out["S6_pool"] = cpool.iloc[0].to_dict()
# exploratory (DEVIATIONS D18, added after S6 was seen): stratify chronological windows by their worst 200-sample exceedance rate
w = pd.read_csv(os.path.join(R, "rep3_chrono_windows.csv")); raw = pd.read_csv(os.path.join(R, "raw", "rep3_chrono.csv.gz"))
mw = raw.merge(w, on=["order", "rep"]); mw = mw[mw.order == "chronological"].copy(); mw["fa"] = mw.alarm >= 0
mw["stratum"] = np.where(mw.max_roll200 > 0.20, "local_violation", "no_local_violation")
st = mw.groupby(["method", "stratum"]).fa.mean().unstack().reset_index(); md(st, "table_rep3_chrono_strata", 4)
out["S6_strata"] = st.to_dict("records"); out["S6_strata_n"] = (w[w.order == "chronological"].max_roll200 > 0.20).value_counts().rename(index={True: "local_violation", False: "no_local_violation"}).to_dict()
out["S6_window_rate_max"] = float(w[w.order == "chronological"].window_rate.max())
# descriptives
out["mean_rmd_harmful"] = main[main.scenario.isin(harm)].groupby("method").rmd.mean().to_dict()
out["fa_pre_max"] = main.groupby("method").fa_pre.max().to_dict()
out["b10_vs_avulab"] = across_scenarios(main, "AV-U-lab", ["B10-iso12099"], "rmd", harm).to_dict("records")
rm = main[main.scenario.isin(harm)].pivot(index="scenario", columns="method", values="rmd").reset_index()
md(units.merge(rm, left_on="unit", right_on="scenario", how="left").drop(columns="scenario"), "table_rep3_units")
save_json(out, os.path.join(R, "replication3_statistics.json"))
print(json.dumps({k: out[k] for k in ("n_units", "n_harmful", "n_harm_soil", "n_harm_mango", "n_benign", "D1_pass", "D2_pass", "D3_pass", "S4_B10_exceeds_alpha")}, indent=1))
