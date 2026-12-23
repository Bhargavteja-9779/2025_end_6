"""Scenario construction: leakage-free grouped splits, calibration fitting, acceptance limit, proxy fitting on
calibration-domain data only, and per-sample monitoring bundles (|error|, proxy, diagnostics) for each pool."""
import os, json
import numpy as np, pandas as pd
from .loaders import load_ossl, load_corn, load_tablets
from ..preprocessing.spectra import preprocess
from ..models.calibration import PLSCalibration, HGBCalibration
from ..models.proxy import ExceedanceProxy, features
from ..utils import PATHS, save_json

SCENARIOS = {
    "S01": dict(kind="visnir", prop="soc", transform="log1p", target=("KSSL", "temporal"), label="KSSL muglight 2010-12 -> KSSL muglight 2014-15"),
    "S02": dict(kind="visnir", prop="soc", transform="log1p", target=("KSSL", "contact"), label="KSSL muglight -> KSSL contact probe"),
    "S03": dict(kind="visnir", prop="soc", transform="log1p", target=("LUCAS", None), label="KSSL -> LUCAS (SOC)"),
    "S04": dict(kind="visnir", prop="clay", transform="none", target=("ICRAF_ISRIC", None), label="KSSL -> ICRAF-ISRIC (clay)"),
    "S05": dict(kind="visnir", prop="clay", transform="none", target=("BESB", None), label="KSSL -> BESB (clay)"),
    "S06": dict(kind="visnir", prop="clay", transform="none", target=("Geocradle", None), label="KSSL -> Geocradle (clay)"),
    "S07": dict(kind="visnir", prop="ph", transform="none", target=("LUCAS", None), label="KSSL -> LUCAS (pH)"),
    "S08": dict(kind="mir", prop="soc", transform="log1p", target=("NEON", "WCRC"), label="KSSL MIR -> NEON soils scanned at WCRC (SOC)"),
    "S09": dict(kind="mir", prop="clay", transform="none", target=("ICRAF_ISRIC", None), label="KSSL MIR -> ICRAF-ISRIC (clay)"),
    "S10": dict(kind="mir", prop="clay", transform="none", target=("AFSIS1", None), label="KSSL MIR -> AfSIS-1 (clay)"),
    "S11": dict(kind="mir", prop="ph", transform="none", target=("AFSIS1", None), label="KSSL MIR -> AfSIS-1 (pH)"),
    "S12": dict(kind="mir", prop="clay", transform="none", target=("CAF", None), label="KSSL MIR -> CAF (clay)"),
    "S13": dict(kind="tablets", prop="api", transform="none", label="Tablets instrument 1 -> instrument 2 (API)"),
    "S14": dict(kind="corn", prop="multi", transform="none", target="mp6", label="Corn m5 -> mp6 (4 properties)"),
    "S15": dict(kind="corn", prop="multi", transform="none", target="mp5", label="Corn m5 -> mp5 (4 properties)"),
}


def _group_split(groups, fracs, rng):
    ug = np.unique(groups); rng.shuffle(ug)
    n1 = int(round(fracs[0] * len(ug))); n2 = int(round((fracs[0] + fracs[1]) * len(ug)))
    sets = [set(ug[:n1]), set(ug[n1:n2]), set(ug[n2:])]
    return [np.array([g in s for g in groups]) for s in sets]


def _year(meta):
    c = "scan.visnir.date.begin_iso.8601_yyyy.mm.dd"
    return pd.to_datetime(meta[c], errors="coerce").dt.year.to_numpy() if c in meta else np.full(len(meta), np.nan)


def _bundle(model, proxy, X, y, lam):
    yhat = model.predict(X); diag = model.diagnostics(X); F = features(diag, yhat)
    err = yhat - y
    return {"y": y, "yhat": yhat, "err": err, "abs_err": np.abs(err), "exceed": (np.abs(err) > lam).astype(np.int8),
            "t2": diag[:, 0], "q": diag[:, 1], "spread": diag[:, 2], "g": proxy.predict(F), "F": F}


def fit_and_bundle(Xc, yc, gc, Xv, yv, pools, transform, cfg, model="pls", proxy_subsets=("all", "t2", "q", "spread", "t2q"), seed=0):
    """Fit calibration on (Xc,yc), set lambda on validation, fit proxies on out-of-group calibration residuals,
    and compute per-sample bundles for validation and every pool."""
    P = lambda X: preprocess(X, cfg["pls"]["sg_window"], cfg["pls"]["sg_order"])
    Xc, Xv = P(Xc), P(Xv)
    if model == "pls":
        m = PLSCalibration(cfg["pls"]["max_lv"], cfg["pls"]["cv_folds"], transform, cfg["pls"]["n_bags"], seed).fit(Xc, yc, gc)
    else:
        m = HGBCalibration(transform=transform, seed=seed).fit(Xc, yc, gc)
    yv_hat = m.predict(Xv)
    lam = float(np.quantile(np.abs(yv_hat - yv), cfg["lambda_quantile"]))
    F_oof = features(m.oof_diag_, m.oof_); ex_oof = np.abs(m.oof_ - yc) > lam
    proxies = {s: ExceedanceProxy(s).fit(F_oof, ex_oof) for s in proxy_subsets}
    out = {"lambda": lam, "n_lv": int(m.n_lv_), "n_cal": int(len(yc)), "oof_exceed_rate": float(ex_oof.mean()),
           "rmse_cal_oof": float(np.sqrt(np.mean((m.oof_ - yc) ** 2))), "pools": {}}
    for name, (X, y) in {"validation": (Xv, yv), **{k: (P(v[0]), v[1]) for k, v in pools.items()}}.items():
        b = _bundle(m, proxies["all"], X, y, lam)
        for s in proxy_subsets:
            if s != "all": b[f"g_{s}"] = proxies[s].predict(b["F"])
        out["pools"][name] = b
    return out


def ossl_split(sid, cfg):
    """Deterministic leakage-free split for an OSSL scenario (also used by the leakage audit)."""
    s = SCENARIOS[sid]; rng = np.random.default_rng(cfg["seed"] + int(sid[1:]))
    ks = load_ossl("KSSL", s["kind"], s["prop"])
    if s["kind"] == "visnir":
        yr = _year(ks["meta"]); opt = ks["meta"]["scan.visnir.method.optics_any_txt"].to_numpy()
        indom = (opt == "muglight") & (yr >= 2010) & (yr <= 2012)
    else:
        indom = np.ones(len(ks["y"]), bool)
    cal, val, pool = _group_split(ks["groups"], cfg["kssl"]["split"], rng)
    cal &= indom; val &= indom; pool &= indom
    if s["kind"] == "mir" and cal.sum() > cfg["kssl"]["mir_max_calibration"]:
        ug = np.unique(ks["groups"][cal]); rng.shuffle(ug); keep = set(); n = 0
        cnt = pd.Series(ks["groups"][cal]).value_counts()
        for g in ug:
            if n >= cfg["kssl"]["mir_max_calibration"]: break
            keep.add(g); n += cnt[g]
        cal &= np.isin(ks["groups"], list(keep))
    cal_layers = set(ks["meta"]["id.layer_local_c"][cal]); cal_groups = set(ks["groups"][cal])
    tds, tsel = s["target"]
    if tds == "KSSL":
        notcal = ~np.isin(ks["groups"], list(cal_groups | set(ks["groups"][val])))
        if tsel == "temporal": tmask = notcal & (opt == "muglight") & (yr >= 2014)
        else: tmask = notcal & (opt == "contact probe")
        Xt, yt, tmeta = ks["X"][tmask], ks["y"][tmask], ks["meta"].loc[tmask]
    else:
        td = load_ossl(tds, s["kind"], s["prop"])
        m = np.ones(len(td["y"]), bool)
        if tsel == "WCRC": m &= (td["meta"]["id.scan.lab_src_txt"] == "WCRC").to_numpy()
        m &= ~td["meta"]["id.layer_local_c"].isin(cal_layers).to_numpy()
        Xt, yt, tmeta = td["X"][m], td["y"][m], td["meta"].loc[m]
    mx = cfg["kssl"]["target_pool_max"]
    if len(yt) > mx:
        ii = np.sort(rng.choice(len(yt), mx, replace=False)); Xt, yt, tmeta = Xt[ii], yt[ii], tmeta.iloc[ii]
    return dict(ks=ks, cal=cal, val=val, pool=pool, Xt=Xt, yt=yt, tmeta=tmeta, tds=tds)


def build_ossl_scenario(sid, cfg, model="pls"):
    s = SCENARIOS[sid]; sp = ossl_split(sid, cfg); ks, cal, val, pool = sp["ks"], sp["cal"], sp["val"], sp["pool"]
    pools = {"indomain": (ks["X"][pool], ks["y"][pool]), "target": (sp["Xt"], sp["yt"])}
    out = fit_and_bundle(ks["X"][cal], ks["y"][cal], ks["groups"][cal], ks["X"][val], ks["y"][val], pools, s["transform"], cfg, model=model, seed=cfg["seed"])
    out["meta"] = {"sid": sid, "label": s["label"], "kind": s["kind"], "prop": s["prop"], "model": model,
                   "n": {k: int(len(v["y"])) for k, v in out["pools"].items()},
                   "ref_method_cal": ks["meta"]["ref_method"].iloc[0], "ref_method_target": (sp["tmeta"]["ref_method"].iloc[0] if len(sp["tmeta"]) else None)}
    return out


def build_tablets(cfg, model="pls"):
    t = load_tablets(); c, v = t[("calibrate", 1)], t[("validate", 1)]
    pools = {"indomain": (t[("test", 1)]["X"], t[("test", 1)]["y"]), "target": (t[("test", 2)]["X"], t[("test", 2)]["y"])}
    out = fit_and_bundle(c["X"], c["y"], c["groups"], v["X"], v["y"], pools, "none", cfg, model=model, seed=cfg["seed"])
    out["meta"] = {"sid": "S13", "label": SCENARIOS["S13"]["label"], "kind": "tablets", "prop": "api", "model": model, "n": {k: int(len(v["y"])) for k, v in out["pools"].items()}}
    return out


def build_corn(sid, cfg, model="pls"):
    d = load_corn(); rng = np.random.default_rng(cfg["seed"] + int(sid[1:]))
    idx = rng.permutation(80); ic, iv = idx[:50], idx[50:]
    tgt = SCENARIOS[sid]["target"]; outs = {}
    for j, prop in enumerate(d["m5"]["props"]):
        Y = d["m5"]["Y"][:, j]
        pools = {"indomain": (d["m5"]["X"][iv], Y[iv]), "target": (d[tgt]["X"][iv], Y[iv])}
        o = fit_and_bundle(d["m5"]["X"][ic], Y[ic], d["m5"]["groups"][ic], d["m5"]["X"][iv], Y[iv], pools, "none", cfg, model=model, seed=cfg["seed"])
        o["meta"] = {"sid": sid, "label": SCENARIOS[sid]["label"], "kind": "corn", "prop": prop, "model": model, "n": {k: int(len(v["y"])) for k, v in o["pools"].items()}}
        outs[prop] = o
    return outs


def save_bundle(out, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    arrays = {}
    for pool, b in out["pools"].items():
        for k, v in b.items(): arrays[f"{pool}__{k}"] = np.asarray(v)
    np.savez_compressed(path, **arrays)
    save_json({k: v for k, v in out.items() if k != "pools"}, path.replace(".npz", ".json"))


def load_bundle(path):
    z = np.load(path)
    with open(path.replace(".npz", ".json")) as fh: meta = json.load(fh)
    pools = {}
    for k in z.files:
        p, f = k.split("__", 1); pools.setdefault(p, {})[f] = z[k]
    meta["pools"] = pools
    return meta


def build_all(cfg, sids=None, model="pls", log=print):
    sids = sids or list(SCENARIOS)
    paths = {}
    for sid in sids:
        kind = SCENARIOS[sid]["kind"]
        if kind in ("visnir", "mir"): outs = {SCENARIOS[sid]["prop"]: build_ossl_scenario(sid, cfg, model)}
        elif kind == "tablets": outs = {"api": build_tablets(cfg, model)}
        else: outs = build_corn(sid, cfg, model)
        for prop, out in outs.items():
            p = os.path.join(PATHS["processed"], model, f"{sid}_{prop}.npz"); save_bundle(out, p); paths[(sid, prop)] = p
            pv = out["pools"]
            log(f"{sid} {prop} model={model} nLV={out['n_lv']} lambda={out['lambda']:.4g} n={out['meta']['n']} "
                f"exceed: val={pv['validation']['exceed'].mean():.3f} indom={pv['indomain']['exceed'].mean():.3f} target={pv['target']['exceed'].mean():.3f}")
    return paths
