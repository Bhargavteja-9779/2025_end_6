"""Unit tests for core components. Run: python -m pytest -q tests"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
import pandas as pd
from avopv.monitoring.eprocess import run_av
from avopv.monitoring import baselines as bl
from avopv.statistics.tests import holm, rank_biserial, hodges_lehmann
from avopv.evaluation.metrics import clopper_pearson
from avopv.models.proxy import ExceedanceProxy


def _null_streams(R=600, T=1500, p=0.10, seed=1):
    rng = np.random.default_rng(seed)
    E = (rng.random((R, T)) < p).astype(np.int8); g = rng.uniform(0.02, 0.4, (R, T)); U = rng.random((R, T))
    return E, g, U


def test_av_false_alarm_at_boundary():
    E, g, U = _null_streams()
    for pol in ("uniform", "adaptive"):
        r = run_av(E, g, U, 0.10, 0.05, 0.05, policy=pol, discount=0.9)
        k = int((r["alarm"] >= 0).sum()); lo, hi = clopper_pearson(k, len(E))
        assert lo <= 0.05, (pol, k)


def test_av_detects_large_shift():
    rng = np.random.default_rng(2); R, T = 200, 3000
    E = (rng.random((R, T)) < 0.5).astype(np.int8); g = np.full((R, T), 0.3); U = rng.random((R, T))
    r = run_av(E, g, U, 0.10, 0.05, 0.05, policy="uniform", discount=0.9)
    assert (r["alarm"] >= 0).mean() > 0.95


def test_budget_respected():
    E, g, U = _null_streams(R=200, T=4000)
    r = run_av(E, g, U, 0.10, 0.05, 0.05, policy="adaptive", discount=0.9)
    assert abs(r["refs_total"].mean() / 4000 - 0.05) < 0.003


def test_wealth_never_negative():
    E, g, U = _null_streams(R=50, T=500)
    r = run_av(E, g, U, 0.10, 0.05, 0.05, policy="adaptive", return_paths=True)
    assert np.all(np.isfinite(r["path"]))


def test_cusum_calibration_controls_alpha():
    fn = lambda e, s: bl.bernoulli_cusum_stat(e, s, 0.1, 0.2)
    h = bl.calibrate_threshold(fn, 2000, 0.1, 0.05, 0.05, reps=4000, seed=0)
    h2 = bl.calibrate_threshold(fn, 2000, 0.1, 0.05, 0.05, reps=4000, seed=1)
    assert h > 0 and abs(h - h2) < 1.0


def test_holm_and_effect_sizes():
    assert np.allclose(holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
    assert rank_biserial([-1, -2, -3]) == -1.0 and rank_biserial([1, 2, -0.5]) > 0
    assert hodges_lehmann([1, 2, 3]) == 2.0


def test_clopper_pearson():
    lo, hi = clopper_pearson(0, 100); assert lo == 0 and 0.03 < hi < 0.04
    lo, hi = clopper_pearson(50, 100); assert lo < 0.5 < hi


def test_proxy_fallback_positive():
    F = np.random.default_rng(0).normal(size=(30, 4))
    p = ExceedanceProxy().fit(F, np.zeros(30)).predict(F)
    assert np.all(p > 0) and np.all(p < 1)


def test_review_stage_monitors_valid_at_boundary():
    from avopv.monitoring import baselines as bl, eprocess as ep
    rng = np.random.default_rng(7); R, T, p0 = 3000, 1500, 0.10
    E = (rng.random((R, T)) < p0).astype(np.int8); U = rng.random((R, T))
    lab = ep.run_av_labelled(E, U, p0, 0.05, 0.05); pr = bl.run_pr_tracking(E, U, 0.05, p0, 0.05)
    assert np.mean(lab["alarm"] >= 0) <= 0.05 and np.mean(pr["alarm"] >= 0) <= 0.05


def test_cmeb_mixture_normalised():
    from avopv.monitoring import baselines as bl
    assert abs(bl._log_gamma_exp_mixture(np.array([0.0]), np.array([0.0]), 2.5)[0]) < 1e-9


def test_centred_guided_bet_valid_at_boundary():
    """AV-A-lab: diagnostic-guided sampling with the centred IPW bet stays below alpha at p = p0, even when the
    proxy g is informative about E (sampling is then deliberately biased towards exceedances)."""
    from avopv.monitoring import eprocess as ep
    rng = np.random.default_rng(11); R, T, p0 = 3000, 1500, 0.10
    g = rng.uniform(0.0, 0.3, (R, T)); g = g * (p0 / g.mean())
    E = (rng.random((R, T)) < g).astype(np.int8); U = rng.random((R, T))
    r = ep.run_av_centred(E, g, U, p0, 0.05, 0.05)
    assert np.mean(r["alarm"] >= 0) <= 0.05


def test_iso_check_single_batch_rate():
    """B10: one routine check (bias t-test + SEP F-test, 20 references) has a per-check false-alarm rate near
    1 - 0.95^2, so repeated unadjusted checks accumulate false alarms."""
    from avopv.monitoring import baselines as bl
    rng = np.random.default_rng(5); R, T = 4000, 400
    err = rng.normal(0, 1, (R, T)); U = np.zeros((R, T)); U[:, 20:] = 1.0     # exactly 20 references, one check
    r = bl.run_iso_check(err, U, 0.05, 1.0, 100000)
    assert 0.07 < np.mean(r["alarm"] >= 0) < 0.13


def test_mango_loader_columns():
    import os
    from avopv.utils import PATHS
    if not os.path.exists(os.path.join(PATHS["raw"], "mango", "MangoDMC_NIR_Data_v4.csv")): return
    from avopv.data.loaders import load_mango
    d = load_mango(); assert d["X"].shape[1] == 103 and len(d["y"]) == len(d["groups"])


def test_delayed_results_in_order_equal_undelayed_and_shift():
    from avopv.monitoring import eprocess as ep
    rng = np.random.default_rng(3); E = (rng.random((200, 1500)) < 0.3).astype(np.int8); U = rng.random((200, 1500))
    a = ep.run_av_labelled(E, U, 0.1, 0.05, 0.05)["alarm"]
    d0 = ep.run_av_labelled_delayed(E, U, 0.1, 0.05, 0.05, lambda g, n: np.zeros(n, int))["alarm"]
    d50 = ep.run_av_labelled_delayed(E, U, 0.1, 0.05, 0.05, lambda g, n: np.full(n, 50))["alarm"]
    assert np.array_equal(a, d0)
    m = (a >= 0) & (a < 1450); assert np.all(d50[m] == a[m] + 50)


def test_user_monitor_matches_package():
    import importlib.util, os
    from avopv.monitoring import eprocess as ep
    spec = importlib.util.spec_from_file_location("mon", os.path.join(os.path.dirname(__file__), "..", "avopv_monitor.py"))
    mon = importlib.util.module_from_spec(spec); spec.loader.exec_module(mon)
    rng = np.random.default_rng(4); T = 3000; err = np.abs(rng.normal(0, 1, T)) * np.r_[np.ones(1000), np.full(T - 1000, 2.0)]
    U = rng.random(T); S = U < 0.05; lam = 1.645
    df = pd.DataFrame({"sample": np.arange(T), "prediction": err, "reference": np.where(S, 0.0, np.nan)})
    out = mon.update(df, lam, 0.10, 0.05)
    ref = ep.run_av_labelled((err > lam).astype(np.int8)[None], U[None], 0.10, 0.05, 0.05, return_paths=True)
    assert np.allclose(out.log_wealth.to_numpy(), ref["path"][0])
    first = int(out.index[out.alarm == 1][0]) if out.alarm.any() else -1
    assert first == int(ref["alarm"][0])
    assert abs(mon.plan(0.1, 0.3, 0.05, 0.05)["bound_references"] - np.log(20) / (0.3 * np.log(3) + 0.7 * np.log(0.7 / 0.9))) < 1e-9


def test_iso_check_spending_valid_uncorrected_not():
    from avopv.monitoring import baselines as bl
    rng = np.random.default_rng(5); err = rng.normal(0, 1, (1500, 10000)); U = rng.random((1500, 10000))
    fa_s = (bl.run_iso_check(err, U, 0.05, 1.0, 10 ** 6, spend=True)["alarm"] >= 0).mean()
    fa_u = (bl.run_iso_check(err, U, 0.05, 1.0, 10 ** 6)["alarm"] >= 0).mean()
    assert fa_s <= 0.05 + 0.015 and fa_u > 0.5


def test_det50k_threshold_applied_on_every_call():
    """D22: the det_A entry must survive repeated calls (run_methods works on a copy of the variant dict), and the
    A = 50,000 detector must alarm less often than the 1/alpha detector on the same streams (rate 0.14 > p0)."""
    from avopv.evaluation.runner import run_methods, AV_VARIANTS
    import yaml
    cfg = yaml.safe_load(open(os.path.join(os.path.dirname(__file__), "..", "config", "default.yaml")))
    rng = np.random.default_rng(3)
    def pool(n, rate):
        a = rng.random(n) < rate
        return {"y": np.zeros(n), "abs_err": a.astype(float) * 2.0, "g": rng.uniform(0.05, 0.3, n), "err": np.zeros(n), "q": np.ones(n), "t2": np.ones(n)}
    bundle = {"lambda": 1.0, "pools": {"indomain": pool(3000, 0.14), "target": pool(3000, 0.14), "validation": pool(200, 0.05)}}
    out = []
    for k in range(3):   # several "units"
        d = run_methods(bundle, cfg, ["AV-U-det", "AV-U-det50k"], 100, 0.05, 3000, 0, seed=10 + k)
        out.append(d.groupby("method").alarm.apply(lambda s: (s >= 0).mean()))
        assert AV_VARIANTS["AV-U-det50k"]["det_A"] == 50000
    for r in out:
        assert r["AV-U-det50k"] < r["AV-U-det"]
