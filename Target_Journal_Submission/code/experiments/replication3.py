"""Study 3 (PREREGISTRATION_3.md): units T01-T70; settings fixed by the pre-registration."""
import os, sys, glob, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from experiments import CFG, PATHS, log, _boundary_lambda
from avopv.data.scenarios import load_bundle
from avopv.evaluation.runner import run_methods
from avopv.evaluation.metrics import summarize_change, summarize_null

METHODS = ["AV-U-lab", "AV-A", "AV-A-lab", "B4-cusum", "B4-cusum-50k", "B8-bias-cusum", "B9-PR-CMEB", "B6-QT2-cusum", "B7-CTM", "B10-iso12099"]
VALID = ["AV-U-lab", "AV-A", "AV-A-lab", "B9-PR-CMEB"]
LONG = ["AV-U-lab", "B10-iso12099"]
CHRONO = ["AV-A", "AV-U-lab", "AV-U-lab-sys", "B4-cusum", "B4-cusum-50k", "B8-bias-cusum", "B9-PR-CMEB", "B10-iso12099", "B6-QT2-cusum", "B7-CTM"]
RAW = os.path.join(PATHS["results"], "raw"); PROC = os.path.join(PATHS["processed"], "replication3")


def bundles():
    return {os.path.basename(f)[:-4]: load_bundle(f) for f in sorted(glob.glob(os.path.join(PROC, "T*.npz")))}


def chrono(b, R, T=2000, methods=None, write_windows=True):
    """S6: mango in-domain pool in date order (random start, random order within a day) versus random order."""
    meta = pd.read_csv(os.path.join(PROC, "mango_indomain_meta.csv"), parse_dates=["date"]); n = len(meta)
    assert n == len(b["pools"]["indomain"]["y"])
    ok = meta.date.notna().to_numpy(); days = np.where(ok, meta.date.values.astype("datetime64[D]").astype("int64"), np.inf).astype(float)
    rng = np.random.default_rng(CFG["seed"] + 94242); vn = int(ok.sum()); W = min(T, vn)
    idx_c = np.empty((R, W), np.int64); idx_r = np.empty((R, W), np.int64)
    for r in range(R):
        order = np.lexsort((rng.random(n), days))[:vn]; s0 = rng.integers(0, vn - W + 1)
        idx_c[r] = order[s0:s0 + W]; idx_r[r] = rng.choice(order, W, replace=False)
    U = rng.random((R, W)); th = rng.random((R, W)); dfs = []
    # exploratory (D18): exceedance structure of each window, to separate windows with local violations of H0
    exw = b["pools"]["indomain"]["exceed"]
    win = pd.DataFrame([dict(order=o, rep=r, window_rate=float(exw[ix[r]].mean()), max_roll200=float(pd.Series(exw[ix[r]]).rolling(200).mean().max()))
                        for o, ix in (("chronological", idx_c), ("random", idx_r)) for r in range(R)])
    if write_windows: win.to_csv(os.path.join(PATHS["results"], "rep3_chrono_windows.csv"), index=False)
    for lab, idx in (("chronological", idx_c), ("random", idx_r)):
        d = run_methods(b, CFG, methods or CHRONO, R, CFG["budget"], W, 0, 0, stream_override=(idx, U, th)); d["order"] = lab; dfs.append(d)
    ex = b["pools"]["indomain"]["exceed"][np.lexsort((np.zeros(n), days))[:vn]]
    info = dict(n=n, n_dated=vn, n_days=int(len(np.unique(days[ok]))), rate=float(b["pools"]["indomain"]["exceed"].mean()),
                max_rolling200_rate=float(pd.Series(ex).rolling(200).mean().max()), first=str(meta.date.min())[:10], last=str(meta.date.max())[:10])
    return pd.concat(dfs), info


def run_chrono_only(mode="full"):
    B = bundles(); mango = next(b for u, b in B.items() if b["meta"]["part"] == "mango")
    dc, info = chrono(mango, 30 if mode == "quick" else 200); dc.to_csv(os.path.join(RAW, "rep3_chrono.csv.gz"), index=False, compression="gzip")
    summarize_null(dc, ("order", "method")).to_csv(os.path.join(PATHS["results"], "rep3_chrono_summary.csv"), index=False)
    pd.DataFrame([info]).to_csv(os.path.join(PATHS["results"], "rep3_chrono_pool.csv"), index=False)


def run(mode="full"):
    q = mode == "quick"
    R = 30 if q else CFG["replications"]["main"]; Rv = 30 if q else CFG["replications"]["validity"]; Rl = 10 if q else 200; Tl = 4000 if q else 20000
    B = bundles(); rows = []; dm, dv, dl = [], [], []
    for unit, b in B.items():
        i = int(unit[1:]); seed = CFG["seed"] + 90000 + 1000 * i; t0 = time.time(); p, tg = b["pools"], b["pools"]["target"]
        rows.append(dict(unit=unit, part=b["meta"]["part"], label=b["meta"]["label"], kind=b["meta"]["kind"], prop=b["meta"]["prop"], source=b["meta"]["source"],
                         target=b["meta"]["target"], season=b["meta"].get("season"), instrument=b["meta"].get("instrument"),
                         n_lv=b["n_lv"], lam=b["lambda"], n_cal=b["n_cal"], n_in=len(p["indomain"]["y"]), n_tgt=len(tg["y"]),
                         rate_val=float(p["validation"]["exceed"].mean()), rate_in=float(p["indomain"]["exceed"].mean()), rate_tgt=float(tg["exceed"].mean()),
                         bias_tgt_over_lam=float(np.mean(tg["err"]) / b["lambda"]), harmful=bool(tg["exceed"].mean() > CFG["p0"])))
        d = run_methods(b, CFG, METHODS, R, CFG["budget"], CFG["stream"]["pre_change"], CFG["stream"]["post_change"], seed); d["scenario"] = unit; dm.append(d)
        pin = p["indomain"]; rng = np.random.default_rng(seed + 77); T = CFG["stream"]["null_length"]
        lam = _boundary_lambda(pin["abs_err"], CFG["p0"])
        idx = rng.integers(0, len(pin["y"]), size=(Rv, T)); U = rng.random((Rv, T)); th = rng.random((Rv, T))
        d = run_methods(b, CFG, VALID, Rv, CFG["budget"], T, 0, 0, lam=lam, stream_override=(idx, U, th)); d["scenario"] = unit; dv.append(d)
        idx = rng.integers(0, len(pin["y"]), size=(Rl, Tl)); U = rng.random((Rl, Tl)); th = rng.random((Rl, Tl))
        d = run_methods(b, CFG, LONG, Rl, CFG["budget"], Tl, 0, 0, stream_override=(idx, U, th)); d["scenario"] = unit; dl.append(d)
        log.info(f"Study 3 {unit} done in {time.time() - t0:.0f}s")
    os.makedirs(RAW, exist_ok=True)
    pd.DataFrame(rows).to_csv(os.path.join(PATHS["results"], "rep3_units.csv"), index=False)
    dm = pd.concat(dm); dm.to_csv(os.path.join(RAW, "rep3_main.csv.gz"), index=False, compression="gzip")
    summarize_change(dm).to_csv(os.path.join(PATHS["results"], "rep3_main_summary.csv"), index=False)
    dv = pd.concat(dv); dv.to_csv(os.path.join(RAW, "rep3_validity.csv.gz"), index=False, compression="gzip")
    summarize_null(dv).to_csv(os.path.join(PATHS["results"], "rep3_validity_summary.csv"), index=False)
    dl = pd.concat(dl); dl.to_csv(os.path.join(RAW, "rep3_long.csv.gz"), index=False, compression="gzip")
    summarize_null(dl).to_csv(os.path.join(PATHS["results"], "rep3_long_summary.csv"), index=False)
    mango = next(b for u, b in B.items() if b["meta"]["part"] == "mango")
    dc, info = chrono(mango, 30 if q else 200); dc.to_csv(os.path.join(RAW, "rep3_chrono.csv.gz"), index=False, compression="gzip")
    summarize_null(dc, ("order", "method")).to_csv(os.path.join(PATHS["results"], "rep3_chrono_summary.csv"), index=False)
    pd.DataFrame([info]).to_csv(os.path.join(PATHS["results"], "rep3_chrono_pool.csv"), index=False)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "chrono": run_chrono_only(sys.argv[1])
    else: run(sys.argv[1] if len(sys.argv) > 1 else "full")
