"""Run all monitors on streams built from a scenario bundle; return one row per (method, replication)."""
import time
import numpy as np, pandas as pd
from ..monitoring.streams import make_streams, gather
from ..monitoring import eprocess as ep, baselines as bl

_THRESH_CACHE = {}


def _cached_h(kind, T, p, b, alpha, cfg):
    key = (kind, T, round(p, 6), b, alpha)
    if key not in _THRESH_CACHE:
        reps, seed = cfg["baselines"]["calib_mc_reps"], cfg["seed"] + 99
        if kind == "cusum":
            p1 = min(cfg["baselines"]["cusum_ratio"] * p, 0.95)
            fn = lambda e, s: bl.bernoulli_cusum_stat(e, s, p, p1)
        elif kind == "ewma":
            fn = lambda e, s: bl.ewma_stat(e, s, p, cfg["baselines"]["ewma_lambda"])
        _THRESH_CACHE[key] = bl.calibrate_threshold(fn, T, p, b, alpha, reps, seed)
    return _THRESH_CACHE[key]


AV_VARIANTS = {   # name -> kwargs for run_av (proxy field used for sampling given separately)
    "AV-A": dict(policy="adaptive", estimator="ipw", bet="agrapa_disc"),
    "AV-U": dict(policy="uniform", estimator="ipw", bet="agrapa_disc"),
    "AV-A-DR": dict(policy="adaptive", estimator="dr", bet="agrapa_disc"),
    "AV-U-DR": dict(policy="uniform", estimator="dr", bet="agrapa_disc"),
    "AV-A-cum": dict(policy="adaptive", estimator="ipw", bet="agrapa_cum"),
    "AV-A-mix": dict(policy="adaptive", estimator="ipw", bet="mixture"),
    "AV-A-pimin8": dict(policy="adaptive", estimator="ipw", bet="agrapa_disc", pi_min_factor=0.125),
    "AV-A-pimin2": dict(policy="adaptive", estimator="ipw", bet="agrapa_disc", pi_min_factor=0.5),
    "AV-A-det": dict(policy="adaptive", estimator="ipw", bet="agrapa_disc", mode="detector"),
    "AV-U-det": dict(policy="uniform", estimator="ipw", bet="agrapa_disc", mode="detector"),
    # D22: e-CUSUM detectors with threshold A = 50,000 (ARL0 >= 50,000 samples) instead of 1/alpha
    "AV-A-det50k": dict(policy="adaptive", estimator="ipw", bet="agrapa_disc", mode="detector", det_A=50000),
    "AV-U-det50k": dict(policy="uniform", estimator="ipw", bet="agrapa_disc", mode="detector", det_A=50000),
    "AV-A-g98": dict(policy="adaptive", estimator="ipw", bet="agrapa_disc", discount=0.98),
    "AV-U-g98": dict(policy="uniform", estimator="ipw", bet="agrapa_disc", discount=0.98),
    "AV-A-hedge": dict(policy="adaptive", estimator="ipw", bet="hedge"),
}
PROXY_VARIANTS = {"AV-A-gT2": "g_t2", "AV-A-gQ": "g_q", "AV-A-gSpread": "g_spread", "AV-A-gT2Q": "g_t2q", "AV-A-gRandom": "random"}
BASELINES = ["B1-binom", "B2-binom-bonf", "B3-pchart", "B4-cusum", "B4-cusum-50k", "B5-ewma", "B6-QT2-cusum", "B7-CTM"]


def run_methods(bundle, cfg, methods, R, b, pre, post, seed, alpha=None, p0=None, lam=None, stream_override=None, mark=None):
    alpha = alpha or cfg["alpha"]; p0 = p0 or cfg["p0"]
    pools = bundle["pools"]
    if stream_override is not None:
        idx, U, theta = stream_override
    else:
        idx, U, theta = make_streams(len(pools["indomain"]["y"]), len(pools["target"]["y"]), R, pre, post, seed)
    T = idx.shape[1]
    absE = gather(pools, idx, "abs_err")
    E = (absE > (lam if lam is not None else bundle["lambda"])).astype(np.int8)
    val = pools["validation"]
    c0 = float(np.mean(np.sqrt(val["g"])))
    rows = []
    mark = (pre - 1) if (mark is None and pre > 0 and post > 0) else mark

    def add(name, res, dt):
        al = res["alarm"]; ra = res["refs_at_alarm"]; rm = res.get("refs_mark", None)
        for r in range(len(al)):
            rows.append({"method": name, "rep": r, "alarm": int(al[r]), "refs_at_alarm": float(ra[r]),
                         "refs_total": float(res["refs_total"][r]), "refs_mark": float(rm[r]) if rm is not None else np.nan,
                         "sec": dt / len(al)})

    S_uni = U < b
    spent_uni_mark = S_uni[:, : (mark + 1)].sum(1) if mark is not None else None
    for m in methods:
        t0 = time.perf_counter()
        if m in AV_VARIANTS or m in PROXY_VARIANTS:
            kw = dict(AV_VARIANTS.get(m, AV_VARIANTS["AV-A"]))
            if m in PROXY_VARIANTS:
                fld = PROXY_VARIANTS[m]
                if fld == "random":
                    g = np.random.default_rng(seed + 5).uniform(0.01, 0.5, size=E.shape); c0m = float(np.mean(np.sqrt(np.random.default_rng(1).uniform(0.01, .5, 10000))))
                else:
                    g = gather(pools, idx, fld); c0m = float(np.mean(np.sqrt(val[fld])))
            else:
                g = gather(pools, idx, "g"); c0m = c0
            det_A = kw.pop("det_A", None)   # detector threshold A (alarm at M_t >= A); default 1/alpha
            res = ep.run_av(E, g, U, p0, (1.0 / det_A) if det_A else alpha, b, bet_clip=cfg["monitor"]["bet_clip"],
                            c0=c0m, spend_window=cfg["monitor"]["spend_window"], mark=mark,
                            **{"pi_min_factor": cfg["monitor"]["pi_min_factor"], "discount": cfg["monitor"]["discount"], **kw})
        elif m == "B1-binom":
            res = bl.periodic_binomial(E, U, b, p0, alpha, cfg["baselines"]["batch_m"])
        elif m == "B2-binom-bonf":
            looks = max(1, int(round(b * T / cfg["baselines"]["batch_m"])))
            res = bl.periodic_binomial(E, U, b, p0, alpha, cfg["baselines"]["batch_m"], n_looks=looks)
        elif m == "B3-pchart":
            res = bl.p_chart(E, U, b, p0, cfg["baselines"]["batch_m"])
        elif m == "B4-cusum":
            res = bl.run_cusum(E, U, b, p0, alpha, cfg["baselines"]["cusum_ratio"], h=_cached_h("cusum", T, p0, b, alpha, cfg))
        elif m == "B4-cusum-50k":
            res = bl.run_cusum(E, U, b, p0, alpha, cfg["baselines"]["cusum_ratio"], h=_cached_h("cusum", cfg["baselines"]["long_horizon"], p0, b, alpha, cfg))
        elif m == "B4-cusum-2k":     # designed (MC-calibrated) for a 2,000-sample horizon, run on the whole stream
            res = bl.run_cusum(E, U, b, p0, alpha, cfg["baselines"]["cusum_ratio"], h=_cached_h("cusum", 2000, p0, b, alpha, cfg))
        elif m == "B5-ewma-2k":
            res = bl.run_ewma(E, U, b, p0, alpha, cfg["baselines"]["ewma_lambda"], h=_cached_h("ewma", 2000, p0, b, alpha, cfg))
        elif m == "B5-ewma":
            res = bl.run_ewma(E, U, b, p0, alpha, cfg["baselines"]["ewma_lambda"], h=_cached_h("ewma", T, p0, b, alpha, cfg))
        elif m == "B6-QT2-cusum":
            q95, t95 = np.quantile(val["q"], .95), np.quantile(val["t2"], .95)
            pf = float(np.mean((val["q"] > q95) | (val["t2"] > t95)))
            F = ((gather(pools, idx, "q") > q95) | (gather(pools, idx, "t2") > t95)).astype(np.int8)
            res = bl.run_spectral_cusum(F, pf, alpha, cfg["baselines"]["cusum_ratio"], h=_cached_h("cusum", T, pf, 1.0, alpha, cfg))
        elif m == "AV-A-lab":
            res = ep.run_av_centred(E, gather(pools, idx, "g"), U, p0, alpha, b, discount=cfg["monitor"]["discount"], bet_clip=cfg["monitor"]["bet_clip"],
                                    pi_min_factor=cfg["monitor"]["pi_min_factor"], c0=c0, spend_window=cfg["monitor"]["spend_window"], mark=mark)
        elif m in ("AV-U-lab", "AV-U-lab-g98"):
            res = ep.run_av_labelled(E, U, p0, alpha, b, discount=0.98 if m.endswith("g98") else cfg["monitor"]["discount"], bet_clip=cfg["monitor"]["bet_clip"], mark=mark)
        elif m in ("B8-bias-cusum", "B8-bias-cusum-2k"):
            ev = val["err"]; mu_v, sd_v = float(np.mean(ev)), float(np.std(ev, ddof=1)); zval = (ev - mu_v) / sd_v
            Th = T if m == "B8-bias-cusum" else 2000
            key = ("bias", Th, b, alpha, round(mu_v, 10), round(sd_v, 10), len(ev))
            if key not in _THRESH_CACHE:
                _THRESH_CACHE[key] = bl.calibrate_bias_threshold(zval, Th, b, alpha, reps=cfg["baselines"]["calib_mc_reps"], seed=cfg["seed"] + 98)
            res = bl.run_bias_cusum(gather(pools, idx, "err"), U, b, mu_v, sd_v, _THRESH_CACHE[key])
        elif m in ("B10-iso12099", "B10-iso-spend", "B10-iso-spend-bias", "B10-iso-spend-sep"):
            ev = val["err"]; sep_v = float(np.std(ev, ddof=1)); prt = ("bias",) if m.endswith("-bias") else ("sep",) if m.endswith("-sep") else ("bias", "sep")
            res = bl.run_iso_check(gather(pools, idx, "err"), U, b, sep_v, len(ev), m=20, alpha=alpha, mark=mark, spend="spend" in m, parts=prt)
        elif m == "AV-U-lab-sys":   # systematic sampling: every round(1/b)-th sample, random start (violates randomisation)
            k = int(round(1 / b)); off = np.floor(U[:, :1] * k).astype(int)
            Us = np.where((np.arange(T)[None, :] + off) % k == 0, 0.0, 1.0)
            res = ep.run_av_labelled(E, Us, p0, alpha, b, discount=cfg["monitor"]["discount"], bet_clip=cfg["monitor"]["bet_clip"], mark=mark)
        elif m == "B9-PR-CMEB":
            res = bl.run_pr_tracking(E, U, b, p0, alpha)
        elif m == "B7-CTM":
            res = bl.run_ctm(gather(pools, idx, "q"), val["q"], theta, alpha)
        else:
            raise KeyError(m)
        if m.startswith("B") and mark is not None:
            res["refs_mark"] = spent_uni_mark if m not in ("B6-QT2-cusum", "B7-CTM") else np.zeros(R)
        add(m, res, time.perf_counter() - t0)
    df = pd.DataFrame(rows)
    df["T"] = T; df["pre"] = pre; df["post"] = post; df["b"] = b; df["alpha"] = alpha; df["p0"] = p0
    return df
