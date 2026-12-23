"""Study 3 (PREREGISTRATION_3.md): build units T01-T70 listed in experiments/replication3_units.csv.
Part A: LUCAS vis-NIR and ICRAF-ISRIC MIR source calibrations. Part B: mango dry matter, seasons 2015-2017 -> later seasons."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd, yaml
from avopv.data.loaders import load_ossl, load_mango
from avopv.data.scenarios import _group_split, fit_and_bundle, save_bundle
from avopv.utils import PATHS, ROOT

with open(os.path.join(ROOT, "config", "default.yaml")) as fh: CFG = yaml.safe_load(fh)
UNITS = pd.read_csv(os.path.join(ROOT, "experiments", "replication3_units.csv"))
OUT = os.path.join(PATHS["processed"], "replication3")
TRANSFORM = {"soc": "log1p", "n": "log1p"}; CAP = 12000


def cap_groups(mask, groups, rng, cap=CAP):
    if mask.sum() <= cap: return mask
    ug = np.unique(groups[mask]); rng.shuffle(ug); cnt = pd.Series(groups[mask]).value_counts(); keep = []; n = 0
    for g in ug:
        if n >= cap: break
        keep.append(g); n += cnt[g]
    return mask & np.isin(groups, keep)


def cap_pool(X, y, rng, extra=None):
    if len(y) <= CFG["kssl"]["target_pool_max"]: return X, y, extra
    ii = np.sort(rng.choice(len(y), CFG["kssl"]["target_pool_max"], replace=False))
    return X[ii], y[ii], (extra.iloc[ii].reset_index(drop=True) if extra is not None else None)


def save_units(out, rows, pools_info, kind, prop, src, log):
    for _, r in rows.iterrows():
        b = {"lambda": out["lambda"], "n_lv": out["n_lv"], "n_cal": out["n_cal"], "oof_exceed_rate": out["oof_exceed_rate"], "rmse_cal_oof": out["rmse_cal_oof"],
             "pools": {"validation": out["pools"]["validation"], "indomain": out["pools"]["indomain"], "target": out["pools"][f"target_{r.unit}"]},
             "meta": {"unit": r.unit, "part": r.part, "kind": kind, "prop": prop, "source": src, **pools_info[r.unit],
                      "label": f"{src} -> {pools_info[r.unit]['target']} ({prop})"}}
        save_bundle(b, os.path.join(OUT, f"{r.unit}.npz"))
        log(f"  {r.unit} {pools_info[r.unit]['target']}: n={pools_info[r.unit]['n']} target exceed={b['pools']['target']['exceed'].mean():.3f}")


def build_soil(pi, kind, src, prop, rows, log=print):
    rng = np.random.default_rng(CFG["seed"] + 900 + pi)
    sd = load_ossl(src, kind, prop, col=rows.source_col.iloc[0], coord_groups=True)
    cal, val, pool = _group_split(sd["groups"], CFG["kssl"]["split"], rng); cal = cap_groups(cal, sd["groups"], rng)
    cal_layers = set(sd["meta"]["id.layer_local_c"][cal]); pools = {"indomain": (sd["X"][pool], sd["y"][pool])}; info = {}
    for _, r in rows.iterrows():
        td = load_ossl(r.target, kind, prop, col=r.col)
        m = ~td["meta"]["id.layer_local_c"].isin(cal_layers).to_numpy()
        Xt, yt, _ = cap_pool(td["X"][m], td["y"][m], rng)
        pools[f"target_{r.unit}"] = (Xt, yt); info[r.unit] = dict(target=r.target, col=r.col, n=int(len(yt)))
    t0 = time.time()
    out = fit_and_bundle(sd["X"][cal], sd["y"][cal], sd["groups"][cal], sd["X"][val], sd["y"][val], pools, TRANSFORM.get(prop, "none"), CFG, seed=CFG["seed"])
    log(f"pair {src} {kind}/{prop}: nLV={out['n_lv']} lambda={out['lambda']:.4g} n_cal={out['n_cal']} fit {time.time() - t0:.0f}s")
    save_units(out, rows, info, kind, prop, src, log)


def build_mango(rows, log=print):
    rng = np.random.default_rng(CFG["seed"] + 950); md = load_mango(); meta = md["meta"]
    early = (meta.season <= 2017).to_numpy(); g = md["groups"]
    cal, val, pool = _group_split(np.where(early, g, "__late__"), CFG["kssl"]["split"], rng)
    cal &= early; val &= early; pool &= early; cal = cap_groups(cal, g, rng)
    pools = {"indomain": (md["X"][pool], md["y"][pool])}; info = {}
    for _, r in rows.iterrows():
        m = ((meta.season == r.season) & (meta.instrument == r.instrument)).to_numpy()
        Xt, yt, _ = cap_pool(md["X"][m], md["y"][m], rng)
        pools[f"target_{r.unit}"] = (Xt, yt); info[r.unit] = dict(target=f"season {int(r.season)}, instrument {int(r.instrument)}", col="dry_matter", n=int(len(yt)),
                                                             season=int(r.season), instrument=int(r.instrument))
    t0 = time.time()
    out = fit_and_bundle(md["X"][cal], md["y"][cal], g[cal], md["X"][val], md["y"][val], pools, "none", CFG, seed=CFG["seed"])
    log(f"mango: nLV={out['n_lv']} lambda={out['lambda']:.4g} n_cal={out['n_cal']} fit {time.time() - t0:.0f}s")
    save_units(out, rows, info, "vnir_f750", "dm", "Mango 2015-2017", log)
    # in-domain pool order for the real-time-order analysis (S6)
    pm = meta[pool].reset_index(drop=True)[["date", "season", "instrument", "population"]]; pm.to_csv(os.path.join(OUT, "mango_indomain_meta.csv"), index=False)


def main():
    os.makedirs(OUT, exist_ok=True); soil = UNITS[UNITS.part == "soil"]
    pairs = list(dict.fromkeys(zip(soil.kind, soil.source, soil.prop)))
    quick = "--quick" in sys.argv
    if not quick or "--mango" not in sys.argv:
        for pi, (kind, src, prop) in enumerate(pairs):
            if quick and pi > 0: break
            build_soil(pi, kind, src, prop, soil[(soil.kind == kind) & (soil.source == src) & (soil.prop == prop)])
    if not quick or "--mango" in sys.argv: build_mango(UNITS[UNITS.part == "mango"])


if __name__ == "__main__":
    main()
