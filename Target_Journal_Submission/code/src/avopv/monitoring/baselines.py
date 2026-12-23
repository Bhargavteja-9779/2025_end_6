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
