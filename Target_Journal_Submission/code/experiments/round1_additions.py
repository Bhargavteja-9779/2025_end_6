"""Exploratory analyses added in internal review round 1 (DEVIATIONS.md D22-D24; D25 is in analysis/round1_stats.py).
Specified after all pre-registered results were known and before these runs; seeds fixed in DEVIATIONS.md.
D22  e-CUSUM detector with threshold A = 50,000 (ARL0 >= 50,000 samples) versus the 1/alpha threshold:
     (a) boundary null over 20,000 samples (Exp-H streams, identical seeds); (b) Exp-R long pre-period (identical seeds).
D23  gradual drift: 500 in-domain samples, then 2,000 samples whose probability of coming from the target pool rises
     linearly to 1; harmful units of studies 1-3.
D24  tablets (S13) with an illustrative analytical limit, 5 % of the mean validation reference value.
Outputs: results/r1_detector_boundary.csv, r1_detector_longpre.csv, r1_ramp_summary.csv, r1_tablet_limit.csv, r1_check.json."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from experiments import CFG, PATHS, log, bundles, unit, _boundary_lambda, SCENARIOS, MAIN
import replication, replication3
from avopv.evaluation.runner import run_methods
from avopv.evaluation.metrics import summarize_change

R_ = PATHS["results"]; DET = ["AV-A-det", "AV-U-det", "AV-A-det50k", "AV-U-det50k"]


def d22(B, R, T=20000):
    p0 = CFG["p0"]; rows = []; chk = {}
    sel = [k for k in B if SCENARIOS[k[0]]["kind"] in ("visnir", "mir", "tablets")]
    for i, key in enumerate(sel):                        # identical generator calls to experiments.exp_long_horizon
        b = B[key]; pin = b["pools"]["indomain"]; n = len(pin["y"]); rng = np.random.default_rng(CFG["seed"] + 991 + i)
        idx = rng.integers(0, n, size=(R, T)); U = rng.random((R, T)); th = rng.random((R, T))
        d = run_methods(b, CFG, ["AV-A"] + DET, R, CFG["budget"], T, 0, 0, lam=_boundary_lambda(pin["abs_err"], p0), stream_override=(idx, U, th))
        for m, g in d.groupby("method"):
            for h in (2000, 5000, 10000, 20000):
                rows.append(dict(scenario=unit(*key), method=m, horizon=h, fa=float(((g.alarm >= 0) & (g.alarm < h)).mean()), n=len(g)))
        log.info(f"D22a {unit(*key)}")
    da = pd.DataFrame(rows); da.to_csv(os.path.join(R_, "r1_detector_boundary.csv"), index=False)
    old = pd.read_csv(os.path.join(R_, "exp_long_horizon_summary.csv")); old = old[(old.method == "AV-A") & (old.null == "boundary_T20000")]
    mm = da[da.method == "AV-A"].merge(old, on=["scenario", "method", "horizon"], suffixes=("", "_old"))
    chk["boundary_AV-A"] = dict(n=int(len(mm)), max_abs_diff=float((mm.fa - mm.fa_old).abs().max()))
    harm = [k for k, b in B.items() if b["pools"]["target"]["exceed"].mean() > p0 and SCENARIOS[k[0]]["kind"] != "corn"]
    dfs = []
    for i, k in enumerate(harm):                         # identical seeds to Exp-R (v)
        d = run_methods(B[k], CFG, ["AV-A", "B4-cusum-50k"] + DET, R, CFG["budget"], 5000, 1500, CFG["seed"] + 1000 * i)
        d["scenario"] = unit(*k); dfs.append(d)
    s = summarize_change(pd.concat(dfs)); s.to_csv(os.path.join(R_, "r1_detector_longpre.csv"), index=False)
    old = pd.read_csv(os.path.join(R_, "exp_robustness_longpre.csv"))
    mm = s.merge(old, on=["scenario", "method"], suffixes=("", "_old"))
    chk["longpre"] = dict(n=int(len(mm)), methods=sorted(mm.method.unique()), max_abs_diff=float((mm.rmd - mm.rmd_old).abs().max()))
    return chk


def ramp_streams(n_in, n_tgt, R, pre, post, seed):
    """500 in-domain samples, then `post` samples; sample pre+j (j = 1..post) is a target sample with probability j/post."""
    rng = np.random.default_rng(seed); T = pre + post; idx = np.empty((R, T), np.int64); f = np.arange(1, post + 1) / post
    for r in range(R):
        a = rng.choice(n_in, T, replace=n_in < T); t = n_in + rng.choice(n_tgt, post, replace=n_tgt < post)
        mix = rng.random(post) < f; idx[r, :pre] = a[:pre]; idx[r, pre:] = np.where(mix, t, a[pre:])
    return idx, rng.random((R, T)), rng.random((R, T))


RAMP = ["AV-U-lab", "AV-A", "B4-cusum-50k", "B9-PR-CMEB"]


def d23(R, pre=500, post=2000):
    studies = {1: {unit(*k): b for k, b in bundles().items()}, 2: replication.bundles(), 3: replication3.bundles()}
    dfs = []
    for s, BB in studies.items():
        for i, u in enumerate(sorted(BB)):
            b = BB[u]; P = b["pools"]
            if not P["target"]["exceed"].mean() > CFG["p0"]: continue
            ov = ramp_streams(len(P["indomain"]["y"]), len(P["target"]["y"]), R, pre, post, CFG["seed"] + 200000 + 10000 * s + i)
            d = run_methods(b, CFG, RAMP, R, CFG["budget"], pre, post, 0, stream_override=ov)
            d["scenario"] = u; d["study"] = s; dfs.append(d)
        log.info(f"D23 study {s} done")
    df = pd.concat(dfs); df.to_csv(os.path.join(R_, "raw", "r1_ramp.csv.gz"), index=False, compression="gzip")
    sm = summarize_change(df, ("study", "scenario", "method")); sm.to_csv(os.path.join(R_, "r1_ramp_summary.csv"), index=False)


def d24(B, R):
    keys = list(B); k = ("S13", "api"); i = keys.index(k); b = B[k]; P = b["pools"]
    lam = 0.05 * float(np.mean(P["validation"]["y"]))
    d = run_methods(b, CFG, ["AV-A", "AV-U", "AV-U-lab", "B4-cusum", "B4-cusum-50k", "B9-PR-CMEB"], R, CFG["budget"],
                    CFG["stream"]["pre_change"], CFG["stream"]["post_change"], CFG["seed"] + 1000 * i, lam=lam)   # Exp-M seed of S13
    d["scenario"] = "S13"; s = summarize_change(d); s["alarm_any"] = s.fa_pre + (1 - s.fa_pre) * s.power.fillna(0)
    s["lam"] = lam; s["lam_prereg"] = b["lambda"]; s["mean_ref_val"] = float(np.mean(P["validation"]["y"]))
    s["rate_in"] = float(np.mean(P["indomain"]["abs_err"] > lam)); s["rate_tgt"] = float(np.mean(P["target"]["abs_err"] > lam))
    s.to_csv(os.path.join(R_, "r1_tablet_limit.csv"), index=False)


def run(mode="full"):
    q = mode == "quick"; R = CFG["replications"]["quick"] if q else CFG["replications"]["main"]; B = bundles(); tm = {}
    t0 = time.time(); chk = d22(B, R, 4000 if q else 20000); tm["d22"] = time.time() - t0
    t0 = time.time(); d23(R); tm["d23"] = time.time() - t0
    t0 = time.time(); d24(B, R); tm["d24"] = time.time() - t0
    chk["timings_s"] = tm; json.dump(chk, open(os.path.join(R_, "r1_check.json"), "w"), indent=1); print(json.dumps(chk, indent=1))


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "full")
