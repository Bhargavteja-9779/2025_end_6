"""Build all scenario bundles (calibration fitting + diagnostics). Usage: python scripts/build_scenarios.py [--model pls|hgb] [--sids S01 S13]"""
import argparse, os, sys, yaml
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from avopv.data.scenarios import build_all
from avopv.utils import get_logger, ROOT
ap = argparse.ArgumentParser(); ap.add_argument("--model", default="pls"); ap.add_argument("--sids", nargs="*"); a = ap.parse_args()
cfg = yaml.safe_load(open(os.path.join(ROOT, "config", "default.yaml")))
log = get_logger("build_scenarios", f"build_scenarios_{a.model}.log")
build_all(cfg, a.sids, a.model, log=log.info)
