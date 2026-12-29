"""Reproduce the whole study.
  python run_all.py --mode quick   # ~5 min pipeline check (reduced replications/scenarios); outputs under results/quick_run/
  python run_all.py --mode full    # full study (~1 h on 4 CPU cores after data download); outputs under Target_Journal_Submission/
Options: --download (fetch public data first), --skip-build (reuse processed scenario bundles).
Seeds are fixed in config/default.yaml (seed 20261223) and were fixed before any monitoring result was seen."""
import argparse, os, subprocess, sys, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); SUB = os.path.dirname(HERE)

def sh(args, env):
    print(">>", " ".join(args), flush=True); t = time.time()
    subprocess.run([sys.executable] + args, cwd=HERE, env=env, check=True); return time.time() - t

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", choices=["quick", "full"], default="quick")
    ap.add_argument("--download", action="store_true"); ap.add_argument("--skip-build", action="store_true"); a = ap.parse_args()
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    if a.mode == "quick": env["AVOPV_OUTPUT_ROOT"] = os.path.join(SUB, "results", "quick_run")
    t = {}
    if a.download: t["download"] = sh(["scripts/download_data.py"], env)
    t["verify_checksums"] = sh(["scripts/download_data.py", "--verify-only"], env)
    sh(["-c", "import sys; sys.path.insert(0,'src'); from avopv.utils import detect_hardware, save_json, PATHS, ensure_dirs; ensure_dirs(); "
        "save_json(detect_hardware(), PATHS['results'] + '/hardware.json'); print(detect_hardware())"], env)
    if not a.skip_build:
        t["build_pls"] = sh(["scripts/build_scenarios.py", "--model", "pls"] + (["--sids", "S04", "S08", "S13", "S14"] if a.mode == "quick" else []), env)
        if a.mode == "full": t["build_hgb"] = sh(["scripts/build_scenarios.py", "--model", "hgb", "--sids", "S04", "S08", "S09", "S13"], env)
    q = ["--quick"] if a.mode == "quick" else []
    t["synthetic_design"] = sh(["experiments/exp_design_synthetic.py"] + q, env)
    t["synthetic_horizon"] = sh(["experiments/exp_horizon_synthetic.py"] + q, env)
    t["experiments"] = sh(["experiments/experiments.py", a.mode], env)
    t["review_experiments"] = sh(["experiments/review_additions.py", a.mode], env)   # exploratory, DEVIATIONS D10-D16
    # study 2: confirmatory replication (PREREGISTRATION_2.md); quick mode builds only the first calibration pair
    if not a.skip_build: t["build_replication"] = sh(["scripts/build_replication.py"] + q, env)
    t["replication"] = sh(["experiments/replication.py", a.mode], env)
    t["replication_stats"] = sh(["analysis/replication_stats.py"], env)
    # study 3 (PREREGISTRATION_3.md): non-KSSL sources and mango; quick mode builds the first soil pair and the mango calibration
    if not a.skip_build:
        t["build_replication3"] = sh(["scripts/build_replication3.py"] + q, env)
        if a.mode == "quick": t["build_replication3_mango"] = sh(["scripts/build_replication3.py", "--quick", "--mango"], env)
    t["replication3"] = sh(["experiments/replication3.py", a.mode], env)
    t["replication3_stats"] = sh(["analysis/replication3_stats.py"], env)
    # exploratory D21: multiplicity-corrected ISO 12099-type check on the study-3 streams (registered seeds)
    t["iso_corrected"] = sh(["experiments/iso_corrected.py", a.mode], env)
    t["iso_stats"] = sh(["analysis/iso_stats.py"], env)
    # exploratory D22-D25 (internal review round 1): detector threshold, gradual drift, tablet limit, analyses of stored results
    t["round1_additions"] = sh(["experiments/round1_additions.py", a.mode], env)
    t["round1_stats"] = sh(["analysis/round1_stats.py"], env)
    if a.mode == "full":
        t["leakage_audit"] = sh(["scripts/audit_leakage.py"], env)
        t["statistics"] = sh(["analysis/make_statistics.py"], env)
        t["figures"] = sh(["analysis/make_figures.py"], env)
    print(json.dumps(t, indent=1))

if __name__ == "__main__":
    main()
