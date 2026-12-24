"""Review-stage experiments (added after the pre-registered analysis; see DEVIATIONS.md D10-D14).

Exp-X1  main design (same streams as Exp-M) with: the pre-registered discount (AV-A-g98, AV-U-g98), the labelled-
        subsequence e-process (AV-U-lab), an ISO 12099-type bias chart (B8) and Podkopaev-Ramdas risk tracking (B9).
Exp-X2  validity of AV-U-lab and B9 at the i.i.d. boundary null (R = 1,000) and over 20,000 samples (R = 200);
        bias chart designed for 2,000 samples run for 20,000 in-domain samples.
Exp-X3  real chronological order: windows of 2,000 consecutive KSSL vis-NIR scans ordered by scan date versus
        random order of the same pool, in-control (pre-registered lambda).
Exp-X4  planning bound: synthetic Bernoulli streams, observed delays of AV-U / AV-U-lab versus the information bounds.
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from experiments import CFG, PATHS, RAW, bundles, unit, _save, _boundary_lambda, log, SCENARIOS
from avopv.evaluation.runner import run_methods
from avopv.evaluation.metrics import summarize_change, summarize_null
from avopv.monitoring import eprocess as ep, baselines as bl

X_MAIN = ["AV-A-g98", "AV-U-g98", "AV-U-lab", "AV-U-lab-g98", "AV-A-lab", "B8-bias-cusum", "B9-PR-CMEB"]


def exp_x_main(B, R):
    dfs = []
    for i, ((sid, prop), b) in enumerate(B.items()):     # identical seeds to Exp-M -> identical streams and uniforms
        d = run_methods(b, CFG, X_MAIN, R, CFG["budget"], CFG["stream"]["pre_change"], CFG["stream"]["post_change"], CFG["seed"] + 1000 * i)
        d["scenario"] = unit(sid, prop); dfs.append(d); log.info(f"Exp-X1 {unit(sid, prop)}")
    df = pd.concat(dfs); _save(df, "exp_x_main")
    s = summarize_change(df); s.to_csv(os.path.join(PATHS["results"], "exp_x_main_summary.csv"), index=False); return s


def exp_x_validity(B, R_v, R_h, T_h=20000):
    p0 = CFG["p0"]; T = CFG["stream"]["null_length"]; dfs = []
    for i, ((sid, prop), b) in enumerate(B.items()):
        pin = b["pools"]["indomain"]; n = len(pin["y"]); rng = np.random.default_rng(CFG["seed"] + 77 + i)
        lam = _boundary_lambda(pin["abs_err"], p0)       # same generator and draws as Exp-V (a)
        idx = rng.integers(0, n, size=(R_v, T)); U = rng.random((R_v, T)); th = rng.random((R_v, T))
        d = run_methods(b, CFG, ["AV-U-lab", "AV-U-lab-g98", "B9-PR-CMEB"], R_v, CFG["budget"], T, 0, 0, lam=lam, stream_override=(idx, U, th))
        d["scenario"] = unit(sid, prop); d["null"] = "iid_boundary"; dfs.append(d)
    sel = [k for k in B if SCENARIOS[k[0]]["kind"] in ("visnir", "mir", "tablets")]
    for i, key in enumerate(sel):
        b = B[key]; pin = b["pools"]["indomain"]; n = len(pin["y"]); rng = np.random.default_rng(CFG["seed"] + 991 + i)
        idx = rng.integers(0, n, size=(R_h, T_h)); U = rng.random((R_h, T_h)); th = rng.random((R_h, T_h))   # same as Exp-H
        lam = _boundary_lambda(pin["abs_err"], p0)
        d = run_methods(b, CFG, ["AV-U-lab", "B9-PR-CMEB"], R_h, CFG["budget"], T_h, 0, 0, lam=lam, stream_override=(idx, U, th))
        d["scenario"] = unit(*key); d["null"] = "boundary_T20000"; dfs.append(d)
        d = run_methods(b, CFG, ["B8-bias-cusum-2k"], R_h, CFG["budget"], T_h, 0, 0, stream_override=(idx, U, th))
        d["scenario"] = unit(*key); d["null"] = "indomain_T20000"; dfs.append(d)
        log.info(f"Exp-X2 {unit(*key)}")
    df = pd.concat(dfs); _save(df, "exp_x_validity")
    rows = []
    for (nl, sc, m), g in df.groupby(["null", "scenario", "method"]):
        hs = (T,) if nl == "iid_boundary" else (2000, 5000, 10000, 20000)
        for h in hs:
            k = int(((g["alarm"] >= 0) & (g["alarm"] < h)).sum()); rows.append(dict(null=nl, scenario=sc, method=m, horizon=h, fa=k / len(g), n=len(g)))
    s = pd.DataFrame(rows); s.to_csv(os.path.join(PATHS["results"], "exp_x_validity_summary.csv"), index=False); return s


def _scan_dates(sid, which):
    from avopv.data.scenarios import ossl_split
    sp = ossl_split(sid, CFG); c = "scan.visnir.date.begin_iso.8601_yyyy.mm.dd"
    meta = sp["ks"]["meta"].loc[sp["pool"]] if which == "indomain" else sp["tmeta"]
    return pd.to_datetime(meta[c], errors="coerce").to_numpy()


X3_METHODS = ["AV-A", "AV-U", "AV-U-lab", "B4-cusum", "B4-cusum-50k", "B8-bias-cusum", "B9-PR-CMEB", "B6-QT2-cusum", "B7-CTM"]


def exp_x_temporal(B, R, T=2000):
    """In-control streams in real scan-date order (random start, random order within a day) versus random order."""
    dfs = []; info = []
    cases = [((sid, SCENARIOS[sid]["prop"]), "indomain") for sid in ("S01", "S02", "S03", "S04", "S05", "S06", "S07")] + [(("S01", "soc"), "target")]
    for i, (key, which) in enumerate(cases):
        if key not in B: continue   # quick mode builds only some calibrations; seeds stay tied to the case index
        b = B[key]; P = b["pools"]; pool = P[which]; n = len(pool["y"])
        dates = _scan_dates(key[0], which); assert len(dates) == n
        ok = ~pd.isna(dates); rng = np.random.default_rng(CFG["seed"] + 4242 + i)
        days = (dates.astype("datetime64[D]").astype("int64")).astype(float); days[~ok] = np.inf
        valid_n = int(ok.sum()); W = min(T, valid_n)
        idx_c = np.empty((R, W), np.int64); idx_r = np.empty((R, W), np.int64)
        for r in range(R):
            order = np.lexsort((rng.random(n), days))[:valid_n]          # chronological, random within a day
            s0 = rng.integers(0, valid_n - W + 1); idx_c[r] = order[s0:s0 + W]
            idx_r[r] = rng.choice(order, W, replace=False)
        off = len(P["indomain"]["y"]) if which == "target" else 0       # gather() indexes [indomain, target]
        U = rng.random((R, W)); th = rng.random((R, W))
        for lab, idx in (("chronological", idx_c), ("random", idx_r)):
            d = run_methods(b, CFG, X3_METHODS, R, CFG["budget"], W, 0, 0, stream_override=(idx + off, U, th))
            d["scenario"] = unit(*key) + ("" if which == "indomain" else "-target"); d["order"] = lab; dfs.append(d)
        ex = pool["exceed"][np.lexsort((np.zeros(n), days))[:valid_n]]
        roll = pd.Series(ex).rolling(200).mean().max()
        info.append(dict(scenario=unit(*key) + ("" if which == "indomain" else "-target"), n_dated=valid_n, n=n,
                         first=str(np.nanmin(dates[ok]))[:10], last=str(np.nanmax(dates[ok]))[:10], rate=float(pool["exceed"].mean()),
                         max_rolling200_rate=float(roll), n_days=int(len(np.unique(days[ok])))))
        log.info(f"Exp-X3 {info[-1]}")
    df = pd.concat(dfs); _save(df, "exp_x_temporal")
    s = summarize_null(df, ("scenario", "order", "method")); s.to_csv(os.path.join(PATHS["results"], "exp_x_temporal_summary.csv"), index=False)
    pd.DataFrame(info).to_csv(os.path.join(PATHS["results"], "exp_x_temporal_pools.csv"), index=False); return s


def kl_bern(p, q): return p * np.log(p / q) + (1 - p) * np.log((1 - p) / (1 - q))


def planning_bounds(p1, p0, alpha):
    """References needed (to first order): any valid test >= log(1/alpha)/KL(p1||p0) [Wald/Lorden];
    IPW increments on all samples (b -> 0): log(1/alpha) / (p1 log(p1/p0) - p1 + p0)."""
    la = np.log(1 / alpha)
    return la / kl_bern(p1, p0), la / (p1 * np.log(p1 / p0) - p1 + p0)


def exp_x_planning(R, T=20000):
    p0, alpha = CFG["p0"], CFG["alpha"]; rows = []; rng = np.random.default_rng(CFG["seed"] + 5151)
    for b in (0.02, 0.05, 0.10):
        for p1 in (0.15, 0.2, 0.3, 0.5, 0.8):
            E = (rng.random((R, T)) < p1).astype(np.int8); U = rng.random((R, T))
            g = np.full((R, T), p0)
            res = {"AV-U": ep.run_av(E, g, U, p0, alpha, b, policy="uniform", discount=CFG["monitor"]["discount"], bet_clip=CFG["monitor"]["bet_clip"]),
                   "AV-U-lab": ep.run_av_labelled(E, U, p0, alpha, b, discount=CFG["monitor"]["discount"], bet_clip=CFG["monitor"]["bet_clip"]),
                   "B9-PR-CMEB": bl.run_pr_tracking(E, U, b, p0, alpha)}
            lo, ipw = planning_bounds(p1, p0, alpha)
            for m, r in res.items():
                det = r["alarm"] >= 0
                rows.append(dict(b=b, p1=p1, method=m, power=det.mean(), refs_mean=float(np.mean(r["refs_at_alarm"][det])) if det.any() else np.nan,
                                 refs_median=float(np.median(r["refs_at_alarm"][det])) if det.any() else np.nan,
                                 bound_any_test=lo, bound_ipw=ipw))
            log.info(f"Exp-X4 b={b} p1={p1}")
    s = pd.DataFrame(rows); s.to_csv(os.path.join(PATHS["results"], "exp_x_planning.csv"), index=False); return s


def exp_x_ablation_all(B, R, b_abl=0.10):
    """Ablation extended from the 7 proxy-development units to all harmful units (review stage, D15)."""
    from experiments import ABLATION
    dfs = []
    for i, ((sid, prop), b) in enumerate(B.items()):
        if not b["pools"]["target"]["exceed"].mean() > CFG["p0"]: continue
        d = run_methods(b, CFG, ABLATION + ["AV-U-lab", "AV-A-lab"], R, b_abl, CFG["stream"]["pre_change"], CFG["stream"]["post_change"], CFG["seed"] + 1000 * i)
        d["scenario"] = unit(sid, prop); dfs.append(d); log.info(f"Exp-X5 {unit(sid, prop)}")
    df = pd.concat(dfs); _save(df, "exp_x_ablation_all")
    s = summarize_change(df); s.to_csv(os.path.join(PATHS["results"], "exp_x_ablation_all_summary.csv"), index=False); return s


LAGS = {"none": lambda g, n: np.zeros(n, int), "fixed100": lambda g, n: np.full(n, 100), "fixed500": lambda g, n: np.full(n, 500),
        "exp100": lambda g, n: np.ceil(g.exponential(100, n)).astype(int), "exp500": lambda g, n: np.ceil(g.exponential(500, n)).astype(int)}


def exp_x_delay(B, R, Rv):
    """Exp-X6 (D19): reference results arriving after a laboratory turnaround (AV-U-lab). Change streams as Exp-M
    (same seeds) and boundary streams as Exp-V; lags fixed or exponential; processed in sampling order, and for
    exponential lags also in arrival order."""
    from avopv.monitoring.streams import make_streams, gather
    rows = []; p0, a, b = CFG["p0"], CFG["alpha"], CFG["budget"]; disc = CFG["monitor"]["discount"]
    cases = [(k, True) for k in LAGS] + [("exp100", False), ("exp500", False)]
    for i, (key, bb) in enumerate(B.items()):
        P = bb["pools"]; harmful = P["target"]["exceed"].mean() > p0
        idx, U, _ = make_streams(len(P["indomain"]["y"]), len(P["target"]["y"]), R, CFG["stream"]["pre_change"], CFG["stream"]["post_change"], CFG["seed"] + 1000 * i)
        E = (gather(P, idx, "abs_err") > bb["lambda"]).astype(np.int8)
        rv = np.random.default_rng(CFG["seed"] + 1000 * i + 77); Tn = CFG["stream"]["null_length"]; pin = P["indomain"]
        lam0 = _boundary_lambda(pin["abs_err"], p0); iv = rv.integers(0, len(pin["y"]), size=(Rv, Tn)); Uv = rv.random((Rv, Tn))
        Ev = (pin["abs_err"][iv] > lam0).astype(np.int8)
        for lag, ordered in cases:
            nm = lag + ("" if ordered else "-arrival")
            rc = ep.run_av_labelled_delayed(E, U, p0, a, b, LAGS[lag], ordered, disc, seed=CFG["seed"] + 6000 + i)
            rn = ep.run_av_labelled_delayed(Ev, Uv, p0, a, b, LAGS[lag], ordered, disc, seed=CFG["seed"] + 7000 + i)
            pre = CFG["stream"]["pre_change"]; al = rc["alarm"]; ok = ~((al >= 0) & (al < pre))
            d = np.where(al >= pre, al - pre, CFG["stream"]["post_change"])[ok]
            rows.append(dict(scenario=unit(*key), harmful=bool(harmful), lag=nm, rmd=float(np.mean(np.minimum(d, CFG["stream"]["post_change"]))),
                             fa_pre=float(np.mean(~ok)), fa_boundary=float(np.mean(rn["alarm"] >= 0)), n_boundary=Rv))
        log.info(f"Exp-X6 {unit(*key)}")
    df = pd.DataFrame(rows); df.to_csv(os.path.join(PATHS["results"], "exp_x_delay.csv"), index=False); return df


def exp_x_refnoise(B, R, ks=(0.0, 0.25, 0.5, 1.0)):
    """Exp-X7 (D20): a noisier reference laboratory. In-domain in-control streams (2,000 samples, original lambda);
    extra reference error N(0, (k * SD of validation errors)^2) added to every reference result."""
    rows = []; p0, a, b = CFG["p0"], CFG["alpha"], CFG["budget"]
    for i, (key, bb) in enumerate(B.items()):
        P = bb["pools"]; pin = P["indomain"]; sd = float(np.std(P["validation"]["err"], ddof=1)); rng = np.random.default_rng(CFG["seed"] + 8000 + i)
        idx = rng.integers(0, len(pin["y"]), size=(R, 2000)); U = rng.random((R, 2000)); z = rng.standard_normal((R, 2000))
        for k in ks:
            err = pin["err"][idx] + k * sd * z; E = (np.abs(err) > bb["lambda"]).astype(np.int8)
            r1 = ep.run_av_labelled(E, U, p0, a, b, discount=CFG["monitor"]["discount"])
            rows.append(dict(scenario=unit(*key), k=k, exceed_rate=float(E.mean()), alarm_avulab=float(np.mean(r1["alarm"] >= 0))))
    df = pd.DataFrame(rows); df.to_csv(os.path.join(PATHS["results"], "exp_x_refnoise.csv"), index=False); return df


def run(mode="full", only=None):
    R = CFG["replications"]["quick"] if mode == "quick" else CFG["replications"]["main"]
    Rv = CFG["replications"]["quick"] if mode == "quick" else CFG["replications"]["validity"]
    B = bundles(); todo = only or ["x_main", "x_validity", "x_temporal", "x_planning", "x_ablation_all", "x_delay", "x_refnoise"]; tm = {}
    for name in todo:
        t0 = time.time()
        if name == "x_main": exp_x_main(B, R)
        if name == "x_validity": exp_x_validity(B, Rv, R, T_h=2000 if mode == "quick" else 20000)
        if name == "x_temporal": exp_x_temporal(B, R)
        if name == "x_ablation_all": exp_x_ablation_all(B, R)
        if name == "x_delay": exp_x_delay(B, R, Rv)
        if name == "x_refnoise": exp_x_refnoise(B, R)
        if name == "x_planning": exp_x_planning(100 if mode == "quick" else 1000, T=5000 if mode == "quick" else 20000)
        tm[name] = time.time() - t0; log.info(f"{name} done in {tm[name]:.0f}s")
    return tm


if __name__ == "__main__":
    a = sys.argv[1:]; run(a[0] if a else "full", a[1:] or None)
