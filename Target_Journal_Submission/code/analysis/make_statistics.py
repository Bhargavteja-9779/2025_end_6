"""Pre-registered statistical analysis (PREREGISTRATION.md section 9) and all derived metrics/tables.
Reads results/*.csv and results/raw/*.csv.gz; writes results/statistics.json, results/metrics.json,
results/raw_results.csv and tables/*.csv|md. Every number in the manuscript is taken from these outputs."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd
from avopv.statistics.tests import across_scenarios, within_scenario, valid_at_alpha
from avopv.evaluation.metrics import per_rep_change, clopper_pearson
from avopv.utils import PATHS, save_json

R, T = PATHS["results"], PATHS["tables"]; os.makedirs(T, exist_ok=True)
rd = lambda n: pd.read_csv(os.path.join(R, n))
raw = lambda n: pd.read_csv(os.path.join(R, "raw", f"{n}.csv.gz"))
ALPHA, P0 = 0.05, 0.10
scen = rd("scenarios.csv"); harmful = scen.loc[scen.rate_tgt > P0, "unit"].tolist(); benign = scen.loc[scen.rate_tgt <= P0, "unit"].tolist()
main = rd("exp_main_summary.csv"); S = {}; M = {}

def md(df, name, floatfmt=3):
    df.to_csv(os.path.join(T, f"{name}.csv"), index=False)
    with open(os.path.join(T, f"{name}.md"), "w") as f: f.write(df.round(floatfmt).to_markdown(index=False))

# ---- validity (H1) -------------------------------------------------------------------------------------------
v = rd("exp_validity_summary.csv")
vt = []
for (nl, m), g in v.groupby(["null", "method"]):
    ok = [valid_at_alpha(int(round(r.fa * r.n)), int(r.n), ALPHA, (r.fa_lo, r.fa_hi)) for r in g.itertuples()]
    vt.append(dict(null=nl, method=m, units=len(g), fa_mean=g.fa.mean(), fa_max=g.fa.max(), fa_hi_max=g.fa_hi.max(), units_valid=int(sum(ok))))
vt = pd.DataFrame(vt); md(vt, "table_validity"); M["validity"] = vt.to_dict("records")
pre = main.groupby("method").agg(fa_pre_max=("fa_pre", "max"), fa_pre_mean=("fa_pre", "mean")).reset_index(); M["prechange_fa"] = pre.to_dict("records")
h = rd("exp_long_horizon_summary.csv"); ht = h.pivot_table(index=["null", "method"], columns="horizon", values="fa", aggfunc=["mean", "max"]).round(3)
ht.columns = [f"{a}_{b}" for a, b in ht.columns]; ht = ht.reset_index()
hraw = raw("exp_long_horizon"); pooled = []
for (nl, m), g in hraw.groupby(["null", "method"]):
    for hz in (2000, 20000):
        k = int(((g.alarm >= 0) & (g.alarm < hz)).sum()); lo, hi = clopper_pearson(k, len(g))
        pooled.append(dict(null=nl, method=m, horizon=hz, n_streams=len(g), alarms=k, fa_pooled=k / len(g), ci_lo=lo, ci_hi=hi))
pooled = pd.DataFrame(pooled); md(pooled, "table_long_horizon_pooled"); M["long_horizon_pooled"] = pooled.to_dict("records")
vraw = raw("exp_validity"); vp = []
for (nl, m), g in vraw.groupby(["null", "method"]):
    k = int((g.alarm >= 0).sum()); lo, hi = clopper_pearson(k, len(g)); vp.append(dict(null=nl, method=m, n_streams=len(g), alarms=k, fa_pooled=k / len(g), ci_lo=lo, ci_hi=hi))
vp = pd.DataFrame(vp); md(vp, "table_validity_pooled"); M["validity_pooled"] = vp.to_dict("records"); md(ht, "table_long_horizon"); M["long_horizon"] = ht.to_dict("records")

# ---- main comparison (pre-registered): AV-A vs each baseline, RMD across harmful scenarios ----------------------
base = ["AV-U", "B1-binom", "B2-binom-bonf", "B3-pchart", "B4-cusum", "B4-cusum-50k", "B5-ewma", "B6-QT2-cusum", "B7-CTM"]
st = across_scenarios(main, "AV-A", base, "rmd", harmful)
VTYPE = {"AV-U": "anytime-valid", "B1-binom": "invalid (no multiplicity control)", "B2-binom-bonf": "valid only for the planned number of looks",
         "B3-pchart": "valid only for the planned horizon", "B4-cusum": "valid only at the known horizon (2,000; oracle)",
         "B4-cusum-50k": "valid up to 50,000 samples", "B5-ewma": "valid only at the known horizon (2,000; oracle)",
         "B6-QT2-cusum": "label-free (does not test H0)", "B7-CTM": "label-free (does not test H0)"}
st["comparator_error_control"] = st.comparator.map(VTYPE)
md(st, "table_main_tests"); S["main_AV-A_vs_baselines_rmd"] = st.to_dict("records")
# sensitivity (added in review round 7): exclude near-boundary units (p1 < 0.15), where every valid monitor saturates at 1,500
clear = scen.loc[scen.rate_tgt >= 0.15, "unit"].tolist()
sens = across_scenarios(main, "AV-A", base, "rmd", clear); sens["comparator_error_control"] = sens.comparator.map(VTYPE)
md(sens, "table_main_tests_sensitivity_p1ge015"); S["sensitivity_main_p1ge015"] = sens.to_dict("records")
# power (secondary metric) across harmful units
stp = across_scenarios(main.assign(miss=1 - main.power), "AV-A", ["AV-U", "B4-cusum", "B4-cusum-50k"], "miss", harmful); S["main_miss_rate_tests"] = stp.to_dict("records")
st2 = across_scenarios(main, "AV-U", ["B4-cusum", "B4-cusum-50k"], "rmd", harmful); S["main_AV-U_vs_cusum_rmd"] = st2.to_dict("records")
# within-scenario paired bootstrap for AV-A vs AV-U and AV-A vs B4-cusum-50k
pr = per_rep_change(raw("exp_main")); ws = []
for u in harmful:
    d = pr[pr.scenario == u]
    for o in ("AV-U", "B4-cusum-50k", "B4-cusum"):
        ws.append(dict(scenario=u, reference="AV-A", comparator=o, **within_scenario(d, "AV-A", o)))
ws = pd.DataFrame(ws); md(ws, "table_within_scenario"); S["within_scenario_paired_bootstrap"] = ws.to_dict("records")
ws_sum = ws.groupby("comparator").apply(lambda g: pd.Series(dict(units=len(g), sig_faster=int((g.ci_hi < 0).sum()), sig_slower=int((g.ci_lo > 0).sum())))).reset_index()
S["within_scenario_counts"] = ws_sum.to_dict("records")

# main table: rate, power, RMD for key methods
key = ["AV-A", "AV-U", "B1-binom", "B3-pchart", "B4-cusum", "B4-cusum-50k", "B5-ewma", "B6-QT2-cusum", "B7-CTM"]
mt = main[main.method.isin(key)].pivot(index="scenario", columns="method", values="rmd")[key].round(0)
mt = scen.set_index("unit")[["label", "rate_tgt"]].join(mt).reset_index().rename(columns={"index": "unit"}); md(mt, "table_main_rmd", 3)
pw = main[main.method.isin(key)].pivot(index="scenario", columns="method", values="power")[key]; md(pw.reset_index(), "table_main_power")
fa = main[main.method.isin(key)].pivot(index="scenario", columns="method", values="fa_pre")[key]; md(fa.reset_index(), "table_main_fapre")
rf = main[main.method.isin(key)].pivot(index="scenario", columns="method", values="refs_to_detect_median")[key]; md(rf.reset_index(), "table_main_refs")
M["main_mean_rmd_harmful"] = main[main.scenario.isin(harmful)].groupby("method").rmd.mean().to_dict()
M["main_median_refs_to_detect_harmful"] = main[main.scenario.isin(harmful)].groupby("method").refs_to_detect_median.median().to_dict()

# ---- specificity (H3): alarms on benign scenarios (target rate <= p0) and pre-change false alarms of label-free monitors
sp = main[main.scenario.isin(benign)][["scenario", "method", "fa_pre", "power", "power_lo", "power_hi"]]
sp = sp.assign(alarm_any=lambda d: d.fa_pre + (1 - d.fa_pre) * d.power); md(sp, "table_specificity"); M["specificity_benign"] = sp.to_dict("records")
M["labelfree_prechange_fa"] = main[main.method.isin(["B6-QT2-cusum", "B7-CTM"])][["scenario", "method", "fa_pre"]].to_dict("records")

# ---- budget, ablation, robustness --------------------------------------------------------------------------------
b = rd("exp_budget_summary.csv"); bt = b.groupby(["b", "method"]).agg(rmd_mean=("rmd", "mean"), power_mean=("power", "mean"), fa_pre_max=("fa_pre", "max"), refs_total=("refs_total_mean", "mean")).reset_index()
md(bt, "table_budget"); M["budget"] = bt.to_dict("records")
S["budget_AV-A_vs_AV-U"] = {str(bb): across_scenarios(b[b.b == bb], "AV-A", ["AV-U", "B4-cusum-50k", "B4-cusum"], "rmd").to_dict("records") for bb in sorted(b.b.unique())}
a = rd("exp_ablation_summary.csv")
at = a.groupby("method").agg(rmd_mean=("rmd", "mean"), power_mean=("power", "mean"), fa_pre_max=("fa_pre", "max")).reset_index().sort_values("rmd_mean"); md(at, "table_ablation")
S["ablation_AV-A_vs_variants"] = across_scenarios(a, "AV-A", [m for m in a.method.unique() if m != "AV-A"], "rmd").to_dict("records")
M["ablation"] = at.to_dict("records")
lim = rd("exp_robustness_limit.csv"); lt = []
for q, g in lim.groupby("lam_q"):
    gh = g[g.rate_tgt > g.p0]
    for o in ("AV-U", "B4-cusum", "B4-cusum-50k"):
        r = across_scenarios(gh, "AV-A", [o], "rmd").to_dict("records"); [x.update(lam_q=q, p0=float(g.p0.iloc[0])) for x in r]; lt += r
lt = pd.DataFrame(lt); md(lt, "table_limit_tests"); S["limit_quantile_AV-A_vs"] = lt.to_dict("records")
al = rd("exp_robustness_alpha.csv"); M["alpha"] = al.groupby(["alpha", "method"]).agg(rmd_mean=("rmd", "mean"), fa_pre_max=("fa_pre", "max")).reset_index().to_dict("records")
md(pd.DataFrame(M["alpha"]), "table_alpha")
mo = rd("exp_robustness_model.csv"); md(mo, "table_hgb"); M["hgb"] = mo.to_dict("records")
mu = rd("exp_robustness_multi.csv"); md(mu, "table_multiproperty"); M["multiproperty"] = mu.to_dict("records")
lp = rd("exp_robustness_longpre.csv"); M["longpre"] = lp.groupby("method").agg(rmd_mean=("rmd", "mean"), fa_pre_max=("fa_pre", "max")).reset_index().to_dict("records")
S["longpre_detector_vs_test"] = across_scenarios(lp, "AV-A-det", ["AV-A", "AV-U", "B4-cusum-50k"], "rmd").to_dict("records")
md(pd.DataFrame(M["longpre"]), "table_longpre")
e = rd("exp_error_analysis.csv"); md(e, "table_error_analysis"); M["error_analysis"] = e.to_dict("records")
# relation between offline adaptive variance ratio and observed AV-A/AV-U RMD ratio (b = 0.05 main, harmful, not saturated)
piv = main.pivot(index="scenario", columns="method", values="rmd"); rr = (piv["AV-A"] / piv["AV-U"]).rename("rmd_ratio_A_over_U")
ee = e.set_index("unit").join(rr); sel = ee[(ee.harmful) & (ee.var_ratio_adaptive.notna())]
from scipy.stats import spearmanr
S["varratio_vs_gain_spearman_b005"] = dict(zip(["rho", "p"], map(float, spearmanr(sel.var_ratio_adaptive, sel.rmd_ratio_A_over_U))), )
S["varratio_vs_gain_spearman_b005"]["n"] = int(len(sel))
pa = a.pivot(index="scenario", columns="method", values="rmd"); ra = (pa["AV-A"] / pa["AV-U"]).rename("r10")
M["gain_vs_diagnostics"] = ee[["rate_tgt", "proxy_auc", "var_ratio_adaptive", "bias_over_lambda", "rmd_ratio_A_over_U"]].join(ra).reset_index().to_dict("records")
md(pd.DataFrame(M["gain_vs_diagnostics"]), "table_gain_vs_diagnostics")
M["compute"] = rd("exp_compute.csv").to_dict("records")
M["scenarios"] = scen.to_dict("records"); M["leakage_audit"] = rd("leakage_audit.csv").to_dict("records")
M["synthetic_design"] = rd("design_study_synthetic_summary.csv").to_dict("records")
# raw results (main experiment, one row per method x replication x scenario)
raw("exp_main").to_csv(os.path.join(R, "raw_results.csv"), index=False)
print("main tests:\n", st.round(4).to_string()); print(ws_sum); print(S["varratio_vs_gain_spearman_b005"]); print(lt.round(3).to_string())


# ------------------------------------------------------------------------------------------------------------------
# Review-stage analyses (DEVIATIONS.md D10-D14); exploratory, separate Holm families
# ------------------------------------------------------------------------------------------------------------------
if os.path.exists(os.path.join(R, "exp_x_main_summary.csv")):
    xm = pd.concat([main, rd("exp_x_main_summary.csv")], ignore_index=True)
    VTYPE.update({"B8-bias-cusum": "tests mean bias, valid only at the known horizon (2,000)", "B9-PR-CMEB": "anytime-valid (CM-EB confidence sequence)",
                  "AV-U-lab": "anytime-valid", "AV-U-lab-g98": "anytime-valid", "AV-A-g98": "anytime-valid", "AV-U-g98": "anytime-valid", "AV-A": "anytime-valid"})
    # (a) pre-registered discount: same primary family re-run with AV-A-g98 as reference
    g98 = across_scenarios(xm, "AV-A-g98", ["AV-U-g98", "B1-binom", "B3-pchart", "B4-cusum", "B4-cusum-50k", "B5-ewma", "B6-QT2-cusum", "B7-CTM"], "rmd", harmful)
    g98["comparator_error_control"] = g98.comparator.map(VTYPE); md(g98, "table_x_prereg_gamma"); S["x_prereg_gamma"] = g98.to_dict("records")
    # (b) new baselines and the labelled-subsequence variant
    xb = across_scenarios(xm, "AV-A", ["B8-bias-cusum", "B9-PR-CMEB", "AV-U-lab"], "rmd", harmful)
    xb2 = across_scenarios(xm, "AV-U-lab", ["AV-U", "B9-PR-CMEB", "B8-bias-cusum", "B4-cusum", "B4-cusum-50k"], "rmd", harmful)
    xb3 = across_scenarios(xm, "AV-U-lab-g98", ["AV-U-g98", "B9-PR-CMEB", "B4-cusum", "B4-cusum-50k"], "rmd", harmful)
    xb2 = pd.concat([xb2, xb3], ignore_index=True)
    xb = pd.concat([xb, xb2], ignore_index=True); xb["comparator_error_control"] = xb.comparator.map(VTYPE)
    md(xb, "table_x_new_methods"); S["x_new_methods"] = xb.to_dict("records")
    # (c) small-pool sensitivity: units whose target pool is resampled with replacement excluded
    big = scen.loc[(scen.rate_tgt > P0) & (scen.n_tgt >= 1500), "unit"].tolist()
    sp_ = across_scenarios(main, "AV-A", base, "rmd", big); sp_["comparator_error_control"] = sp_.comparator.map(VTYPE)
    md(sp_, "table_main_tests_sensitivity_largepools"); S["sensitivity_largepools"] = sp_.to_dict("records")
    # (d) specificity / pre-change false alarms of the new methods
    xs = rd("exp_x_main_summary.csv"); xs = xs.assign(alarm_any=lambda d: d.fa_pre + (1 - d.fa_pre) * d.power)
    md(xs[xs.scenario.isin(benign)], "table_x_specificity"); M["x_specificity"] = xs[xs.scenario.isin(benign)].to_dict("records")
    M["x_fa_pre"] = xs.groupby("method").fa_pre.agg(["max", "mean"]).reset_index().to_dict("records")
    mt2 = xm[xm.scenario.isin(harmful)].pivot(index="scenario", columns="method", values="rmd"); M["x_rmd_mean"] = mt2.mean().to_dict()
if os.path.exists(os.path.join(R, "exp_x_validity_summary.csv")):
    xv = rd("exp_x_validity_summary.csv"); rows = []
    for (nl, m, h), g in xv.groupby(["null", "method", "horizon"]):
        k = int(round((g.fa * g.n).sum())); n = int(g.n.sum()); lo, hi = clopper_pearson(k, n)
        rows.append(dict(null=nl, method=m, horizon=h, fa=k / n, lo=lo, hi=hi, max_unit=float(g.fa.max()), n=n))
    xv = pd.DataFrame(rows); md(xv, "table_x_validity", 4); M["x_validity"] = xv.to_dict("records")
if os.path.exists(os.path.join(R, "exp_x_temporal_summary.csv")):
    xt = rd("exp_x_temporal_summary.csv"); rows = []
    for (o, m), g in xt.groupby(["order", "method"]):
        k = int(round((g.fa * g.n).sum())); n = int(g.n.sum()); lo, hi = clopper_pearson(k, n)
        rows.append(dict(order=o, method=m, fa=k / n, lo=lo, hi=hi, min_unit=float(g.fa.min()), max_unit=float(g.fa.max()), n=n))
    xt2 = pd.DataFrame(rows); md(xt2, "table_x_temporal_pooled", 3); M["x_temporal_pooled"] = xt2.to_dict("records")
    md(xt.pivot_table(index=["scenario", "order"], columns="method", values="fa").reset_index(), "table_x_temporal", 3)
    md(rd("exp_x_temporal_pools.csv"), "table_x_temporal_pools", 3)
if os.path.exists(os.path.join(R, "exp_x_planning.csv")):
    pl = rd("exp_x_planning.csv"); pl["eff_any"] = pl.bound_any_test / pl.refs_mean; md(pl, "table_x_planning", 3); M["x_planning"] = pl.to_dict("records")
save_json(S, os.path.join(R, "statistics.json")); save_json(M, os.path.join(R, "metrics.json"))
if os.path.exists(os.path.join(R, "exp_x_ablation_all_summary.csv")):
    xa = rd("exp_x_ablation_all_summary.csv"); hx = [u for u in harmful if u in set(xa.scenario)]
    at2 = xa[xa.scenario.isin(hx)].groupby("method").agg(rmd_mean=("rmd", "mean"), power_mean=("power", "mean"), fa_pre_max=("fa_pre", "max")).reset_index().sort_values("rmd_mean")
    md(at2, "table_x_ablation_all"); M["x_ablation_all"] = at2.to_dict("records"); M["x_ablation_all_n"] = len(hx)
    comps = ["AV-U", "AV-A-gRandom", "AV-A-DR", "AV-A-cum", "AV-A-mix", "AV-A-g98", "AV-A-hedge", "AV-A-gT2", "AV-A-gQ", "AV-A-gSpread", "AV-A-pimin8", "AV-A-pimin2", "AV-U-lab", "AV-A-lab"]
    xt = across_scenarios(xa, "AV-A", comps, "rmd", hx); md(xt, "table_x_ablation_all_tests"); S["x_ablation_all_tests"] = xt.to_dict("records")
    xt2 = across_scenarios(xm if "xm" in dir() else xa, "AV-A-lab", ["AV-U-lab", "AV-A"], "rmd", harmful); md(xt2, "table_x_avalab_main"); S["x_avalab_main"] = xt2.to_dict("records")
save_json(S, os.path.join(R, "statistics.json")); save_json(M, os.path.join(R, "metrics.json"))
if os.path.exists(os.path.join(R, "exp_x_delay.csv")):
    dl = rd("exp_x_delay.csv"); rows = []
    for lag, g in dl.groupby("lag", sort=False):
        k = int(round((g.fa_boundary * g.n_boundary).sum())); n = int(g.n_boundary.sum()); lo, hi = clopper_pearson(k, n)
        rows.append(dict(lag=lag, rmd_harmful=float(g[g.harmful].rmd.mean()), fa_pre_max=float(g.fa_pre.max()), fa_boundary=k / n, lo=lo, hi=hi,
                         max_unit=float(g.fa_boundary.max()), n=n))
    dt = pd.DataFrame(rows); md(dt, "table_x_delay", 4); M["x_delay"] = dt.to_dict("records")
if os.path.exists(os.path.join(R, "exp_x_refnoise.csv")):
    rn = rd("exp_x_refnoise.csv")
    rt = rn.groupby("k").agg(exceed_mean=("exceed_rate", "mean"), exceed_max=("exceed_rate", "max"), alarm_mean=("alarm_avulab", "mean"),
                             alarm_max=("alarm_avulab", "max"), n_over_p0=("exceed_rate", lambda s: int((s > 0.10).sum()))).reset_index()
    md(rt, "table_x_refnoise", 3); M["x_refnoise"] = rt.to_dict("records")
    M["x_refnoise_alarm_max_inctrl"] = float(rn[rn.exceed_rate <= 0.10].alarm_avulab.max()); M["x_refnoise_n_inctrl"] = int((rn.exceed_rate <= 0.10).sum())
    M["x_refnoise_n"] = int(len(rn))
save_json(S, os.path.join(R, "statistics.json")); save_json(M, os.path.join(R, "metrics.json"))
