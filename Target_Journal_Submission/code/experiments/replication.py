"""Study 2 (PREREGISTRATION_2.md): confirmatory replication on units R01-R40. Settings are fixed by the pre-registration."""
import os, sys, glob, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from experiments import CFG, PATHS, log, _boundary_lambda
from avopv.data.scenarios import load_bundle
from avopv.evaluation.runner import run_methods
from avopv.evaluation.metrics import summarize_change, summarize_null

METHODS = ["AV-U-lab", "AV-A", "AV-U", "AV-A-lab", "B4-cusum", "B4-cusum-50k", "B8-bias-cusum", "B9-PR-CMEB", "B6-QT2-cusum", "B7-CTM"]
VALID = ["AV-U-lab", "AV-A", "AV-U", "AV-A-lab", "B9-PR-CMEB"]
RAW = os.path.join(PATHS["results"], "raw")


def bundles():
    return {os.path.basename(f)[:-4]: load_bundle(f) for f in sorted(glob.glob(os.path.join(PATHS["processed"], "replication", "R*.npz")))}


def run(mode="full"):
    R = 30 if mode == "quick" else CFG["replications"]["main"]; Rv = 30 if mode == "quick" else CFG["replications"]["validity"]
    B = bundles(); rows = []; dm, dv = [], []
    for unit, b in B.items():
        i = int(unit[1:]); seed = CFG["seed"] + 70000 + 1000 * i; t0 = time.time()
        p, tg = b["pools"], b["pools"]["target"]
        rows.append(dict(unit=unit, label=b["meta"]["label"], kind=b["meta"]["kind"], prop=b["meta"]["prop"], target=b["meta"]["target"],
                         n_lv=b["n_lv"], lam=b["lambda"], n_cal=b["n_cal"], n_in=len(p["indomain"]["y"]), n_tgt=len(tg["y"]),
                         rate_val=float(p["validation"]["exceed"].mean()), rate_in=float(p["indomain"]["exceed"].mean()), rate_tgt=float(tg["exceed"].mean()),
                         bias_tgt_over_lam=float(np.mean(tg["err"]) / b["lambda"]), harmful=bool(tg["exceed"].mean() > CFG["p0"])))
        d = run_methods(b, CFG, METHODS, R, CFG["budget"], CFG["stream"]["pre_change"], CFG["stream"]["post_change"], seed)
        d["scenario"] = unit; dm.append(d)
        pin = p["indomain"]; rng = np.random.default_rng(seed + 77); T = CFG["stream"]["null_length"]
        lam = _boundary_lambda(pin["abs_err"], CFG["p0"])
        idx = rng.integers(0, len(pin["y"]), size=(Rv, T)); U = rng.random((Rv, T)); th = rng.random((Rv, T))
        d = run_methods(b, CFG, VALID, Rv, CFG["budget"], T, 0, 0, lam=lam, stream_override=(idx, U, th)); d["scenario"] = unit; dv.append(d)
        log.info(f"Study 2 {unit} done in {time.time() - t0:.0f}s")
    os.makedirs(RAW, exist_ok=True)
    pd.DataFrame(rows).to_csv(os.path.join(PATHS["results"], "rep_units.csv"), index=False)
    dm = pd.concat(dm); dm.to_csv(os.path.join(RAW, "rep_main.csv.gz"), index=False, compression="gzip")
    summarize_change(dm).to_csv(os.path.join(PATHS["results"], "rep_main_summary.csv"), index=False)
    dv = pd.concat(dv); dv.to_csv(os.path.join(RAW, "rep_validity.csv.gz"), index=False, compression="gzip")
    summarize_null(dv).to_csv(os.path.join(PATHS["results"], "rep_validity_summary.csv"), index=False)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "full")
