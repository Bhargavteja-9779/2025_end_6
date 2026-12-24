"""Exploratory D21: a multiplicity-corrected ISO 12099-type routine check (B10-spend) on the study-3 units.
Streams are regenerated with exactly the seeds of replication3.run (checked: AV-U-lab and B10 reproduce the stored results).
Outputs: results/iso_main_summary.csv, iso_long_summary.csv, iso_chrono_summary.csv, iso_check.json."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from experiments import CFG, PATHS, log
from replication3 import bundles, chrono
from avopv.evaluation.runner import run_methods
from avopv.evaluation.metrics import summarize_change, summarize_null

M_MAIN = ["AV-U-lab", "B10-iso12099", "B10-iso-spend"]; M_LONG = ["AV-U-lab", "B10-iso12099", "B10-iso-spend", "B10-iso-spend-bias", "B10-iso-spend-sep"]


def run(mode="full"):
    q = mode == "quick"
    R = 30 if q else CFG["replications"]["main"]; Rv = 30 if q else CFG["replications"]["validity"]; Rl = 10 if q else 200; Tl = 4000 if q else 20000
    B = bundles(); dm, dl = [], []
    for unit, b in B.items():
        i = int(unit[1:]); seed = CFG["seed"] + 90000 + 1000 * i; t0 = time.time(); pin = b["pools"]["indomain"]
        d = run_methods(b, CFG, M_MAIN, R, CFG["budget"], CFG["stream"]["pre_change"], CFG["stream"]["post_change"], seed); d["scenario"] = unit; dm.append(d)
        rng = np.random.default_rng(seed + 77); T = CFG["stream"]["null_length"]
        rng.integers(0, len(pin["y"]), size=(Rv, T)); rng.random((Rv, T)); rng.random((Rv, T))   # validity streams of replication3.run (not used here)
        idx = rng.integers(0, len(pin["y"]), size=(Rl, Tl)); U = rng.random((Rl, Tl)); th = rng.random((Rl, Tl))
        d = run_methods(b, CFG, M_LONG, Rl, CFG["budget"], Tl, 0, 0, stream_override=(idx, U, th)); d["scenario"] = unit; dl.append(d)
        log.info(f"D21 {unit} done in {time.time() - t0:.0f}s")
    R_ = PATHS["results"]
    sm = summarize_change(pd.concat(dm)); sm.to_csv(os.path.join(R_, "iso_main_summary.csv"), index=False)
    sl = summarize_null(pd.concat(dl)); sl.to_csv(os.path.join(R_, "iso_long_summary.csv"), index=False)
    mango = next(b for u, b in B.items() if b["meta"]["part"] == "mango")
    dc, _ = chrono(mango, 30 if q else 200, methods=["AV-U-lab", "B10-iso12099", "B10-iso-spend"], write_windows=False)
    sc = summarize_null(dc, ("order", "method")); sc.to_csv(os.path.join(R_, "iso_chrono_summary.csv"), index=False)
    # ideal conditions: normal errors with exactly the validation bias and SEP (fixed seed; 4 x 1,000 streams of 20,000)
    from avopv.monitoring import baselines as bl
    rg = np.random.default_rng(CFG["seed"] + 95000); ideal = {}
    for sp in (False, True):
        k = 0; n = 0
        for _ in range(1 if q else 4):
            e = rg.normal(0, 1, (250 if q else 1000, Tl)); u = rg.random(e.shape)
            k += int((bl.run_iso_check(e, u, CFG["budget"], 1.0, 10 ** 6, spend=sp)["alarm"] >= 0).sum()); n += len(e)
        ideal["B10-iso-spend" if sp else "B10-iso12099"] = dict(alarms=k, n=n, T=Tl)
    # in-domain shift relative to validation, per in-domain pool (one per calibration)
    from scipy.stats import kurtosis
    rows = []
    for unit, b in B.items():
        v = b["pools"]["validation"]["err"]; e = b["pools"]["indomain"]["err"]; sv = float(np.std(v, ddof=1))
        rows.append(dict(unit=unit, part=b["meta"]["part"], bias_z20=float(np.mean(e) / (sv / np.sqrt(20))), sep_ratio=float(np.std(e, ddof=1) / sv),
                         kurtosis=float(kurtosis(e)), exceed_in=float(b["pools"]["indomain"]["exceed"].mean())))
    pd.DataFrame(rows).to_csv(os.path.join(R_, "iso_indomain_shift.csv"), index=False)
    # reproduction check against the stored pre-registered results (full mode only)
    chk = {"ideal": ideal}
    if not q:
        old_m = pd.read_csv(os.path.join(R_, "rep3_main_summary.csv")); old_l = pd.read_csv(os.path.join(R_, "rep3_long_summary.csv"))
        old_c = pd.read_csv(os.path.join(R_, "rep3_chrono_summary.csv"))
        for name, new, old, keys, col in (("main", sm, old_m, ["scenario", "method"], "rmd"), ("long", sl, old_l, ["scenario", "method"], "fa"),
                                          ("chrono", sc, old_c, ["order", "method"], "fa")):
            mm = new.merge(old, on=keys, suffixes=("", "_old")); chk[name] = dict(n=int(len(mm)), max_abs_diff=float((mm[col] - mm[col + "_old"]).abs().max()))
    json.dump(chk, open(os.path.join(R_, "iso_check.json"), "w"), indent=1); print(chk)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "full")
