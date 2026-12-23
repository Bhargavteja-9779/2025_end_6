"""Leakage audit for every scenario: (1) the deterministic split reproduces the stored monitoring pools exactly;
(2) no site (group) is shared between calibration, validation, in-domain and KSSL-target pools;
(3) no near-duplicate spectrum of a calibration sample appears in the target pool (cross-library duplicates);
(4) only calibration-domain data enter model fitting, the acceptance limit and the proxy (checked by construction:
fit_and_bundle receives no target data before prediction). Writes results/leakage_audit.csv and .json."""
import os, sys, json, yaml
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd
from sklearn.neighbors import NearestNeighbors
from avopv.data.scenarios import SCENARIOS, ossl_split, load_bundle
from avopv.preprocessing.spectra import preprocess
from avopv.utils import ROOT, PATHS, save_json

with open(os.path.join(ROOT, "config", "default.yaml")) as f: cfg = yaml.safe_load(f)
P = lambda X: preprocess(X, cfg["pls"]["sg_window"], cfg["pls"]["sg_order"])
rows = []
for sid, s in SCENARIOS.items():
    if s["kind"] not in ("visnir", "mir"): continue
    sp = ossl_split(sid, cfg); ks = sp["ks"]; g = ks["groups"]
    b = load_bundle(os.path.join(PATHS["processed"], "pls", f"{sid}_{s['prop']}.npz"))
    same_target = len(sp["yt"]) == len(b["pools"]["target"]["y"]) and np.allclose(sp["yt"], b["pools"]["target"]["y"])
    same_indom = np.allclose(ks["y"][sp["pool"]], b["pools"]["indomain"]["y"])
    sets = {k: set(g[sp[k]]) for k in ("cal", "val", "pool")}
    r = dict(scenario=sid, label=s["label"], reproduces_stored_pools=bool(same_target and same_indom), n_cal=int(sp["cal"].sum()),
             n_val=int(sp["val"].sum()), n_indomain=int(sp["pool"].sum()), n_target=len(sp["yt"]),
             sites_cal=len(sets["cal"]), sites_val=len(sets["val"]), sites_indomain=len(sets["pool"]),
             overlap_cal_val=len(sets["cal"] & sets["val"]), overlap_cal_indomain=len(sets["cal"] & sets["pool"]),
             overlap_val_indomain=len(sets["val"] & sets["pool"]))
    if sp["tds"] == "KSSL":
        tg = set(sp["tmeta"]["group"]) if "group" in sp["tmeta"] else set()
        r["overlap_cal_target_sites"] = len(sets["cal"] & tg); r["overlap_val_target_sites"] = len(sets["val"] & tg)
    # near-duplicate spectra: target -> calibration nearest-neighbour distance versus validation -> calibration
    Xc = P(ks["X"][sp["cal"]]); Xv = P(ks["X"][sp["val"]]); Xt = P(sp["Xt"])
    nn = NearestNeighbors(n_neighbors=1).fit(Xc)
    dv, iv = nn.kneighbors(Xv[: min(3000, len(Xv))]); dt, it = nn.kneighbors(Xt)
    thr = float(np.quantile(dv[:, 0], 0.001))
    yc = ks["y"][sp["cal"]]
    close = dt[:, 0] < thr
    ymatch = np.abs(sp["yt"] - yc[it[:, 0]]) <= 0.01 * np.maximum(np.abs(sp["yt"]), 1e-9)
    r.update(nn_threshold_val_q001=thr, nn_dist_target_median=float(np.median(dt)), nn_dist_val_median=float(np.median(dv)),
             n_target_below_threshold=int(close.sum()), n_target_near_dup_same_y=int((close & ymatch).sum()),
             frac_target_near_dup_same_y=float((close & ymatch).mean()))
    rows.append(r); print(r, flush=True)
df = pd.DataFrame(rows); df.to_csv(os.path.join(PATHS["results"], "leakage_audit.csv"), index=False)
save_json(rows, os.path.join(PATHS["results"], "leakage_audit.json"))
