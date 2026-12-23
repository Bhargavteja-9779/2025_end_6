"""Study 2 analysis exactly as fixed in PREREGISTRATION_2.md section 4-5."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd
from avopv.statistics.tests import across_scenarios, holm
from avopv.evaluation.metrics import clopper_pearson
from avopv.utils import PATHS, save_json

R, T = PATHS["results"], PATHS["tables"]; ALPHA, P0 = 0.05, 0.10
units = pd.read_csv(os.path.join(R, "rep_units.csv")); main = pd.read_csv(os.path.join(R, "rep_main_summary.csv"))
val = pd.read_csv(os.path.join(R, "rep_validity_summary.csv"))
harm = units.loc[units.harmful, "unit"].tolist(); ben = units.loc[~units.harmful, "unit"].tolist()
out = {"n_units": len(units), "n_harmful": len(harm), "n_benign": len(ben), "harmful": harm, "benign": ben}


def md(df, name, ff=3):
    df.to_csv(os.path.join(T, f"{name}.csv"), index=False)
    with open(os.path.join(T, f"{name}.md"), "w") as fh: fh.write(df.to_markdown(index=False, floatfmt=f".{ff}f"))


# C1 validity
c1 = []
for m, g in val.groupby("method"):
    k = int(round((g.fa * g.n).sum())); n = int(g.n.sum()); lo, hi = clopper_pearson(k, n)
    c1.append(dict(method=m, alarms=k, n=n, fa=k / n, lo=lo, hi=hi, max_unit=float(g.fa.max()), valid=bool(hi <= ALPHA + 0.01 or k / n <= ALPHA)))
c1 = pd.DataFrame(c1); md(c1, "table_rep_validity", 4); out["C1"] = c1.to_dict("records")
out["C1_pass"] = bool(c1.set_index("method").loc[["AV-U-lab", "AV-A"], "valid"].all())
# C2, C3 (primary family, Holm over 2)
if len(harm) >= 6:
    prim = across_scenarios(main, "AV-U-lab", ["B4-cusum-50k", "B9-PR-CMEB"], "rmd", harm)
    sec = pd.concat([across_scenarios(main, "AV-A", ["B4-cusum-50k"], "rmd", harm), across_scenarios(main, "AV-A-lab", ["AV-U-lab"], "rmd", harm),
                     across_scenarios(main, "AV-U-lab", ["B4-cusum"], "rmd", harm)], ignore_index=True)
    sec["holm_p"] = holm(sec.wilcoxon_p.to_numpy())
    md(prim, "table_rep_primary"); md(sec, "table_rep_secondary"); out["primary"] = prim.to_dict("records"); out["secondary"] = sec.to_dict("records")
    out["C2_pass"] = bool(prim.set_index("comparator").loc["B4-cusum-50k"].pipe(lambda r: r.holm_p < 0.05 and r.hl_diff < 0))
    out["C3_pass"] = bool(prim.set_index("comparator").loc["B9-PR-CMEB"].pipe(lambda r: r.holm_p < 0.05 and r.hl_diff < 0))
else:
    out["C2_pass"] = out["C3_pass"] = None; out["note"] = "fewer than 6 harmful units: C2/C3 underpowered, not tested"
# S4 specificity on benign units
sp = main[main.scenario.isin(ben) & main.method.isin(["AV-U-lab", "AV-A", "B4-cusum", "B8-bias-cusum", "B6-QT2-cusum", "B7-CTM"])].copy()
sp["alarm_any"] = sp.fa_pre + (1 - sp.fa_pre) * sp.power.fillna(0)
spt = sp.pivot(index="scenario", columns="method", values="alarm_any").reset_index(); md(spt, "table_rep_specificity")
out["S4_mean_alarm_benign"] = sp.groupby("method").alarm_any.mean().to_dict()
out["mean_rmd_harmful"] = main[main.scenario.isin(harm)].groupby("method").rmd.mean().to_dict()
out["fa_pre_max"] = main.groupby("method").fa_pre.max().to_dict()
rm = main[main.scenario.isin(harm)].pivot(index="scenario", columns="method", values="rmd").reset_index()
md(units.merge(rm, left_on="unit", right_on="scenario", how="left").drop(columns="scenario"), "table_rep_units")
# exploratory sensitivity (DEVIATIONS D17): units sharing a calibration or a target library are not independent.
# Average the paired RMD differences within each cluster, then test across clusters (exact Wilcoxon signed-rank).
from scipy.stats import wilcoxon
pv = main[main.scenario.isin(harm)].pivot(index="scenario", columns="method", values="rmd").join(units.set_index("unit")[["kind", "prop", "target"]])
pv["cal"] = pv.kind + "/" + pv.prop; cl = []
for by in ("cal", "target"):
    for ref, comp in (("AV-U-lab", "B4-cusum-50k"), ("AV-U-lab", "B9-PR-CMEB"), ("AV-A", "B4-cusum-50k")):
        d = (pv[ref] - pv[comp]).groupby(pv[by]).mean()
        cl.append(dict(cluster=by, reference=ref, comparator=comp, n_clusters=len(d), n_ref_better=int((d < 0).sum()), mean_diff=float(d.mean()),
                       p=float(wilcoxon(d, method="exact").pvalue) if (d != 0).sum() >= 2 else 1.0))
cl = pd.DataFrame(cl); md(cl, "table_rep_cluster"); out["cluster"] = cl.to_dict("records")
save_json(out, os.path.join(R, "replication_statistics.json"))
print(json.dumps({k: out[k] for k in ("n_units", "n_harmful", "n_benign", "C1_pass", "C2_pass", "C3_pass")}, indent=1))
