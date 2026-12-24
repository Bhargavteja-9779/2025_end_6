"""Exploratory D21: corrected ISO 12099-type routine check (B10-spend) versus AV-U-lab on the study-3 units."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
from avopv.evaluation.metrics import clopper_pearson
from avopv.utils import PATHS, save_json

R, T = PATHS["results"], PATHS["tables"]
if not os.path.exists(os.path.join(R, "iso_main_summary.csv")): sys.exit(0)
units = pd.read_csv(os.path.join(R, "rep3_units.csv")); harm = units.loc[units.harmful, "unit"].tolist(); ben = units.loc[~units.harmful, "unit"].tolist()
part = units.set_index("unit").part
m = pd.read_csv(os.path.join(R, "iso_main_summary.csv")); m["alarm_any"] = m.fa_pre + (1 - m.fa_pre) * m.power
l = pd.read_csv(os.path.join(R, "iso_long_summary.csv")); c = pd.read_csv(os.path.join(R, "iso_chrono_summary.csv"))
chk = json.load(open(os.path.join(R, "iso_check.json"))); sh = pd.read_csv(os.path.join(R, "iso_indomain_shift.csv"))
out = {"reproduction": {k: v for k, v in chk.items() if k != "ideal"}, "ideal": {}}
for meth, r in chk["ideal"].items():
    lo, hi = clopper_pearson(r["alarms"], r["n"]); out["ideal"][meth] = dict(fa=r["alarms"] / r["n"], lo=lo, hi=hi, n=r["n"])
rows = []
for meth in ("AV-U-lab", "B10-iso12099", "B10-iso-spend"):
    g = l[l.method == meth]; k = int(round((g.fa * g.n).sum())); n = int(g.n.sum()); lo, hi = clopper_pearson(k, n)
    mm = m[m.method == meth]
    rows.append(dict(method=meth, fa_long=k / n, fa_long_lo=lo, fa_long_hi=hi, fa_long_max_unit=float(g.fa.max()), n_long=n,
                     fa_ideal=out["ideal"].get(meth, {}).get("fa", np.nan),
                     rmd_harmful=float(mm[mm.scenario.isin(harm)].rmd.mean()), alarm_benign=float(mm[mm.scenario.isin(ben)].alarm_any.mean()),
                     fa_pre_max=float(mm.fa_pre.max()),
                     chrono=float(c[(c.method == meth) & (c.order == "chronological")].fa.iloc[0]), random=float(c[(c.method == meth) & (c.order == "random")].fa.iloc[0])))
tab = pd.DataFrame(rows); tab.to_csv(os.path.join(T, "table_iso_corrected.csv"), index=False)
open(os.path.join(T, "table_iso_corrected.md"), "w").write(tab.to_markdown(index=False, floatfmt=".3f")); out["table"] = tab.to_dict("records")
pv = m.pivot(index="scenario", columns="method", values="rmd")
for sub, us in (("all", harm), ("soil", [u for u in harm if part[u] == "soil"]), ("mango", [u for u in harm if part[u] == "mango"])):
    d = (pv.loc[us, "AV-U-lab"] - pv.loc[us, "B10-iso-spend"]).to_numpy()
    out[f"vs_spend_{sub}"] = dict(n=len(d), better=int((d < 0).sum()), ties=int((d == 0).sum()), worse=int((d > 0).sum()), median=float(np.median(d)),
                                   p=float(wilcoxon(d[d != 0]).pvalue))
pools = sh.round(9).drop_duplicates(["bias_z20", "sep_ratio", "exceed_in"])
fs = l[l.method == "B10-iso-spend"].set_index("scenario").fa; sh["fa_spend"] = sh.unit.map(fs)
out["pools"] = dict(n=int(len(pools)), exceed_min=float(pools.exceed_in.min()), exceed_max=float(pools.exceed_in.max()),
                    sep_min=float(pools.sep_ratio.min()), sep_max=float(pools.sep_ratio.max()), n_sep_gt_105=int((pools.sep_ratio > 1.05).sum()),
                    absbias_max=float(pools.bias_z20.abs().max()), kurt_min=float(pools["kurtosis"].min()), kurt_max=float(pools["kurtosis"].max()),
                    all_fit=bool((pools.exceed_in <= 0.10).all()))
out["spend_fa_long_units_gt_alpha"] = int((fs > 0.05).sum())
for meth in ("B10-iso-spend-bias", "B10-iso-spend-sep"):
    g = l[l.method == meth]; k = int(round((g.fa * g.n).sum())); n = int(g.n.sum()); lo, hi = clopper_pearson(k, n)
    out[meth] = dict(fa=k / n, lo=lo, hi=hi, n=n, max_unit=float(g.fa.max()))
# relation with the in-domain shift, at pool level (units sharing a calibration share a pool)
sh["fa_bias"] = sh.unit.map(l[l.method == "B10-iso-spend-bias"].set_index("scenario").fa); sh["fa_sep"] = sh.unit.map(l[l.method == "B10-iso-spend-sep"].set_index("scenario").fa)
pl = sh.groupby(["bias_z20", "sep_ratio", "exceed_in", "kurtosis"], as_index=False)[["fa_spend", "fa_bias", "fa_sep"]].mean()
pl.to_csv(os.path.join(T, "table_iso_pools.csv"), index=False); open(os.path.join(T, "table_iso_pools.md"), "w").write(pl.to_markdown(index=False, floatfmt=".3f"))
save_json(out, os.path.join(R, "iso_statistics.json")); print(json.dumps(out, indent=1, default=str)[:2500])
