"""Pre-specified statistical analysis (PREREGISTRATION.md section 9).
* Across scenarios: two-sided Wilcoxon signed-rank on per-scenario restricted mean delay (RMD), Holm over baselines,
  matched-pairs rank-biserial correlation, Hodges-Lehmann median difference with percentile bootstrap 95 % CI.
* Within scenario: paired (common random numbers) bootstrap CI of the RMD difference (10,000 resamples)."""
import numpy as np, pandas as pd
from scipy.stats import wilcoxon


def holm(p):
    p = np.asarray(p, float); m = len(p); o = np.argsort(p); adj = np.empty(m); run = 0.0
    for i, k in enumerate(o):
        run = max(run, (m - i) * p[k]); adj[k] = min(1.0, run)
    return adj


def rank_biserial(d):
    """Matched-pairs rank-biserial correlation (Kerby 2014): (sum of positive ranks - sum of negative ranks)/total, zeros dropped."""
    d = np.asarray(d, float); d = d[d != 0]
    if len(d) == 0: return 0.0
    from scipy.stats import rankdata
    r = rankdata(np.abs(d)); return float((r[d > 0].sum() - r[d < 0].sum()) / r.sum())


def hodges_lehmann(d):
    d = np.asarray(d, float); w = (d[:, None] + d[None, :]) / 2; iu = np.triu_indices(len(d))
    return float(np.median(w[iu]))


def hl_bootstrap_ci(d, B=10000, seed=0):
    rng = np.random.default_rng(seed); d = np.asarray(d, float); n = len(d)
    bs = [hodges_lehmann(d[rng.integers(0, n, n)]) for _ in range(B)]
    return float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))


def across_scenarios(summary, ref="AV-A", others=None, metric="rmd", units=None, B=10000, seed=0):
    """summary: rows (scenario, method, metric). Difference = ref - other (negative = ref faster)."""
    piv = summary.pivot(index="scenario", columns="method", values=metric)
    if units is not None: piv = piv.loc[[u for u in units if u in piv.index]]
    others = others or [c for c in piv.columns if c != ref]
    rows = []
    for o in others:
        d = (piv[ref] - piv[o]).dropna().values
        if len(d) == 0: continue
        nz = d[d != 0]
        p = float(wilcoxon(nz, alternative="two-sided").pvalue) if len(nz) >= 1 and np.any(nz) else 1.0
        lo, hi = hl_bootstrap_ci(d, B, seed)
        rows.append(dict(reference=ref, comparator=o, metric=metric, n_scenarios=len(d), n_ref_better=int((d < 0).sum()),
                         n_ties=int((d == 0).sum()), n_ref_worse=int((d > 0).sum()), median_diff=float(np.median(d)),
                         hl_diff=hodges_lehmann(d), hl_ci_lo=lo, hl_ci_hi=hi, rank_biserial=rank_biserial(-d),
                         wilcoxon_p=p))
    df = pd.DataFrame(rows)
    if len(df): df["holm_p"] = holm(df["wilcoxon_p"].values)
    return df


def within_scenario(per_rep, ref, other, B=10000, seed=0):
    """per_rep: output of metrics.per_rep_change for one scenario; paired by replication index.
    Replications in which either method false-alarmed before the change are excluded from both (paired)."""
    a = per_rep[per_rep.method == ref].set_index("rep"); b = per_rep[per_rep.method == other].set_index("rep")
    keep = a.index[(~a["false_alarm_pre"]) & (~b.loc[a.index, "false_alarm_pre"])]
    d = (a.loc[keep, "delay_capped"] - b.loc[keep, "delay_capped"]).values
    if len(d) == 0: return dict(n=0, mean_diff=np.nan, ci_lo=np.nan, ci_hi=np.nan)
    rng = np.random.default_rng(seed); n = len(d)
    bs = d[rng.integers(0, n, (B, n))].mean(1)
    return dict(n=n, mean_diff=float(d.mean()), ci_lo=float(np.quantile(bs, .025)), ci_hi=float(np.quantile(bs, .975)))


def valid_at_alpha(k, n, alpha, lo_hi):
    """Pre-registered validity rule: upper CP bound <= alpha + 0.01 or point estimate <= alpha."""
    return bool(lo_hi[1] <= alpha + 0.01 or k / n <= alpha)
