"""All real-data experiments (Exp-M, Exp-V, Exp-H, Exp-B, Exp-A, Exp-R, Exp-C, Exp-E).
Every experiment writes raw per-replication CSVs to results/raw/ and summaries to results/.
Nothing in this file is hand-entered; manuscript numbers are generated from these outputs."""
import os, sys, glob, json, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd, yaml
from avopv.data.scenarios import load_bundle, SCENARIOS
from avopv.evaluation.runner import run_methods, AV_VARIANTS, PROXY_VARIANTS
from avopv.evaluation.metrics import summarize_change, summarize_null
from avopv.monitoring.streams import make_streams, gather
from avopv.monitoring import eprocess as ep, baselines as bl
from avopv.utils import PATHS, ROOT, ensure_dirs, get_logger, save_json

with open(os.path.join(ROOT, "config", "default.yaml")) as _f: CFG = yaml.safe_load(_f)
RAW = os.path.join(PATHS["results"], "raw")
MAIN = ["AV-A", "AV-U", "B1-binom", "B2-binom-bonf", "B3-pchart", "B4-cusum", "B4-cusum-50k", "B5-ewma", "B6-QT2-cusum", "B7-CTM"]
LABEL_BASED = ["AV-A", "AV-U", "AV-A-hedge", "AV-A-g98", "AV-A-mix", "AV-A-DR", "B1-binom", "B2-binom-bonf", "B3-pchart", "B4-cusum", "B4-cusum-50k", "B5-ewma"]
ABLATION = ["AV-A", "AV-U", "AV-A-DR", "AV-U-DR", "AV-A-cum", "AV-A-mix", "AV-A-hedge", "AV-A-g98", "AV-A-pimin8", "AV-A-pimin2",
            "AV-A-gT2", "AV-A-gQ", "AV-A-gSpread", "AV-A-gT2Q", "AV-A-gRandom"]
log = get_logger("experiments")


def bundles(model="pls"):
    out = {}
    for f in sorted(glob.glob(os.path.join(PATHS["processed"], model, "*.npz"))):
        sid, prop = os.path.basename(f)[:-4].split("_", 1)
        out[(sid, prop)] = load_bundle(f)
    return out


def unit(sid, prop):
    return sid if SCENARIOS[sid]["kind"] != "corn" else f"{sid}-{prop}"


def scenario_table(B):
    rows = []
    for (sid, prop), b in B.items():
        p = b["pools"]; tgt = p["target"]
        rows.append(dict(unit=unit(sid, prop), sid=sid, prop=prop, label=SCENARIOS[sid]["label"], kind=SCENARIOS[sid]["kind"], n_lv=b["n_lv"],
                         lam=b["lambda"], n_cal=b["n_cal"], n_val=len(p["validation"]["y"]), n_in=len(p["indomain"]["y"]), n_tgt=len(tgt["y"]),
                         rmsep_val=float(np.sqrt(np.mean(p["validation"]["err"] ** 2))), rmsep_in=float(np.sqrt(np.mean(p["indomain"]["err"] ** 2))),
                         rmsep_tgt=float(np.sqrt(np.mean(tgt["err"] ** 2))), bias_tgt=float(np.mean(tgt["err"])),
                         rate_in=float(p["indomain"]["exceed"].mean()), rate_tgt=float(tgt["exceed"].mean()),
                         harmful=bool(tgt["exceed"].mean() > CFG["p0"])))
    return pd.DataFrame(rows)


def _save(df, name):
    os.makedirs(RAW, exist_ok=True); df.to_csv(os.path.join(RAW, f"{name}.csv.gz"), index=False, compression="gzip")


def exp_main(B, R, quick=False):
    """Exp-M: all scenarios, main method set, b = 0.05, 500 in-domain then 1,500 target samples."""
    dfs = []
    for i, ((sid, prop), b) in enumerate(B.items()):
        t0 = time.time()
        d = run_methods(b, CFG, MAIN, R, CFG["budget"], CFG["stream"]["pre_change"], CFG["stream"]["post_change"], CFG["seed"] + 1000 * i)
        d["scenario"] = unit(sid, prop); dfs.append(d); log.info(f"Exp-M {unit(sid, prop)} done in {time.time()-t0:.1f}s")
    df = pd.concat(dfs); _save(df, "exp_main")
    s = summarize_change(df); s.to_csv(os.path.join(PATHS["results"], "exp_main_summary.csv"), index=False)
    return s


def _boundary_lambda(absE, p0):
    """Smallest attainable limit such that the empirical exceedance rate of the pool is <= p0 (exact H0 boundary)."""
    v = np.sort(absE); k = int(np.floor(p0 * len(v)))
    lam = v[len(v) - k - 1] if k < len(v) else 0.0
    assert np.mean(absE > lam) <= p0 + 1e-12
    return float(lam)


def exp_validity(B, R, quick=False):
    """Exp-V: (a) i.i.d. boundary null (pool rate = p0); (b) non-stationary null (tercile blocks of the proxy,
    every block rate <= p0), streams of 2,000 sampled with replacement from the in-domain pool."""
    p0 = CFG["p0"]; T = CFG["stream"]["null_length"]; dfs = []
    for i, ((sid, prop), b) in enumerate(B.items()):
        pin = b["pools"]["indomain"]; n = len(pin["y"]); rng = np.random.default_rng(CFG["seed"] + 77 + i)
        # (a) iid boundary null
        lam_a = _boundary_lambda(pin["abs_err"], p0)
        idx = rng.integers(0, n, size=(R, T)); U = rng.random((R, T)); th = rng.random((R, T))
        d = run_methods(b, CFG, LABEL_BASED, R, CFG["budget"], T, 0, 0, lam=lam_a, stream_override=(idx, U, th))
        d["scenario"] = unit(sid, prop); d["null"] = "iid_boundary"; dfs.append(d)
        # (b) non-stationary null: terciles of g, blocks of 250 cycling high, low, mid
        rk = np.argsort(np.argsort(pin["g"], kind="stable"), kind="stable"); lab = (3 * rk) // n   # rank terciles (ties broken by order)
        lam_b = max(_boundary_lambda(pin["abs_err"][lab == k], p0) for k in range(3))
        order = [2, 0, 1]; idx = np.empty((R, T), dtype=np.int64)
        for t0 in range(0, T, 250):
            k = order[(t0 // 250) % 3]; members = np.flatnonzero(lab == k)
            idx[:, t0:t0 + 250] = members[rng.integers(0, len(members), size=(R, min(250, T - t0)))]
        U = rng.random((R, T)); th = rng.random((R, T))
        d = run_methods(b, CFG, LABEL_BASED, R, CFG["budget"], T, 0, 0, lam=lam_b, stream_override=(idx, U, th))
        d["scenario"] = unit(sid, prop); d["null"] = "nonstationary_boundary"
        d["block_rates"] = json.dumps([float(np.mean(pin["abs_err"][lab == k] > lam_b)) for k in range(3)]); dfs.append(d)
        log.info(f"Exp-V {unit(sid, prop)} done")
    df = pd.concat(dfs); _save(df, "exp_validity")
    s = summarize_null(df, ("null", "scenario", "method")); s.to_csv(os.path.join(PATHS["results"], "exp_validity_summary.csv"), index=False)
    return s


def exp_long_horizon(B, R, T=20000, quick=False):
    """Exp-H: long deployments. Label-based monitors on the i.i.d. boundary null (rate = p0) and label-free monitors on
    in-domain streams (natural rate), T = 20,000 samples."""
    p0 = CFG["p0"]; dfs = []
    sel = [k for k in B if SCENARIOS[k[0]]["kind"] in ("visnir", "mir", "tablets")]
    for i, key in enumerate(sel):
        b = B[key]; pin = b["pools"]["indomain"]; n = len(pin["y"]); rng = np.random.default_rng(CFG["seed"] + 991 + i)
        idx = rng.integers(0, n, size=(R, T)); U = rng.random((R, T)); th = rng.random((R, T))
        lam_a = _boundary_lambda(pin["abs_err"], p0)
        d = run_methods(b, CFG, ["AV-A", "AV-U", "B1-binom", "B3-pchart", "B4-cusum", "B4-cusum-2k", "B4-cusum-50k", "B5-ewma", "B5-ewma-2k"], R, CFG["budget"], T, 0, 0, lam=lam_a, stream_override=(idx, U, th))
        d["scenario"] = unit(*key); d["null"] = "boundary_T20000"; dfs.append(d)
        d = run_methods(b, CFG, ["B6-QT2-cusum", "B7-CTM"], R, CFG["budget"], T, 0, 0, stream_override=(idx, U, th))
        d["scenario"] = unit(*key); d["null"] = "indomain_T20000"; dfs.append(d)
        log.info(f"Exp-H {unit(*key)} done")
    df = pd.concat(dfs); _save(df, "exp_long_horizon")
    # false alarm by horizon checkpoints
    rows = []
    for (nl, sc, m), g in df.groupby(["null", "scenario", "method"]):
        for h in (2000, 5000, 10000, 20000):
            k = int(((g["alarm"] >= 0) & (g["alarm"] < h)).sum()); rows.append(dict(null=nl, scenario=sc, method=m, horizon=h, fa=k / len(g), n=len(g)))
    s = pd.DataFrame(rows); s.to_csv(os.path.join(PATHS["results"], "exp_long_horizon_summary.csv"), index=False)
    return s


def exp_budget(B, R, quick=False):
    """Exp-B: budget sweep on harmful scenarios."""
    dfs = []; budgets = CFG["budgets_sweep"]
    for i, ((sid, prop), b) in enumerate(B.items()):
        if not b["pools"]["target"]["exceed"].mean() > CFG["p0"]: continue
        for bb in budgets:
            d = run_methods(b, CFG, ["AV-A", "AV-U", "AV-A-hedge", "B1-binom", "B4-cusum", "B4-cusum-50k"], R, bb, CFG["stream"]["pre_change"], CFG["stream"]["post_change"], CFG["seed"] + 1000 * i)
            d["scenario"] = unit(sid, prop); dfs.append(d)
        log.info(f"Exp-B {unit(sid, prop)} done")
    df = pd.concat(dfs); _save(df, "exp_budget")
    s = summarize_change(df, ("scenario", "method", "b")); s.to_csv(os.path.join(PATHS["results"], "exp_budget_summary.csv"), index=False)
    return s


def exp_ablation(B, R, b_abl=0.10, quick=False):
    """Exp-A: component ablation on harmful scenarios at b = 0.10 (more power to discriminate variants)."""
    dfs = []
    for i, ((sid, prop), b) in enumerate(B.items()):
        if not b["pools"]["target"]["exceed"].mean() > CFG["p0"]: continue
        d = run_methods(b, CFG, ABLATION, R, b_abl, CFG["stream"]["pre_change"], CFG["stream"]["post_change"], CFG["seed"] + 1000 * i)
        d["scenario"] = unit(sid, prop); dfs.append(d); log.info(f"Exp-A {unit(sid, prop)} done")
    df = pd.concat(dfs); _save(df, "exp_ablation")
    s = summarize_change(df); s.to_csv(os.path.join(PATHS["results"], "exp_ablation_summary.csv"), index=False)
    return s


def exp_robustness(B, R, quick=False):
    """Exp-R: (i) alpha; (ii) acceptance-limit quantile with matched p0; (iii) model family (HGB); (iv) multi-property
    FWER (corn); (v) detector vs test mode after a long in-control period."""
    out = {}; bb = 0.10; harm = [k for k, b in B.items() if b["pools"]["target"]["exceed"].mean() > CFG["p0"] and SCENARIOS[k[0]]["kind"] != "corn"]
    # (i) alpha
    dfs = []
    for i, k in enumerate(harm):
        for a in (0.01, 0.05, 0.10):
            d = run_methods(B[k], CFG, ["AV-A", "AV-U", "B4-cusum", "B4-cusum-50k"], R, bb, 500, 1500, CFG["seed"] + 1000 * i, alpha=a)
            d["scenario"] = unit(*k); dfs.append(d)
    d1 = pd.concat(dfs); _save(d1, "exp_rob_alpha"); out["alpha"] = summarize_change(d1, ("scenario", "method", "alpha"))
    # (ii) acceptance limit quantile q with p0 = 2(1-q)
    dfs = []
    for i, k in enumerate(B):
        if SCENARIOS[k[0]]["kind"] == "corn": continue
        val = B[k]["pools"]["validation"]["abs_err"]
        for q, p0 in ((0.90, 0.20), (0.95, 0.10), (0.99, 0.02)):
            lam = float(np.quantile(val, q))
            d = run_methods(B[k], CFG, ["AV-A", "AV-U", "B4-cusum", "B4-cusum-50k"], R, bb, 500, 1500, CFG["seed"] + 1000 * i, p0=p0, lam=lam)
            d["scenario"] = unit(*k); d["lam_q"] = q; d["rate_tgt"] = float(np.mean(B[k]["pools"]["target"]["abs_err"] > lam)); dfs.append(d)
    d2 = pd.concat(dfs); _save(d2, "exp_rob_limit"); out["limit"] = summarize_change(d2, ("scenario", "method", "lam_q", "p0", "rate_tgt"))
    # (iii) model family
    H = bundles("hgb")
    dfs = []
    for i, (k, b) in enumerate(H.items()):
        d = run_methods(b, CFG, ["AV-A", "AV-U", "B4-cusum", "B4-cusum-50k"], R, bb, 500, 1500, CFG["seed"] + 1000 * i)
        d["scenario"] = unit(*k); d["model"] = "hgb"; d["rate_tgt"] = float(b["pools"]["target"]["exceed"].mean()); dfs.append(d)
    if dfs:
        d3 = pd.concat(dfs); _save(d3, "exp_rob_model"); out["model"] = summarize_change(d3, ("scenario", "method", "rate_tgt"))
    # (iv) multi-property FWER on corn: boundary null family-wise false alarm and detection
    rows = []
    for sid in ("S14", "S15"):
        if (sid, "moisture") not in B: continue
        props = ["moisture", "oil", "protein", "starch"]; bs = [B[(sid, p)] for p in props]
        n = len(bs[0]["pools"]["indomain"]["y"]); rng = np.random.default_rng(CFG["seed"] + int(sid[1:]))
        T = 2000; Rv = R * 5; idx = rng.integers(0, n, size=(Rv, T)); U = rng.random((Rv, T))
        E_null = [(bk["pools"]["indomain"]["abs_err"][idx] > _boundary_lambda(bk["pools"]["indomain"]["abs_err"], CFG["p0"])).astype(np.int8) for bk in bs]
        g_null = [bk["pools"]["indomain"]["g"][idx] for bk in bs]
        for corr, label in ((True, "Bonferroni K/alpha (FWER)"), (False, "per-property 1/alpha (uncorrected)")):
            res = ep.run_av_multi(E_null, g_null, U, CFG["p0"], CFG["alpha"] if corr else CFG["alpha"] * 4, bb, discount=CFG["monitor"]["discount"])
            rows.append(dict(scenario=sid, setting=label, stream="boundary_null", fwer=float(np.mean(res["alarm_any"] >= 0)), n=Rv))
        idx2, U2, _ = make_streams(n, n, R, 500, 1500, CFG["seed"] + 5 + int(sid[1:]), True, True)
        E_c = [gather(bk["pools"], idx2, "exceed") for bk in bs]; g_c = [gather(bk["pools"], idx2, "g") for bk in bs]
        res = ep.run_av_multi(E_c, g_c, U2, CFG["p0"], CFG["alpha"], bb, discount=CFG["monitor"]["discount"])
        a = res["alarm_any"]; rows.append(dict(scenario=sid, setting="Bonferroni K/alpha (FWER)", stream="change", fa_pre=float(np.mean((a >= 0) & (a < 500))),
                                               power=float(np.mean(a >= 500)), delay_median=float(np.median(a[a >= 500] - 499)) if np.any(a >= 500) else np.nan, n=R))
    out["multi"] = pd.DataFrame(rows)
    # (v) detector vs test after a long in-control period (pre = 5,000)
    dfs = []
    for i, k in enumerate(harm):
        d = run_methods(B[k], CFG, ["AV-A", "AV-A-det", "AV-U", "AV-U-det", "B4-cusum-50k"], R, CFG["budget"], 5000, 1500, CFG["seed"] + 1000 * i)
        d["scenario"] = unit(*k); dfs.append(d)
    d5 = pd.concat(dfs); _save(d5, "exp_rob_longpre"); out["longpre"] = summarize_change(d5)
    for k, v in out.items(): v.to_csv(os.path.join(PATHS["results"], f"exp_robustness_{k}.csv"), index=False)
    return out


def exp_compute(B):
    """Exp-C: wall-clock cost per update (single stream, 20,000 samples) and per-spectrum prediction+diagnostics cost."""
    import timeit
    rng = np.random.default_rng(0); T = 20000
    E = (rng.random((1, T)) < 0.1).astype(np.int8); g = rng.uniform(0.01, 0.4, (1, T)); U = rng.random((1, T))
    rows = []
    for name, fn in {"AV-A (test)": lambda: ep.run_av(E, g, U, 0.1, 0.05, 0.05, discount=0.9),
                     "AV-A-hedge": lambda: ep.run_av(E, g, U, 0.1, 0.05, 0.05, bet="hedge"),
                     "B4 Bernoulli CUSUM": lambda: bl.bernoulli_cusum_stat(E, U < 0.05, 0.1, 0.2),
                     "B5 EWMA": lambda: bl.ewma_stat(E, U < 0.05, 0.1, 0.1),
                     "B7 CTM": lambda: bl.run_ctm(rng.random((1, 2000)), rng.random(2000), rng.random((1, 2000)), 0.05)}.items():
        n_samp = 2000 if "CTM" in name else T
        t = min(timeit.repeat(fn, number=1, repeat=3)) / n_samp * 1e6
        rows.append(dict(method=name, microseconds_per_sample=t, state_floats=dict(zip(["AV-A (test)", "AV-A-hedge", "B4 Bernoulli CUSUM", "B5 EWMA", "B7 CTM"], [8, 25, 1, 1, "O(t) (rank set)"]))[name]))
    # chemometric side: PLS prediction + T2/Q + bagged spread per spectrum (refit small model on stored scenario data is not needed)
    from avopv.models.calibration import PLSCalibration
    X = rng.normal(size=(3000, 525)); y = X[:, :5].sum(1) + rng.normal(size=3000)
    m = PLSCalibration(max_lv=20, n_bags=10).fit(X, y, np.arange(3000) % 300)
    Xn = rng.normal(size=(5000, 525)); t = min(timeit.repeat(lambda: (m.predict(Xn), m.diagnostics(Xn)), number=1, repeat=3)) / 5000 * 1e6
    rows.append(dict(method="PLS prediction + T2/Q + 10-bag spread (525 variables)", microseconds_per_sample=t, state_floats="model"))
    df = pd.DataFrame(rows); df.to_csv(os.path.join(PATHS["results"], "exp_compute.csv"), index=False)
    return df


def exp_error_analysis(B):
    """Exp-E: why monitors succeed or fail. Bias/dispersion decomposition of target errors, proxy discrimination (AUC),
    adaptive-sampling variance ratio, oracle growth-rate-predicted delay."""
    from scipy.stats import mannwhitneyu
    rows = []
    for (sid, prop), b in B.items():
        t = b["pools"]["target"]; E = t["exceed"].astype(float); lam = b["lambda"]; g = t["g"]; p1 = E.mean()
        auc = mannwhitneyu(g[E == 1], g[E == 0]).statistic / (E.sum() * (1 - E).sum()) if 0 < p1 < 1 else np.nan
        bias = float(np.mean(t["err"])); sd = float(np.std(t["err"]))
        # share of exceedances that disappear after removing the mean bias (bias-driven failures)
        E_nobias = (np.abs(t["err"] - bias) > lam).mean()
        def second_moment_ratio(h, bud=CFG["budget"]):
            pi = np.clip(bud * h / h.mean(), bud * CFG["monitor"]["pi_min_factor"], 1.0)
            return float(np.mean(E / pi) / np.mean(E / bud)) if p1 > 0 else np.nan
        vr = second_moment_ratio(np.sqrt(g)); vr_oracle = second_moment_ratio(np.sqrt(E + 1e-3))
        # oracle constant-bet growth rate for IPW increments under uniform and adaptive sampling at b = 0.05
        def growth(pi):
            ks = np.linspace(0, 1 / CFG["p0"] * 0.5, 400)[1:]
            z_lab = E / pi
            # E log(1 + k (Z - p0)) where Z = S E / pi with S ~ Bern(pi)
            v = [np.mean(pi * np.log1p(k * (z_lab - CFG["p0"])) + (1 - pi) * np.log1p(-k * CFG["p0"])) for k in ks]
            return max(max(v), 0.0)
        bud = CFG["budget"]; pi_u = np.full(len(E), bud)
        pi_a = np.clip(bud * np.sqrt(g) / np.sqrt(g).mean(), bud * CFG["monitor"]["pi_min_factor"], 1.0); pi_a *= bud / pi_a.mean()
        gu, ga = growth(pi_u), growth(np.clip(pi_a, 1e-6, 1))
        rows.append(dict(unit=unit(sid, prop), rate_tgt=p1, harmful=p1 > CFG["p0"], lam=lam, bias=bias, bias_over_lambda=bias / lam, sd_over_lambda=sd / lam,
                         rate_after_bias_removal=float(E_nobias), proxy_auc=auc, mean_g_target=float(g.mean()), mean_g_indomain=float(b["pools"]["indomain"]["g"].mean()),
                         var_ratio_adaptive=vr, var_ratio_oracle=vr_oracle, growth_uniform=gu, growth_adaptive=ga,
                         pred_delay_uniform=np.log(1 / CFG["alpha"]) / gu if gu > 0 else np.inf, pred_delay_adaptive=np.log(1 / CFG["alpha"]) / ga if ga > 0 else np.inf))
    df = pd.DataFrame(rows); df.to_csv(os.path.join(PATHS["results"], "exp_error_analysis.csv"), index=False)
    return df


def run(mode="full", only=None):
    ensure_dirs(); quick = mode == "quick"
    Rm = CFG["replications"]["quick"] if quick else CFG["replications"]["main"]
    Rv = CFG["replications"]["quick"] if quick else CFG["replications"]["validity"]
    B = bundles("pls")
    if quick:   # pipeline check on a reduced scenario set
        B = {k: v for k, v in B.items() if k[0] in ("S04", "S13", "S08") or (k[0] == "S14")}
    scen = scenario_table(B); scen.to_csv(os.path.join(PATHS["results"], "scenarios.csv"), index=False)
    timings = {}
    for name, fn in [("main", lambda: exp_main(B, Rm, quick)), ("validity", lambda: exp_validity(B, Rv, quick)),
                     ("long_horizon", lambda: exp_long_horizon(B, Rm if not quick else 10, 20000 if not quick else 4000, quick)),
                     ("budget", lambda: exp_budget(B, Rm, quick)), ("ablation", lambda: exp_ablation(B, Rm, quick=quick)),
                     ("robustness", lambda: exp_robustness(B, Rm, quick)), ("compute", lambda: exp_compute(B)), ("error", lambda: exp_error_analysis(B))]:
        if only and name not in only: continue
        t0 = time.time(); fn(); timings[name] = time.time() - t0; log.info(f"== {name} finished in {timings[name]:.0f}s")
    save_json({"mode": mode, "timings_s": timings}, os.path.join(PATHS["results"], f"run_info_{mode}{'_' + '_'.join(only) if only else ''}.json"))


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "full", sys.argv[2:] or None)
