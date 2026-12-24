"""Baseline monitors used in current analytical practice / literature, all vectorised over replications.
Label-based baselines see exceedance indicators only for samples selected by uniform random sampling at rate b
(the same uniforms as the proposed monitor: S_t = 1{U_t < b})."""
import numpy as np
from scipy.stats import binom


def _batches(E, U, b, m, stat_fn):
    """Generic batch monitor: accumulate sampled E's, evaluate stat_fn(count) at each completed batch of m."""
    R, T = E.shape
    alarm = np.full(R, -1); refs_at = np.full(R, -1)
    cnt = np.zeros(R, int); xs = np.zeros(R, int); spent = np.zeros(R, int)
    for t in range(T):
        S = U[:, t] < b
        spent += S; cnt += S; xs += S * E[:, t].astype(int)
        full = cnt >= m
        if full.any():
            al = full & stat_fn(xs) & (alarm < 0)
            alarm[al] = t; refs_at[al] = spent[al]
            cnt[full] = 0; xs[full] = 0
    return {"alarm": alarm, "refs_at_alarm": refs_at, "refs_total": spent}


def binomial_crit(m, p0, level):
    """Smallest c with P(X >= c) <= level, X ~ Bin(m, p0)."""
    for c in range(m + 2):
        if binom.sf(c - 1, m, p0) <= level: return c
    return m + 1


def periodic_binomial(E, U, b, p0, alpha, m=20, n_looks=None):
    level = alpha / n_looks if n_looks else alpha
    c = binomial_crit(m, p0, level)
    return _batches(E, U, b, m, lambda x: x >= c) | {"crit": c}


def p_chart(E, U, b, p0, m=20):
    ucl = p0 + 3 * np.sqrt(p0 * (1 - p0) / m)
    return _batches(E, U, b, m, lambda x: x / m > ucl) | {"ucl": ucl}


def bernoulli_cusum_stat(E, S, p0, p1):
    """Bernoulli CUSUM (Reynolds & Stoumbos 1999) on sampled indicators. Returns R x T statistic path."""
    R, T = E.shape
    a1, a0 = np.log(p1 / p0), np.log((1 - p1) / (1 - p0))
    C = np.zeros(R); path = np.zeros((R, T))
    for t in range(T):
        inc = np.where(E[:, t] > 0, a1, a0)
        C = np.where(S[:, t], np.maximum(0.0, C + inc), C)
        path[:, t] = C
    return path


def ewma_stat(E, S, p0, lam):
    R, T = E.shape; z = np.full(R, p0); path = np.zeros((R, T))
    for t in range(T):
        z = np.where(S[:, t], (1 - lam) * z + lam * E[:, t], z); path[:, t] = z
    return path


def first_cross(path, h, spent_cum=None):
    hit = path >= h
    any_ = hit.any(1); t = np.where(any_, hit.argmax(1), -1)
    refs = np.where(any_, spent_cum[np.arange(len(t)), np.maximum(t, 0)], -1) if spent_cum is not None else None
    return t, refs


def calibrate_threshold(stat_fn, T, p_in, b, alpha, reps=20000, seed=0, grid=None, labels_only=True):
    """Monte-Carlo calibration (oracle: known horizon T and in-control rate p_in): smallest threshold h on the grid
    such that P(max_t stat_t >= h) <= alpha under i.i.d. Bernoulli(p_in) indicators sampled at rate b."""
    rng = np.random.default_rng(seed)
    mxs = []; chunk = max(1, int(2e7 // max(T, 1)))     # bounded memory for long horizons
    for c0 in range(0, reps, chunk):
        rc = min(chunk, reps - c0)
        if labels_only and b < 1:   # statistic changes only at sampled times: simulate the label sequence directly
            nl = rng.binomial(T, b, size=rc); L = int(nl.max())
            E = (rng.random((rc, L)) < p_in).astype(np.int8); S = np.arange(L)[None, :] < nl[:, None]
        else:
            E = (rng.random((rc, T)) < p_in).astype(np.int8); S = rng.random((rc, T)) < b
        mxs.append(stat_fn(E, S).max(1))
    mx = np.concatenate(mxs)
    h = float(np.quantile(mx, 1 - alpha, method="higher"))
    # ensure strict control: move to next attainable value if needed
    while np.mean(mx >= h) > alpha:
        h = float(np.min(mx[mx > h])) if np.any(mx > h) else h + 1e-9
    return h


def run_cusum(E, U, b, p0, alpha, ratio=2.0, h=None, T_cal=None, seed=0, reps=20000):
    S = U < b; p1 = min(ratio * p0, 0.95)
    fn = lambda e, s: bernoulli_cusum_stat(e, s, p0, p1)
    if h is None: h = calibrate_threshold(fn, T_cal or E.shape[1], p0, b, alpha, reps, seed)
    path = fn(E, S); t, refs = first_cross(path, h, np.cumsum(S, 1))
    return {"alarm": t, "refs_at_alarm": refs, "refs_total": S.sum(1), "h": h}


def run_ewma(E, U, b, p0, alpha, lam=0.1, h=None, T_cal=None, seed=0, reps=20000):
    S = U < b; fn = lambda e, s: ewma_stat(e, s, p0, lam)
    if h is None: h = calibrate_threshold(fn, T_cal or E.shape[1], p0, b, alpha, reps, seed)
    path = fn(E, S); t, refs = first_cross(path, h, np.cumsum(S, 1))
    return {"alarm": t, "refs_at_alarm": refs, "refs_total": S.sum(1), "h": h}


def run_spectral_cusum(F, p_f, alpha, ratio=2.0, h=None, T_cal=None, seed=0, reps=20000):
    """Label-free Q/T2 monitor: Bernoulli CUSUM on flags F_t = 1{Q>Q95 or T2>T2_95} for every sample (no references)."""
    S = np.ones_like(F, dtype=bool); p1 = min(ratio * p_f, 0.95)
    fn = lambda e, s: bernoulli_cusum_stat(e, s, p_f, p1)
    if h is None: h = calibrate_threshold(fn, T_cal or F.shape[1], p_f, 1.0, alpha, reps, seed)
    path = fn(F, S); t, _ = first_cross(path, h)
    return {"alarm": t, "refs_at_alarm": np.zeros_like(t), "refs_total": np.zeros(F.shape[0]), "h": h}


def run_ctm(A, A_ref, theta, alpha, eps_grid=None):
    """Label-free conformal test martingale (Vovk et al.): online smoothed conformal p-values of nonconformity A_t
    against all previous scores (reference scores A_ref act as the start of the sequence), simple-mixture power
    martingale  M_t = int_0^1 prod_s eps p_s^(eps-1) d eps (grid approximation). Alarm when M_t >= 1/alpha."""
    import bisect
    eps = np.linspace(0.005, 0.995, 100) if eps_grid is None else eps_grid
    R, T = A.shape; alarm = np.full(R, -1)
    base = np.sort(A_ref)
    for r in range(R):
        srt = list(base); logm = np.zeros(len(eps)); n = len(srt)
        for t in range(T):
            a = A[r, t]
            gt = n - bisect.bisect_right(srt, a); eq = bisect.bisect_right(srt, a) - bisect.bisect_left(srt, a)
            p = (gt + theta[r, t] * (eq + 1)) / (n + 1)
            logm += np.log(eps) + (eps - 1) * np.log(max(p, 1e-300))
            bisect.insort(srt, a); n += 1
            if np.logaddexp.reduce(logm) - np.log(len(eps)) >= np.log(1 / alpha):
                alarm[r] = t; break
    return {"alarm": alarm, "refs_at_alarm": np.zeros(R, int), "refs_total": np.zeros(R)}


# ---------------------------------------------------------------------------------------------------------------
# Review-stage baselines (DEVIATIONS.md D10): ISO 12099-type bias chart and Podkopaev-Ramdas risk tracking.
# ---------------------------------------------------------------------------------------------------------------
def bias_cusum_stat(Zs, S, k=0.5):
    """Two-sided tabular CUSUM on standardised reference-minus-prediction differences, updated at sampled times."""
    R, T = Zs.shape; cp = np.zeros(R); cm = np.zeros(R); path = np.zeros((R, T))
    for t in range(T):
        z = Zs[:, t]; s = S[:, t]
        cp = np.where(s, np.maximum(0.0, cp + z - k), cp); cm = np.where(s, np.maximum(0.0, cm - z - k), cm)
        path[:, t] = np.maximum(cp, cm)
    return path


def calibrate_bias_threshold(zval, T, b, alpha, k=0.5, reps=20000, seed=0):
    """Bootstrap calibration from standardised validation differences (no target data): P(max stat >= h) <= alpha
    over a horizon of T samples with uniform sampling at rate b."""
    rng = np.random.default_rng(seed); mx = []
    chunk = max(1, int(2e7 // max(int(T * b * 1.5), 1)))
    for c0 in range(0, reps, chunk):
        rc = min(chunk, reps - c0); nl = rng.binomial(T, b, size=rc); L = int(nl.max())
        Zs = zval[rng.integers(0, len(zval), size=(rc, L))]; S = np.arange(L)[None, :] < nl[:, None]
        mx.append(bias_cusum_stat(Zs, S, k).max(1))
    mx = np.concatenate(mx); h = float(np.quantile(mx, 1 - alpha, method="higher"))
    while np.mean(mx >= h) > alpha: h = float(np.min(mx[mx > h]))
    return h


def run_bias_cusum(err, U, b, mu_v, sd_v, h, k=0.5):
    S = U < b; Zs = (err - mu_v) / sd_v
    path = bias_cusum_stat(Zs, S, k); t, refs = first_cross(path, h, np.cumsum(S, 1))
    return {"alarm": t, "refs_at_alarm": refs, "refs_total": S.sum(1), "h": h}


def _log_gamma_exp_mixture(s, v, rho, c=1.0):
    """log of the gamma-exponential mixture (Howard et al. 2021, conjugate-mixture empirical-Bernstein),
    m(s, v) = (r^r / g(r, r)) * g(a, x) / x^a * exp((c s + v)/c^2), r = rho/c^2, a = (v+rho)/c^2,
    x = (c s + v + rho)/c^2, g = lower incomplete gamma. m(0, 0) = 1."""
    from scipy.special import gammaln, gammainc
    r = rho / c ** 2; a = (v + rho) / c ** 2; x = (c * s + v + rho) / c ** 2
    lg = lambda aa, xx: gammaln(aa) + np.log(np.maximum(gammainc(aa, xx), 1e-300))
    return r * np.log(r) - lg(r, r) + lg(a, x) - a * np.log(x) + (c * s + v) / c ** 2


def cmeb_boundary(vgrid, alpha, rho, c=1.0):
    """u(v) = smallest s with m(s, v) >= 1/alpha (vectorised bisection over the grid)."""
    lo = np.zeros_like(vgrid); hi = np.full_like(vgrid, 10.0) + 10 * np.sqrt(vgrid + 1)
    while np.any(_log_gamma_exp_mixture(hi, vgrid, rho, c) < np.log(1 / alpha)): hi *= 2
    for _ in range(60):
        mid = 0.5 * (lo + hi); ok = _log_gamma_exp_mixture(mid, vgrid, rho, c) >= np.log(1 / alpha)
        hi = np.where(ok, mid, hi); lo = np.where(ok, lo, mid)
    return hi


def run_pr_tracking(E, U, b, p0, alpha, v_opt=None, c=1.0):
    """Risk tracking in the style of Podkopaev & Ramdas (ICLR 2022): a time-uniform CM-EB lower confidence sequence
    for the exceedance rate is computed from the uniformly sampled reference analyses (predictable centring,
    V_t = sum (X_i - mu_hat_{i-1})^2); alarm when the running maximum of the lower bound exceeds p0
    (the source upper bound plus tolerance replaced by the fixed limit p0, so the whole alpha goes to the target)."""
    R, T = E.shape; S = U < b
    v_opt = v_opt if v_opt is not None else 100 * p0 * (1 - p0)      # tuned to ~100 references (the 5 % budget)
    rho = v_opt / (2 * np.log(1 / alpha) + np.log(1 + 2 * np.log(1 / alpha)))
    vmax = float(S.sum(1).max()) + 2.0; step = 0.02
    vgrid = np.arange(0, vmax + step, step); ub = cmeb_boundary(vgrid, alpha, rho, c)
    n = np.zeros(R); sx = np.zeros(R); V = np.zeros(R); mu = np.full(R, 0.5); best = np.full(R, -np.inf)
    alarm = np.full(R, -1); refs = np.full(R, -1)
    for t in range(T):
        s = S[:, t]
        if s.any():
            x = E[:, t].astype(float)
            V = np.where(s, V + (x - mu) ** 2, V); sx = np.where(s, sx + x, sx); n = n + s
            mu = np.where(s, (0.5 + sx) / (n + 1), mu)
            j = np.minimum(np.ceil(V / step).astype(int), len(vgrid) - 1)          # conservative: u is increasing in v
            L = np.where(n > 0, (sx - ub[j]) / np.maximum(n, 1), -np.inf); best = np.maximum(best, L)
            new = (alarm < 0) & (best > p0); alarm[new] = t; refs[new] = n[new]
    return {"alarm": alarm, "refs_at_alarm": refs, "refs_total": S.sum(1), "rho": rho}


def run_iso_check(err, U, b, sep_val, n_val, m=20, alpha=0.05, mark=None, spend=False, parts=("bias", "sep")):
    """B10 (PREREGISTRATION_3.md): ISO 12099-type routine check. After every m reference analyses, alarm if
    |batch bias| > t(1-alpha/2, m-1) * SEP_val / sqrt(m) or SEP_batch^2 > SEP_val^2 * F(1-alpha, m-1, n_val-1).
    No correction for repeated checks (routine practice).
    spend=True (B10-spend, exploratory D21): check k uses alpha_k = alpha * 6 / (pi^2 k^2), split equally between the
    bias and the SEP test; sum_k alpha_k = alpha, so by the union bound P(any false alarm) <= alpha for any number of
    checks when the batch errors are normal with the validation bias (0) and SEP."""
    from scipy.stats import t as tdist, f as fdist
    R, T = err.shape; S = U < b; K = max(T // m + 1, 1)
    if spend:
        ak = alpha * 6 / (np.pi ** 2 * np.arange(1, K + 1) ** 2)
        tb = tdist.ppf(1 - ak / 4, m - 1) * sep_val / np.sqrt(m); fu = sep_val ** 2 * fdist.ppf(1 - ak / 2, m - 1, n_val - 1)
    else:
        tb = np.full(K, tdist.ppf(1 - alpha / 2, m - 1) * sep_val / np.sqrt(m)); fu = np.full(K, sep_val ** 2 * fdist.ppf(1 - alpha, m - 1, n_val - 1))
    alarm = np.full(R, -1); refs = np.full(R, -1.0); total = S.sum(1).astype(float)
    for r in range(R):
        ti = np.flatnonzero(S[r]); e = err[r, ti]; nb = len(e) // m
        if nb == 0: continue
        eb = e[: nb * m].reshape(nb, m); bias = eb.mean(1); sep2 = eb.var(1, ddof=1)
        hb = (np.abs(bias) > tb[:nb]) if "bias" in parts else np.zeros(nb, bool); hs = (sep2 > fu[:nb]) if "sep" in parts else np.zeros(nb, bool)
        hit = np.flatnonzero(hb | hs)
        if len(hit): k = hit[0]; alarm[r] = ti[(k + 1) * m - 1]; refs[r] = (k + 1) * m
    out = {"alarm": alarm, "refs_at_alarm": refs, "refs_total": total}
    if mark is not None: out["refs_mark"] = S[:, : mark + 1].sum(1)
    return out
