"""Extract every number quoted in the manuscript from the machine-generated result files into
results/manuscript_numbers.json (formatted strings). The manuscript template refers to these keys only."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd
from avopv.utils import PATHS, save_json

R, T = PATHS["results"], PATHS["tables"]
S = json.load(open(os.path.join(R, "statistics.json"))); M = json.load(open(os.path.join(R, "metrics.json")))
rd = lambda n: pd.read_csv(os.path.join(R, n)); tb = lambda n: pd.read_csv(os.path.join(T, n))
N = {}
f0 = lambda x: f"{x:,.0f}"; f1 = lambda x: f"{x:.1f}"; f2 = lambda x: f"{x:.2f}"; f3 = lambda x: f"{x:.3f}"
pct = lambda x, d=1: f"{100 * x:.{d}f}"
pv = lambda p: "< 0.001" if p < 0.001 else f"{p:.3f}"

import yaml
with open(os.path.join(os.path.dirname(__file__), "..", "config", "default.yaml")) as fh: CFG = yaml.safe_load(fh)
N.update(budget_pct=f"{100 * CFG['budget']:.0f}", alpha_pct=f"{100 * CFG['alpha']:.0f}", p0=f"{CFG['p0']:.2f}", gamma=f"{CFG['monitor']['discount']:.2f}",
         R_main=f0(CFG["replications"]["main"]), R_val=f0(CFG["replications"]["validity"]), seed=str(CFG["seed"]))
sc = rd("scenarios.csv"); harm = sc[sc.rate_tgt > 0.10]; ben = sc[sc.rate_tgt <= 0.10]
N.update(n_units=str(len(sc)), n_harm=str(len(harm)), n_benign=str(len(ben)), benign_units=", ".join(ben.unit),
         n_ossl=str(sc.kind.isin(["visnir", "mir"]).sum()), rate_min=f3(harm.rate_tgt.min()), rate_max=f3(harm.rate_tgt.max()),
         nlv_min=str(sc.n_lv.min()), nlv_max=str(sc.n_lv.max()), ncal_ossl_min=f0(sc[sc.kind.isin(["visnir", "mir"])].n_cal.min()),
         ncal_ossl_max=f0(sc[sc.kind.isin(["visnir", "mir"])].n_cal.max()), ntgt_min=f0(sc.n_tgt.min()), ntgt_max=f0(sc.n_tgt.max()),
         rate_in_min=f3(sc[sc.kind.isin(["visnir", "mir", "tablets"])].rate_in.min()), rate_in_max=f3(sc[sc.kind.isin(["visnir", "mir", "tablets"])].rate_in.max()))
for u in ("S08", "S13", "S14-oil"): N[f"ntgt_{u.replace('-', '_')}"] = f0(sc.set_index("unit").loc[u, "n_tgt"])
for u in ("S01", "S11", "S02", "S03", "S08", "S13", "S04"):
    N[f"rate_{u}"] = f3(sc.set_index("unit").loc[u, "rate_tgt"])
# validity
vp = tb("table_validity_pooled.csv").set_index(["null", "method"])
for m in ("AV-A", "AV-U", "AV-A-hedge", "AV-A-mix", "AV-A-DR", "B1-binom", "B2-binom-bonf", "B3-pchart", "B4-cusum", "B4-cusum-50k", "B5-ewma"):
    k = m.replace("-", "_")
    r = vp.loc[("iid_boundary", m)]; N[f"v_{k}"] = pct(r.fa_pooled, 2); N[f"v_{k}_ci"] = f"{pct(r.ci_lo, 2)}–{pct(r.ci_hi, 2)}"
    r = vp.loc[("nonstationary_boundary", m)]; N[f"vns_{k}"] = pct(r.fa_pooled, 2)
vt = tb("table_validity.csv").set_index(["null", "method"])
for m in ("AV-A", "AV-U", "B4-cusum", "B5-ewma", "B1-binom"):
    N[f"vmax_{m.replace('-', '_')}"] = pct(vt.loc[("iid_boundary", m)].fa_max, 1)
N["v_streams"] = f0(vp.loc[("iid_boundary", "AV-A")].n_streams)
lh = tb("table_long_horizon_pooled.csv").set_index(["method", "horizon"])
for m in ("AV-A", "AV-U", "B1-binom", "B3-pchart", "B4-cusum", "B4-cusum-2k", "B4-cusum-50k", "B5-ewma", "B5-ewma-2k", "B6-QT2-cusum", "B7-CTM"):
    for hz in (2000, 20000):
        r = lh.loc[(m, hz)]; k = m.replace("-", "_"); N[f"lh_{k}_{hz}"] = pct(r.fa_pooled, 1); N[f"lh_{k}_{hz}_ci"] = f"{pct(r.ci_lo, 1)}–{pct(r.ci_hi, 1)}"
N["lh_streams"] = f0(lh.loc[("AV-A", 20000)].n_streams); N["lh_units"] = str(int(lh.loc[("AV-A", 20000)].n_streams / 200))
lhu = rd("exp_long_horizon_summary.csv"); g = lhu[(lhu.method == "AV-A") & (lhu.horizon == 20000)]
N["lh_AV_A_unitmax"] = pct(g.fa.max(), 1); N["lh_AV_A_units_above"] = str(int((g.fa > 0.05).sum()))
# main
main = rd("exp_main_summary.csv")
N["fa_pre_AV_max"] = f3(main[main.method.isin(["AV-A", "AV-U"])].fa_pre.max())
lf = main[main.method.isin(["B6-QT2-cusum", "B7-CTM"])]
N["fa_pre_B6_S13"] = f2(main[(main.method == "B6-QT2-cusum") & (main.scenario == "S13")].fa_pre.iloc[0])
N["fa_pre_B6_S01"] = f2(main[(main.method == "B6-QT2-cusum") & (main.scenario == "S01")].fa_pre.iloc[0])
N["fa_pre_B7_S01"] = f2(main[(main.method == "B7-CTM") & (main.scenario == "S01")].fa_pre.iloc[0])
N["fa_pre_B7_S06"] = f2(main[(main.method == "B7-CTM") & (main.scenario == "S06")].fa_pre.iloc[0])
N["fa_pre_B6_S06"] = f2(main[(main.method == "B6-QT2-cusum") & (main.scenario == "S06")].fa_pre.iloc[0])
mm = M["main_mean_rmd_harmful"]; mr = M["main_median_refs_to_detect_harmful"]
for m in ("AV-A", "AV-U", "B1-binom", "B3-pchart", "B4-cusum", "B4-cusum-50k", "B5-ewma", "B6-QT2-cusum", "B7-CTM"):
    N[f"rmd_{m.replace('-', '_')}"] = f0(mm[m]); N[f"refs_{m.replace('-', '_')}"] = f0(mr[m])
for r in S["main_AV-A_vs_baselines_rmd"]:
    k = r["comparator"].replace("-", "_")
    N[f"t_{k}_better"] = str(r["n_ref_better"]); N[f"t_{k}_worse"] = str(r["n_ref_worse"]); N[f"t_{k}_ties"] = str(r["n_ties"])
    N[f"t_{k}_hl"] = f0(r["hl_diff"]); N[f"t_{k}_ci"] = f"{round(r['hl_ci_lo'])} to {round(r['hl_ci_hi'])}"; N[f"t_{k}_p"] = pv(r["holm_p"]); N[f"t_{k}_rb"] = f2(r["rank_biserial"])
for r in S["sensitivity_main_p1ge015"]:
    k = f"sens_{r['comparator'].replace('-', '_')}"; N[k + "_better"] = str(r["n_ref_better"]); N[k + "_worse"] = str(r["n_ref_worse"]); N[k + "_n"] = str(r["n_scenarios"])
    N[k + "_hl"] = f0(r["hl_diff"]); N[k + "_ci"] = f"{round(r['hl_ci_lo'])} to {round(r['hl_ci_hi'])}"; N[k + "_p"] = pv(r["holm_p"])
ws = {r["comparator"]: r for r in S["within_scenario_counts"]}
for c in ("AV-U", "B4-cusum-50k", "B4-cusum"):
    N[f"ws_{c.replace('-', '_')}_faster"] = str(ws[c]["sig_faster"]); N[f"ws_{c.replace('-', '_')}_slower"] = str(ws[c]["sig_slower"])
pw = main.set_index(["scenario", "method"]).power
for u in ("S04", "S05", "S06", "S08", "S09", "S13"):
    for m in ("AV-A", "AV-U", "B4-cusum", "B4-cusum-50k"): N[f"pw_{u}_{m.replace('-', '_')}"] = f2(pw.loc[(u, m)])
av = main[(main.method == "AV-A")].merge(sc[["unit", "rate_tgt"]], left_on="scenario", right_on="unit")
lg = av[av.rate_tgt >= 0.5]; N["large_rmd_min"] = f0(lg.rmd.min()); N["large_rmd_max"] = f0(lg.rmd.max())
N["large_refs_min"] = f0(lg.refs_to_detect_median.min()); N["large_refs_max"] = f0(lg.refs_to_detect_median.max())
md_ = av[(av.rate_tgt >= 0.2) & (av.rate_tgt < 0.5)]; N["mod_rate_min"] = f2(md_.rate_tgt.min()); N["mod_rate_max"] = f2(md_.rate_tgt.max())
N["mod_pw_min"] = f2(md_.power.min()); N["mod_pw_max"] = f2(md_.power.max())
nb = av[(av.rate_tgt > 0.10) & (av.rate_tgt < 0.13)]; N["nb_units"] = ", ".join(nb.scenario); N["nb_pw_max"] = f2(nb.power.max())
# fixed-sample size to distinguish p1 = 0.12 from p0 = 0.10 (one-sided alpha 0.05, power 0.8)
from scipy.stats import norm
p0_, p1_ = 0.10, 0.12; za, zb = norm.ppf(0.95), norm.ppf(0.8)
N["n_fixed_012"] = f"{(za * np.sqrt(p0_ * (1 - p0_)) + zb * np.sqrt(p1_ * (1 - p1_))) ** 2 / (p1_ - p0_) ** 2:,.0f}"
N["lh_AV_A_unitmax_k"] = str(int(round(g.fa.max() * 200)))
# specificity
sp = tb("table_specificity.csv").set_index(["scenario", "method"])
for u in ("S01", "S11"):
    for m in ("AV-A", "AV-U", "B4-cusum", "B6-QT2-cusum", "B7-CTM"): N[f"sp_{u}_{m.replace('-', '_')}"] = f2(sp.loc[(u, m)].alarm_any)
for u in ("S02", "S03"):
    for m in ("B6-QT2-cusum", "B7-CTM", "AV-A", "B4-cusum"): N[f"pw_{u}_{m.replace('-', '_')}"] = f2(pw.loc[(u, m)])
N["rmd_B6_harm_median"] = f0(main[(main.method == "B6-QT2-cusum") & main.scenario.isin(harm.unit)].rmd.median())
N["rmd_B7_harm_median"] = f0(main[(main.method == "B7-CTM") & main.scenario.isin(harm.unit)].rmd.median())
# budget
bt = tb("table_budget.csv").set_index(["b", "method"])
for bb in (0.02, 0.05, 0.1, 0.2):
    for m in ("AV-A", "AV-U", "B4-cusum", "B4-cusum-50k"): N[f"b{int(bb*100)}_{m.replace('-', '_')}"] = f0(bt.loc[(bb, m)].rmd_mean)
for bb, v in S["budget_AV-A_vs_AV-U"].items():
    for r in v:
        k = f"bt{int(float(bb)*100)}_{r['comparator'].replace('-', '_')}"
        N[k + "_better"] = str(r["n_ref_better"]); N[k + "_worse"] = str(r["n_ref_worse"]); N[k + "_n"] = str(r["n_scenarios"]); N[k + "_p"] = pv(r["holm_p"]); N[k + "_hl"] = f0(r["hl_diff"])
# ablation
ab = {r["method"]: r for r in M["ablation"]}
for m in ab: N[f"ab_{m.replace('-', '_')}"] = f0(ab[m]["rmd_mean"])
N["ab_n_units"] = str(len(rd("exp_ablation_summary.csv").scenario.unique()))
for r in S["ablation_AV-A_vs_variants"]:
    k = f"abt_{r['comparator'].replace('-', '_')}"; N[k + "_better"] = str(r["n_ref_better"]); N[k + "_worse"] = str(r["n_ref_worse"]); N[k + "_hl"] = f0(r["hl_diff"]); N[k + "_p"] = pv(r["holm_p"]); N[k + "_praw"] = pv(r["wilcoxon_p"])
N["ab_mix_fa_max"] = f3(ab["AV-A-mix"]["fa_pre_max"])
# limit quantile
for r in S["limit_quantile_AV-A_vs"]:
    k = f"lq{int(round(r['lam_q']*100))}_{r['comparator'].replace('-', '_')}"
    N[k + "_better"] = str(r["n_ref_better"]); N[k + "_worse"] = str(r["n_ref_worse"]); N[k + "_n"] = str(r["n_scenarios"]); N[k + "_hl"] = f0(r["hl_diff"]); N[k + "_ci"] = f"{round(r['hl_ci_lo'])} to {round(r['hl_ci_hi'])}"; N[k + "_p"] = pv(r["holm_p"])
lim = rd("exp_robustness_limit.csv"); pv_ = lim[lim.rate_tgt > lim.p0].pivot_table(index=["scenario", "lam_q"], columns="method", values="rmd").reset_index()
med = (pv_["AV-A"] / pv_["AV-U"]).groupby(pv_.lam_q).median()
for q, v in med.items(): N[f"lq{int(round(q*100))}_ratio_med"] = f2(v)
N["lim_fa_max"] = f3(lim[lim.method.isin(["AV-A", "AV-U"])].fa_pre.max())
# alpha
al = pd.DataFrame(M["alpha"]).set_index(["alpha", "method"])
for a in (0.01, 0.05, 0.1):
    for m in ("AV-A", "B4-cusum", "B4-cusum-50k"): N[f"al{int(a*100)}_{m.replace('-', '_')}"] = f0(al.loc[(a, m)].rmd_mean)
# HGB
hg = tb("table_hgb.csv").set_index(["scenario", "method"])
for u in ("S04", "S08", "S09", "S13"):
    N[f"hgb_rate_{u}"] = f3(hg.loc[(u, "AV-A")].rate_tgt)
    for m in ("AV-A", "AV-U", "B4-cusum", "B4-cusum-50k"): N[f"hgb_{u}_{m.replace('-', '_')}"] = f0(hg.loc[(u, m)].rmd)
N["hgb_fa_max"] = f3(hg.fa_pre.max())
# multi-property
mu = tb("table_multiproperty.csv")
for sid in ("S14", "S15"):
    g = mu[mu.scenario == sid]
    N[f"mp_{sid}_fwer"] = pct(g[(g.stream == "boundary_null") & g.setting.str.startswith("Bonf")].fwer.iloc[0], 1)
    N[f"mp_{sid}_unc"] = pct(g[(g.stream == "boundary_null") & g.setting.str.startswith("per")].fwer.iloc[0], 1)
    N[f"mp_{sid}_delay"] = f0(g[g.stream == "change"].delay_median.iloc[0]); N[f"mp_{sid}_power"] = f2(g[g.stream == "change"].power.iloc[0])
# long pre / detector
lp = {r["method"]: r for r in M["longpre"]}
for m in lp: N[f"lp_{m.replace('-', '_')}"] = f0(lp[m]["rmd_mean"])
for r in S["longpre_detector_vs_test"]:
    k = f"lpt_{r['comparator'].replace('-', '_')}"; N[k + "_better"] = str(r["n_ref_better"]); N[k + "_n"] = str(r["n_scenarios"]); N[k + "_hl"] = f0(r["hl_diff"]); N[k + "_p"] = pv(r["holm_p"])
# compute
cp = rd("exp_compute.csv").set_index("method").microseconds_per_sample
N["state_AVA"] = str(rd("exp_compute.csv").set_index("method").state_floats["AV-A (test)"]); N["us_AVA"] = f0(cp["AV-A (test)"]); N["us_hedge"] = f0(cp["AV-A-hedge"]); N["us_cusum"] = f1(cp["B4 Bernoulli CUSUM"]); N["us_pls"] = f0(cp.iloc[-1])
# error analysis
e = rd("exp_error_analysis.csv").set_index("unit")
for u in ("S04", "S05", "S10", "S08", "S01", "S02", "S03", "S09", "S12", "S06", "S13"):
    N[f"auc_{u}"] = f2(e.loc[u, "proxy_auc"]); N[f"vr_{u}"] = f2(e.loc[u, "var_ratio_adaptive"]); N[f"bias_{u}"] = f2(e.loc[u, "bias_over_lambda"])
    N[f"biasshare_{u}"] = pct(1 - e.loc[u, "rate_after_bias_removal"] / e.loc[u, "rate_tgt"], 0)
    N[f"pdu_{u}"] = f0(e.loc[u, "pred_delay_uniform"]) if np.isfinite(e.loc[u, "pred_delay_uniform"]) else "∞"
    N[f"pda_{u}"] = f0(e.loc[u, "pred_delay_adaptive"]) if np.isfinite(e.loc[u, "pred_delay_adaptive"]) else "∞"
cl = e.loc[["S04", "S05", "S09", "S10", "S12"]]; N["auc_clay_min"] = f2(cl.proxy_auc.min()); N["auc_clay_max"] = f2(cl.proxy_auc.max())
so = e.loc[["S01", "S02", "S03", "S08"]]; N["auc_soc_min"] = f2(so.proxy_auc.min()); N["auc_soc_max"] = f2(so.proxy_auc.max())
gu = lhu[(lhu.method == "AV-U") & (lhu.horizon == 20000)]; N["lh_AV_U_unitmax"] = pct(gu.fa.max(), 1); N["lh_AV_U_units_above"] = str(int((gu.fa > 0.05).sum()))
eh = e[e.harmful & e.proxy_auc.notna() & (e.rate_tgt < 0.95)]
N["auc_min"] = f2(eh.proxy_auc.min()); N["auc_max"] = f2(eh.proxy_auc.max()); N["vr_min"] = f2(eh.var_ratio_adaptive.min()); N["vr_max"] = f2(eh.var_ratio_adaptive.max())
N["vro_min"] = f2(eh.var_ratio_oracle.min()); N["vro_max"] = f2(eh.var_ratio_oracle.max())
sp_ = S["varratio_vs_gain_spearman_b005"]; N["rho_vr"] = f2(sp_["rho"]); N["rho_vr_p"] = pv(sp_["p"]); N["rho_vr_n"] = str(sp_["n"])
N["n_bias_dominated"] = str(int(((eh.rate_after_bias_removal / eh.rate_tgt) < 0.75).sum())); N["n_eh"] = str(len(eh))
# synthetic design / horizon
ds = rd("design_study_synthetic_summary.csv")
for r in ds.itertuples():
    N[f"ds_{r.mode}_{r.bet}{'' if pd.isna(r.gamma) else '_' + str(r.gamma)}"] = f0(r.rmd)
N["ds_null_fa_max"] = f3(ds.max_null_fa.max())
hs = rd("horizon_synthetic.csv")
fa = hs[(hs.part == "false_alarm") & (hs.q_in == 0.10)].set_index(["method", "horizon"]).value
for (m, h), v in fa.items(): N[f"hs_{m}_{h}"] = pct(v, 1)
dl = hs[hs.part == "delay"].set_index(["method", "p1"]).value
for (m, p), v in dl.items(): N[f"hsd_{m}_{p}"] = f0(v)
key = lambda m: m.replace("(", "").replace(")", "").replace("=", "").replace(",", "").replace(" ", "_").replace("-", "_")
for k in [k for k in N if k.startswith(("hs_", "hsd_"))]: N[key(k)] = N.pop(k)
# leakage
la = rd("leakage_audit.csv"); N["leak_overlap_total"] = str(int(la[[c for c in la.columns if c.startswith("overlap")]].fillna(0).values.sum())); N["leak_neardup_total"] = str(int(la.n_target_near_dup_same_y.sum()))

# ---- review-stage analyses (D10-D14) ----
K = lambda m: m.replace("-", "_")
def tests(prefix, recs, ref=None):
    for r in recs:
        if ref and r["reference"] != ref: continue
        k = f"{prefix}_{K(r['comparator'])}"
        N[k + "_better"] = str(r["n_ref_better"]); N[k + "_worse"] = str(r["n_ref_worse"]); N[k + "_ties"] = str(r["n_ties"]); N[k + "_n"] = str(r["n_scenarios"])
        N[k + "_hl"] = f0(r["hl_diff"]); N[k + "_ci"] = f"{round(r['hl_ci_lo'])} to {round(r['hl_ci_hi'])}"; N[k + "_p"] = pv(r["holm_p"])
if "x_prereg_gamma" in S:
    tests("g98", S["x_prereg_gamma"])
    for ref, pre in (("AV-A", "xa"), ("AV-U-lab", "xl"), ("AV-U-lab-g98", "xlg")): tests(pre, S["x_new_methods"], ref)
    tests("big", S["sensitivity_largepools"])
    N["big_n"] = str(S["sensitivity_largepools"][0]["n_scenarios"])
    for m, v in M["x_rmd_mean"].items(): N[f"xrmd_{K(m)}"] = f0(v)
    for r in M["x_specificity"]: N[f"xsp_{r['scenario']}_{K(r['method'])}"] = f2(r["alarm_any"])
    for r in M["x_fa_pre"]: N[f"xfapre_{K(r['method'])}_max"] = f3(r["max"])
    for r in M["x_validity"]:
        k = f"xv_{r['null']}_{K(r['method'])}_{int(r['horizon'])}"; N[k] = pct(r["fa"], 2); N[k + "_hi"] = pct(r["hi"], 2); N[k + "_max"] = pct(r["max_unit"], 1)
    for r in M["x_temporal_pooled"]:
        k = f"xt_{r['order']}_{K(r['method'])}"; N[k] = pct(r["fa"], 1); N[k + "_max"] = pct(r["max_unit"], 1); N[k + "_min"] = pct(r["min_unit"], 1); N[k + "_n"] = f0(r["n"])
    tp = rd("exp_x_temporal_pools.csv"); ind = tp[~tp.scenario.str.endswith("target")]
    N.update(xt_units=str(len(ind)), xt_roll_min=pct(ind.max_rolling200_rate.min(), 0), xt_roll_max=pct(ind.max_rolling200_rate.max(), 0),
             xt_rate_min=pct(ind.rate.min(), 1), xt_rate_max=pct(ind.rate.max(), 1), xt_tgt_roll=pct(tp[tp.scenario.str.endswith("target")].max_rolling200_rate.iloc[0], 0),
             xt_first=ind["first"].min(), xt_last=ind["last"].max(), xt_ndays_min=str(ind.n_days.min()), xt_ndays_max=str(ind.n_days.max()))
    pl = pd.DataFrame(M["x_planning"])
    for _, r in pl.iterrows():
        k = f"pl_{int(round(r.b * 100))}_{int(round(r.p1 * 100))}_{K(r.method)}"; N[k] = f0(r.refs_mean)
    for p1 in (0.15, 0.2, 0.3, 0.5, 0.8):
        r = pl[pl.p1 == p1].iloc[0]; N[f"plb_any_{int(round(p1 * 100))}"] = f0(r.bound_any_test); N[f"plb_ipw_{int(round(p1 * 100))}"] = f0(r.bound_ipw)
    q = pl[(pl.p1 >= 0.2)]
    for m in ("AV-U", "AV-U-lab", "B9-PR-CMEB"):
        e = q[q.method == m].eff_any; N[f"pleff_{K(m)}_min"] = f2(e.min()); N[f"pleff_{K(m)}_max"] = f2(e.max())
        N[f"plinv_{K(m)}_min"] = f1(1 / e.max()); N[f"plinv_{K(m)}_max"] = f1(1 / e.min())
if "x_ablation_all_tests" in S:
    tests("xab", S["x_ablation_all_tests"]); N["xab_n"] = str(M["x_ablation_all_n"])
    for r in M["x_ablation_all"]: N[f"xab_rmd_{K(r['method'])}"] = f0(r["rmd_mean"])
    tests("avl", S["x_avalab_main"])
if "x_delay" in M:
    for r in M["x_delay"]:
        k = "dl_" + K(r["lag"]); N[k + "_rmd"] = f0(r["rmd_harmful"]); N[k + "_fa"] = pct(r["fa_boundary"], 2); N[k + "_max"] = pct(r["max_unit"], 1)
        N[k + "_n"] = f0(r["n"]); N[k + "_fapre"] = pct(r["fa_pre_max"], 1)
    N["dl_fa_max_all"] = pct(max(r["max_unit"] for r in M["x_delay"]), 1)
if "x_refnoise" in M:
    for r in M["x_refnoise"]:
        k = "rn_" + str(int(round(r["k"] * 100))); N[k + "_exc"] = pct(r["exceed_mean"], 1); N[k + "_exc_max"] = pct(r["exceed_max"], 1)
        N[k + "_alarm"] = pct(r["alarm_mean"], 1); N[k + "_alarm_max"] = pct(r["alarm_max"], 1); N[k + "_nover"] = str(r["n_over_p0"])
    N["rn_alarm_max_inctrl"] = pct(M["x_refnoise_alarm_max_inctrl"], 1); N["rn_n_inctrl"] = str(M["x_refnoise_n_inctrl"]); N["rn_n"] = str(M["x_refnoise_n"])
if os.path.exists(os.path.join(R, "iso_statistics.json")):
    I = json.load(open(os.path.join(R, "iso_statistics.json"))); tb = {r["method"]: r for r in I["table"]}
    N.update(iso_ideal_unc=pct(I["ideal"]["B10-iso12099"]["fa"], 1), iso_ideal_spend=pct(I["ideal"]["B10-iso-spend"]["fa"], 1),
             iso_ideal_spend_hi=pct(I["ideal"]["B10-iso-spend"]["hi"], 1), iso_ideal_n=f0(I["ideal"]["B10-iso-spend"]["n"]),
             iso_long_spend=pct(tb["B10-iso-spend"]["fa_long"], 1), iso_long_spend_lo=pct(tb["B10-iso-spend"]["fa_long_lo"], 1),
             iso_long_spend_hi=pct(tb["B10-iso-spend"]["fa_long_hi"], 1), iso_rmd_spend=f0(tb["B10-iso-spend"]["rmd_harmful"]),
             iso_benign_spend=f2(tb["B10-iso-spend"]["alarm_benign"]), iso_chrono_spend=pct(tb["B10-iso-spend"]["chrono"], 1),
             iso_random_spend=pct(tb["B10-iso-spend"]["random"], 1), iso_bias=pct(I["B10-iso-spend-bias"]["fa"], 1), iso_sep=pct(I["B10-iso-spend-sep"]["fa"], 1),
             iso_vs_better=str(I["vs_spend_all"]["better"]), iso_vs_worse=str(I["vs_spend_all"]["worse"]), iso_vs_n=str(I["vs_spend_all"]["n"]),
             iso_vs_med=f0(I["vs_spend_all"]["median"]), iso_vs_mango_worse=str(I["vs_spend_mango"]["worse"]), iso_vs_mango_n=str(I["vs_spend_mango"]["n"]),
             iso_pools=str(I["pools"]["n"]), iso_exc_min=pct(I["pools"]["exceed_min"], 1), iso_exc_max=pct(I["pools"]["exceed_max"], 1),
             iso_kurt_max=f0(I["pools"]["kurt_max"]), iso_units_gt_alpha=str(I["spend_fa_long_units_gt_alpha"]))
if os.path.exists(os.path.join(R, "fig8_example.json")):
    for k, v in json.load(open(os.path.join(R, "fig8_example.json"))).items(): N[f"ex_{k}"] = f1(v) if isinstance(v, float) else str(v)
    N["ex_alarm_lab_after"] = str(int(N["ex_alarm_lab"]) - 500); N["ex_alarm_ava_after"] = str(int(N["ex_alarm_ava"]) - 500)
if os.path.exists(os.path.join(R, "replication_statistics.json")):
    Q = json.load(open(os.path.join(R, "replication_statistics.json"))); ru = rd("rep_units.csv")
    N.update(rep_n=str(Q["n_units"]), rep_harm=str(Q["n_harmful"]), rep_ben=str(Q["n_benign"]), rep_props=str(ru.prop.nunique()), rep_libs=str(ru.target.nunique()),
             rep_rate_min=f3(ru.rate_tgt.min()), rep_rate_max=f3(ru.rate_tgt.max()))
    for r in Q["C1"]:
        k = f"rep_v_{K(r['method'])}"; N[k] = pct(r["fa"], 2); N[k + "_hi"] = pct(r["hi"], 2); N[k + "_max"] = pct(r["max_unit"], 1); N[k + "_n"] = f0(r["n"])
    N["rep_C1"] = "met" if Q["C1_pass"] else "not met"
    for key in ("primary", "secondary"):
        for r in Q.get(key, []):
            k = f"rep_{K(r['reference'])}__{K(r['comparator'])}"
            N[k + "_better"] = str(r["n_ref_better"]); N[k + "_worse"] = str(r["n_ref_worse"]); N[k + "_ties"] = str(r["n_ties"]); N[k + "_n"] = str(r["n_scenarios"])
            N[k + "_hl"] = f0(r["hl_diff"]); N[k + "_ci"] = f"{round(r['hl_ci_lo'])} to {round(r['hl_ci_hi'])}"; N[k + "_p"] = pv(r["holm_p"]); N[k + "_rb"] = f2(r["rank_biserial"])
    N["rep_C2"] = {True: "confirmed", False: "not confirmed", None: "not tested"}[Q["C2_pass"]]; N["rep_C3"] = {True: "confirmed", False: "not confirmed", None: "not tested"}[Q["C3_pass"]]
    for m, v in Q["mean_rmd_harmful"].items(): N[f"rep_rmd_{K(m)}"] = f0(v)
    for m, v in Q["S4_mean_alarm_benign"].items(): N[f"rep_spec_{K(m)}"] = f2(v)
    for m, v in Q["fa_pre_max"].items(): N[f"rep_fapre_{K(m)}"] = f3(v)
    for r in Q.get("cluster", []):
        k = f"repcl_{r['cluster']}_{K(r['reference'])}__{K(r['comparator'])}"; N[k + "_n"] = str(r["n_clusters"]); N[k + "_better"] = str(r["n_ref_better"])
        N[k + "_p"] = pv(r["p"]); N[k + "_d"] = f0(r["mean_diff"])
    N["rep_ncal"] = str(ru.assign(c=ru.kind + ru.prop).c.nunique()); N["rep_harm_lt20"] = str(int(((ru.rate_tgt < 0.2) & ru.harmful).sum()))
if os.path.exists(os.path.join(R, "replication3_statistics.json")):
    Q = json.load(open(os.path.join(R, "replication3_statistics.json"))); ru = rd("rep3_units.csv")
    for k in ("n_units", "n_harmful", "n_benign", "n_harm_soil", "n_harm_mango", "n_soil", "n_mango"): N[f"r3_{k}"] = str(Q[k])
    soil = ru[ru.part == "soil"]; mg = ru[ru.part == "mango"]
    N.update(r3_ncal_soil=str(soil.assign(c=soil.source + soil.prop).c.nunique()), r3_libs=str(soil.target.nunique()), r3_minst=str(mg.instrument.nunique()),
             r3_mseasons=str(mg.season.nunique()), r3_mango_lam=f2(mg.lam.iloc[0]), r3_mango_rate_in=f3(mg.rate_in.iloc[0]),
             r3_mango_pmin=f3(mg.rate_tgt.min()), r3_mango_pmax=f3(mg.rate_tgt.max()), r3_soil_pmax=f3(soil.rate_tgt.max()),
             r3_mango_ncal=f0(mg.n_cal.iloc[0]), r3_mango_h_lt15=str(int((mg.harmful & (mg.rate_tgt < 0.15)).sum())), r3_mango_nlv=str(int(mg.n_lv.iloc[0])))
    for key in ("D1", "S4"):
        for r in Q[key]:
            k = f"r3{key.lower()}_{K(r['method'])}"; N[k] = pct(r["fa"], 2); N[k + "_hi"] = pct(r["hi"], 2); N[k + "_lo"] = pct(r["lo"], 2); N[k + "_max"] = pct(r["max_unit"], 1); N[k + "_n"] = f0(r["n"])
            N[k + "_1"] = pct(r["fa"], 1); N[k + "_lo1"] = pct(r["lo"], 1); N[k + "_hi1"] = pct(r["hi"], 1)
    for c in ("D1_pass", "D2_pass", "D3_pass", "S4_B10_exceeds_alpha"): N[f"r3_{c}"] = {True: "confirmed", False: "not confirmed"}[Q[c]]
    def tst(prefix, r):
        k = f"{prefix}_{K(r['comparator'])}"
        N[k + "_better"] = str(r["n_ref_better"]); N[k + "_worse"] = str(r["n_ref_worse"]); N[k + "_ties"] = str(r["n_ties"]); N[k + "_n"] = str(r["n_scenarios"])
        N[k + "_hl"] = f0(r["hl_diff"]); N[k + "_p"] = pv(r["holm_p"]) if "holm_p" in r else ""
        if "hl_ci_lo" in r and r["hl_ci_lo"] == r["hl_ci_lo"]: N[k + "_ci"] = f"{round(r['hl_ci_lo'])} to {round(r['hl_ci_hi'])}"
    for r in Q["primary"]: tst("r3p", r)
    for r in Q["secondary"]: tst("r3s_" + r["test"].split()[1], r)
    for r in Q["b10_vs_avulab"]: tst("r3b10", r)
    for m, v in Q["mean_rmd_harmful"].items(): N[f"r3_rmd_{K(m)}"] = f0(v)
    for m, v in Q["S5_mean_alarm_benign"].items(): N[f"r3_spec_{K(m)}"] = f2(v)
    for r in Q["S6"]: N[f"r3c_chron_{K(r['method'])}"] = pct(r["chronological"], 1); N[f"r3c_rand_{K(r['method'])}"] = pct(r["random"], 1)
    for r in Q.get("S6_strata", []):
        N[f"r3st_viol_{K(r['method'])}"] = pct(r["local_violation"], 1); N[f"r3st_ok_{K(r['method'])}"] = pct(r["no_local_violation"], 1)
    N.update(r3st_n_viol=str(Q["S6_strata_n"]["local_violation"]), r3st_n_ok=str(Q["S6_strata_n"]["no_local_violation"]), r3c_wmax=pct(Q["S6_window_rate_max"], 1))
    if os.path.exists(os.path.join(R, "replication_statistics.json")):   # studies 2 + 3 combined counts (descriptive)
        Q2 = json.load(open(os.path.join(R, "replication_statistics.json")))
        p2 = {r["comparator"]: r for r in Q2["primary"]}; p3 = {r["comparator"]: r for r in Q["primary"]}
        for c in ("B4-cusum-50k", "B9-PR-CMEB"):
            N[f"r23_better_{K(c)}"] = str(p2[c]["n_ref_better"] + p3[c]["n_ref_better"]); N[f"r23_worse_{K(c)}"] = str(p2[c]["n_ref_worse"] + p3[c]["n_ref_worse"])
            N[f"r23_ties_{K(c)}"] = str(p2[c]["n_ties"] + p3[c]["n_ties"])
        N["r23_harm"] = str(Q2["n_harmful"] + Q["n_harmful"]); N["r23_units"] = str(Q2["n_units"] + Q["n_units"])
    sp = Q["S6_pool"]; N.update(r3c_days=str(int(sp["n_days"])), r3c_roll=pct(sp["max_rolling200_rate"], 1), r3c_rate=pct(sp["rate"], 1), r3c_n=f0(sp["n_dated"]),
                                r3c_first=sp["first"], r3c_last=sp["last"])
if os.path.exists(os.path.join(R, "round1_statistics.json")):   # internal review round 1, exploratory D22-D25
    O = json.load(open(os.path.join(R, "round1_statistics.json")))
    db = {(r["method"], r["horizon"]): r for r in O["det_boundary"]}
    for m in ("AV-A-det", "AV-U-det", "AV-A-det50k", "AV-U-det50k"):
        r = db[(m, 20000)]; k = f"r1_det_{K(m)}"; N[k] = pct(r["fa"], 1); N[k + "_ci"] = f"{pct(r['lo'], 1)}–{pct(r['hi'], 1)}"; N[k + "_hi"] = pct(r["hi"], 2)
        N[k + "_2000"] = pct(db[(m, 2000)]["fa"], 1); N[k + "_n"] = f0(r["n"])
    lt = {r["comparator"]: r for r in O["det_longpre_tests"]}; N["r1_det_lp_n"] = str(O["det_longpre_n"])
    for m in ("AV-A-det50k", "AV-U-det50k", "AV-A-det", "AV-U-det"):
        r = lt[m]; k = f"r1_lp_{K(m)}"; N[k + "_faster"] = str(r["n_ref_worse"]); N[k + "_slower"] = str(r["n_ref_better"]); N[k + "_ties"] = str(r["n_ties"])
        N[k + "_hl"] = f0(abs(r["hl_diff"])); N[k + "_p"] = pv(r["holm_p"])
    dt = {r["method"]: r for r in O["det_table"]}
    for m in dt: N[f"r1_lp_rmd_{K(m)}"] = f0(dt[m]["rmd_mean"])
    for key, pre in (("ramp_23", "r1_ramp23"), ("ramp_1", "r1_ramp1"), ("ramp_AV_A_all", "r1_rampA")):
        for r in O[key]:
            k = f"{pre}_{K(r['comparator'])}"; N[k + "_better"] = str(r["n_ref_better"]); N[k + "_ties"] = str(r["n_ties"]); N[k + "_worse"] = str(r["n_ref_worse"])
            N[k + "_n"] = str(r["n_scenarios"]); N[k + "_hl"] = f0(r["hl_diff"]); N[k + "_ci"] = f"{round(r['hl_ci_lo'])} to {round(r['hl_ci_hi'])}"; N[k + "_p"] = pv(r["holm_p"])
    rt = pd.DataFrame(O["ramp_table"])
    for (s_, m), r in rt.set_index(["study", "method"]).iterrows(): N[f"r1_ramp_pw_{s_}_{K(m)}"] = f2(r.power_mean); N[f"r1_ramp_rmd_{s_}_{K(m)}"] = f0(r.rmd_mean)
    N["r1_ramp_fapre_max"] = f3(O["ramp_fa_pre_max"])
    tl = O["tablet"]; N.update(r1_tab_lam=f1(tl["lam"]), r1_tab_lam_prereg=f1(tl["lam_prereg"]), r1_tab_rate=f3(tl["rate_tgt"]), r1_tab_rate_in=f3(tl["rate_in"]),
                               r1_tab_B4=f2(tl["alarm_any"]["B4-cusum"]), r1_tab_avmax=f2(max(tl["alarm_any"][m] for m in ("AV-A", "AV-U", "AV-U-lab", "B4-cusum-50k", "B9-PR-CMEB"))))
    for c in ("B4-cusum-50k", "B9-PR-CMEB"):
        r = O[f"d25a_{c}"]; k = f"r1_sz_{K(c)}"
        for f in ("n", "sig_faster", "sig_slower", "faster_ge20", "faster_lt20", "ties", "slower", "both_power_lt02", "ulab_power_lt02"): N[f"{k}_{f}"] = str(r[f])
        N[k + "_gain_med"] = f1(r["refs_gain_median"]); N[k + "_gain_max"] = f1(r["refs_gain_max"]); N[k + "_pw_ulab"] = f2(r["power_mean_ulab"]); N[k + "_pw_comp"] = f2(r["power_mean_comp"])
    for r in O["d25b"]:
        k = f"r1_corn{2 if r['clustering'].startswith('two') else 1}_{K(r['reference'])}"
        N[k + "_n"] = str(r["n"]); N[k + "_better"] = str(r["better"]); N[k + "_worse"] = str(r["worse"]); N[k + "_ties"] = str(r["ties"]); N[k + "_hl"] = f0(r["hl"]); N[k + "_p"] = pv(r["holm_p"])
    N["r1_corn_n"] = str(O["d25b_n_corn_harm"])
    c = O["d25c_summary"]; N.update(r1_pl_n=str(c["n"]), r1_pl_rmin=f1(c["ratio_mean_min"]), r1_pl_rmax=f1(c["ratio_mean_max"]), r1_pl_medmin=f1(c["ratio_median_min"]),
                                    r1_pl_medmax=f1(c["ratio_median_max"]), r1_pl_p1min=f2(c["p1_min"]), r1_pl_p1max=f2(c["p1_max"]), r1_pl_nmid=str(c["n_mid"]),
                                    r1_pl_midmin=f1(c["mid_ratio_mean_min"]), r1_pl_midmax=f1(c["mid_ratio_mean_max"]))
tot = 0.0
for f in os.listdir(R):
    if f.startswith("run_info_full"): tot += sum(json.load(open(os.path.join(R, f)))["timings_s"].values())
N["runtime_min"] = f0(tot / 60)
save_json(N, os.path.join(R, "manuscript_numbers.json")); print(len(N), "numbers")
