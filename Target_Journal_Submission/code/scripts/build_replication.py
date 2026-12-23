"""Study 2 (PREREGISTRATION_2.md): build the 40 replication units R01-R40 listed in experiments/replication_units.csv.
One KSSL calibration per (spectra type, property) pair, shared by all its target libraries. Same split, preprocessing,
model, acceptance limit and proxy procedure as study 1."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd, yaml
from avopv.data.loaders import load_ossl, TARGETS2
from avopv.data.scenarios import _group_split, _year, fit_and_bundle, save_bundle
from avopv.utils import PATHS, ROOT, save_json

with open(os.path.join(ROOT, "config", "default.yaml")) as fh: CFG = yaml.safe_load(fh)
UNITS = pd.read_csv(os.path.join(ROOT, "experiments", "replication_units.csv"))
OUT = os.path.join(PATHS["processed"], "replication")
TRANSFORM = {"soc": "log1p", "n": "log1p"}


def kssl_column(kind, prop):
    lab = pd.read_parquet(os.path.join(PATHS["raw"], "ossl", "KSSL", "ossl_soillab_v1.3.parquet"))
    ids = pd.read_parquet(os.path.join(PATHS["raw"], "ossl", "KSSL", f"ossl_{kind}_v1.3.parquet"), columns=["id.layer_local_c"])["id.layer_local_c"]
    lab = lab[lab["id.layer_local_c"].isin(ids)]
    return max((lab[c].notna().sum(), c) for c in TARGETS2[prop] if c in lab.columns)[1]


def build_pair(pi, kind, prop, rows, log=print):
    cfg = CFG; rng = np.random.default_rng(cfg["seed"] + 500 + pi)
    kcol = kssl_column(kind, prop); ks = load_ossl("KSSL", kind, prop, col=kcol)
    if kind == "visnir":
        yr = _year(ks["meta"]); opt = ks["meta"]["scan.visnir.method.optics_any_txt"].to_numpy()
        indom = (opt == "muglight") & (yr >= 2010) & (yr <= 2012)
    else:
        indom = np.ones(len(ks["y"]), bool)
    cal, val, pool = _group_split(ks["groups"], cfg["kssl"]["split"], rng)
    cal &= indom; val &= indom; pool &= indom
    if kind == "mir" and cal.sum() > cfg["kssl"]["mir_max_calibration"]:
        ug = np.unique(ks["groups"][cal]); rng.shuffle(ug); keep = set(); n = 0
        cnt = pd.Series(ks["groups"][cal]).value_counts()
        for g in ug:
            if n >= cfg["kssl"]["mir_max_calibration"]: break
            keep.add(g); n += cnt[g]
        cal &= np.isin(ks["groups"], list(keep))
    cal_layers = set(ks["meta"]["id.layer_local_c"][cal])
    pools = {"indomain": (ks["X"][pool], ks["y"][pool])}; tinfo = {}
    for _, r in rows.iterrows():
        td = load_ossl(r.target, kind, prop, col=r.col)
        m = ~td["meta"]["id.layer_local_c"].isin(cal_layers).to_numpy()
        Xt, yt = td["X"][m], td["y"][m]
        if len(yt) > cfg["kssl"]["target_pool_max"]:
            ii = np.sort(rng.choice(len(yt), cfg["kssl"]["target_pool_max"], replace=False)); Xt, yt = Xt[ii], yt[ii]
        pools[f"target_{r.unit}"] = (Xt, yt); tinfo[r.unit] = dict(target=r.target, col=r.col, n=int(len(yt)))
    t0 = time.time()
    out = fit_and_bundle(ks["X"][cal], ks["y"][cal], ks["groups"][cal], ks["X"][val], ks["y"][val], pools, TRANSFORM.get(prop, "none"), cfg, seed=cfg["seed"])
    log(f"pair {kind}/{prop} ({kcol}): nLV={out['n_lv']} lambda={out['lambda']:.4g} n_cal={out['n_cal']} fit {time.time() - t0:.0f}s")
    for _, r in rows.iterrows():
        b = {"lambda": out["lambda"], "n_lv": out["n_lv"], "n_cal": out["n_cal"], "oof_exceed_rate": out["oof_exceed_rate"], "rmse_cal_oof": out["rmse_cal_oof"],
             "pools": {"validation": out["pools"]["validation"], "indomain": out["pools"]["indomain"], "target": out["pools"][f"target_{r.unit}"]},
             "meta": {"unit": r.unit, "kind": kind, "prop": prop, "kssl_col": kcol, **tinfo[r.unit],
                      "label": f"KSSL {kind.upper().replace('VISNIR', 'vis-NIR')} -> {r.target} ({prop})"}}
        save_bundle(b, os.path.join(OUT, f"{r.unit}.npz"))
        log(f"  {r.unit} {r.target}: n={tinfo[r.unit]['n']} target exceed={b['pools']['target']['exceed'].mean():.3f}")


def main():
    pairs = sorted(set(zip(UNITS.kind, UNITS.prop)))
    for pi, (kind, prop) in enumerate(pairs):
        if "--quick" in sys.argv and pi > 0: break
        build_pair(pi, kind, prop, UNITS[(UNITS.kind == kind) & (UNITS.prop == prop)])


if __name__ == "__main__":
    main()
