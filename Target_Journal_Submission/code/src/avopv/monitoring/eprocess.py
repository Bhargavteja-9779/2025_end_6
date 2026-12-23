"""Anytime-valid fitness-for-purpose monitors (AV-OPV) based on betting test supermartingales.

H0: P(E_t = 1 | F_{t-1}) <= p0 for all t, with E_t = 1{|yhat_t - y_t| > lambda}.
Increment (IPW):  Z_t = S_t E_t / pi_t          (Z_t >= 0)
Increment (DR):   Z_t = g_t + S_t (E_t - g_t) / pi_t
Wealth:           W_t = prod_s (1 + kappa_s (Z_s - p0)),  kappa_s F_{s-1}-measurable, kappa_s in [0, kappa_max]
Since E[Z_t | F_{t-1}] = P(E_t=1 | F_{t-1}) <= p0 under H0 (S_t ~ Bernoulli(pi_t) independent of y_t given x_t and the
past), W is a non-negative supermartingale and P(sup_t W_t >= 1/alpha) <= alpha (Ville's inequality).
All functions are vectorised over replications (rows)."""
import numpy as np


def run_av(E, g, U, p0, alpha, b, policy="adaptive", estimator="ipw", bet="agrapa_disc", discount=0.98,
           bet_clip=0.5, pi_min_factor=0.25, c0=None, mode="test", gammas=(0.5, 0.8, 0.9, 0.95, 0.98), spend_window=50, kappa_fixed=None, return_paths=False, mark=None):
    """Run the AV-OPV monitor on R streams. E, g, U: arrays R x T. Returns dict with alarm time (-1 = none),
    references used until alarm and in total, and optionally the log-wealth path."""
    R, T = E.shape
    pi_min = pi_min_factor * b
    kmax = 1.0 / p0 if estimator == "ipw" else 1.0 / (1.0 / pi_min - 1.0 + p0)
    hs = np.sqrt(g)
    c_sum = np.full(R, c0 if c0 is not None else float(np.mean(hs))); c_cnt = np.ones(R)
    spent = np.zeros(R)
    # discounted moments of Z for aGRAPA (pseudo-observation at p0 so that kappa starts at 0)
    d = discount ** b if bet == "agrapa_disc" else 1.0
    w0 = np.full(R, 1.0); m1 = np.full(R, p0); m2 = np.full(R, p0 * p0 + p0 * (1 - p0) / b)
    logW = np.zeros(R); alarm = np.full(R, -1); refs_at_alarm = np.full(R, -1)
    grid = kmax * bet_clip * 0.5 ** np.arange(8) if bet == "mixture" else None
    if bet == "hedge":   # average of discounted-aGRAPA test supermartingales over memory lengths (still a supermartingale)
        G = np.array(gammas) ** b; nG = len(G)
        hw0 = np.ones((R, nG)); hm1 = np.full((R, nG), p0); hm2 = np.full((R, nG), p0 * p0 + p0 * (1 - p0) / b)
        hlogW = np.zeros((R, nG))
    logWg = np.zeros((R, len(grid))) if grid is not None else None
    path = np.zeros((R, T)) if return_paths else None
    spent_mark = np.zeros(R)
    for t in range(T):
        if policy == "uniform":
            pi = np.full(R, b)
        else:
            pi = b * hs[:, t] / (c_sum / c_cnt)
            ctrl = np.clip((b * (t + 1) - spent + b * spend_window) / (b * spend_window), 0.0, 2.0)  # symmetric spend controller
            pi = np.clip(pi * ctrl, pi_min, 1.0)
        S = U[:, t] < pi
        spent += S
        Et = E[:, t]
        if estimator == "ipw":
            Z = S * Et / pi
        else:
            Z = g[:, t] + S * (Et - g[:, t]) / pi
        # predictable bet (computed from moments up to t-1)
        if bet in ("agrapa_disc", "agrapa_cum"):
            mu = m1 / w0; var = np.maximum(m2 / w0 - mu * mu, 1e-12); dlt = mu - p0
            kap = np.clip(dlt / (var + dlt * dlt), 0.0, bet_clip * kmax)
        elif bet == "fixed":
            kap = np.full(R, kappa_fixed)
        if bet == "hedge":
            mu = hm1 / hw0; var = np.maximum(hm2 / hw0 - mu * mu, 1e-12); dlt = mu - p0
            kh = np.clip(dlt / (var + dlt * dlt), 0.0, bet_clip * kmax)
            inc_h = np.log1p(kh * (Z[:, None] - p0))
            hlogW = inc_h + (hlogW if mode == "test" else np.maximum(hlogW, 0.0))
            stat = np.logaddexp.reduce(hlogW, axis=1) - np.log(nG)
            hw0 = G * hw0 + 1.0; hm1 = G * hm1 + Z[:, None]; hm2 = G * hm2 + (Z * Z)[:, None]
        elif bet == "mixture":
            logWg += np.log1p(grid[None, :] * (Z[:, None] - p0))
            lw = np.logaddexp.reduce(logWg, axis=1) - np.log(len(grid))
            stat = lw
        else:
            inc = np.log1p(kap * (Z - p0))
            if mode == "test":
                logW = logW + inc
            else:   # e-CUSUM detector: M_t = (1+kappa(Z-p0)) * max(M_{t-1}, 1)
                logW = inc + np.maximum(logW, 0.0)
            stat = logW
        # update moments with Z_t (after betting)
        w0 = d * w0 + 1.0; m1 = d * m1 + Z; m2 = d * m2 + Z * Z
        if policy != "uniform":
            c_sum += hs[:, t]; c_cnt += 1
        newly = (alarm < 0) & (stat >= np.log(1.0 / alpha))
        alarm[newly] = t; refs_at_alarm[newly] = spent[newly]
        if return_paths: path[:, t] = stat
        if mark is not None and t == mark: spent_mark = spent.copy()
    out = {"alarm": alarm, "refs_at_alarm": refs_at_alarm, "refs_total": spent, "refs_mark": spent_mark}
    if return_paths: out["path"] = path
    return out


def run_av_multi(E_list, g_list, U, p0, alpha, b, **kw):
    """Multi-property monitoring with a shared sampling policy (driven by max_k g_k) and anytime FWER control:
    property k alarms when W^(k) >= K/alpha (union bound over K test supermartingales)."""
    K = len(E_list); gmax = np.maximum.reduce(g_list)
    res = []
    for k in range(K):
        # same pi sequence for every property: pass the shared proxy to the sampler, property-specific E and g
        r = run_av_shared(E_list[k], g_list[k], gmax, U, p0, alpha / K, b, **kw)
        res.append(r)
    first = np.min(np.where(np.stack([r["alarm"] for r in res]) < 0, 10**9, np.stack([r["alarm"] for r in res])), axis=0)
    first[first == 10**9] = -1
    return {"per_property": res, "alarm_any": first}


def run_av_shared(E, g_est, g_sample, U, p0, alpha, b, **kw):
    """As run_av but the sampling policy uses g_sample while the DR control variate (if any) uses g_est.
    With the IPW estimator, g_est is unused."""
    est = kw.get("estimator", "ipw")
    if est == "ipw":
        return run_av(E, g_sample, U, p0, alpha, b, **kw)
    raise NotImplementedError("shared sampling implemented for the IPW estimator")


def run_av_labelled(E, U, p0, alpha, b, discount=0.90, bet_clip=0.5, mark=None, return_paths=False):
    """Review-stage variant AV-U-lab (DEVIATIONS.md D11): with uniform sampling the referenced samples are an
    unbiased subsequence, so the bet can be placed on the referenced indicators only: W = prod over referenced s of
    (1 + kappa_s (E_s - p0)). Discounted aGRAPA with per-reference discount gamma. The information-theoretic rate
    per reference rises from p1 log(p1/p0) - p1 + p0 (IPW on all samples) to KL(Bern(p1) || Bern(p0)).
    Not valid for adaptive (covariate-dependent) sampling."""
    R, T = E.shape; S = U < b
    w0 = np.ones(R); m1 = np.full(R, p0); m2 = np.full(R, p0 * p0 + p0 * (1 - p0))
    logW = np.zeros(R); alarm = np.full(R, -1); refs = np.full(R, -1); spent = np.zeros(R); spent_mark = np.zeros(R)
    path = np.zeros((R, T)) if return_paths else None
    for t in range(T):
        s = S[:, t]; spent += s
        if s.any():
            x = E[:, t].astype(float)
            mu = m1 / w0; var = np.maximum(m2 / w0 - mu * mu, 1e-12); d = mu - p0
            kap = np.clip(d / (var + d * d), 0.0, bet_clip / p0)
            logW = np.where(s, logW + np.log1p(kap * (x - p0)), logW)
            w0 = np.where(s, discount * w0 + 1, w0); m1 = np.where(s, discount * m1 + x, m1); m2 = np.where(s, discount * m2 + x * x, m2)
            new = (alarm < 0) & (logW >= np.log(1 / alpha)); alarm[new] = t; refs[new] = spent[new]
        if mark is not None and t == mark: spent_mark = spent.copy()
        if return_paths: path[:, t] = logW
    return {"alarm": alarm, "refs_at_alarm": refs, "refs_total": spent, "refs_mark": spent_mark, "path": path}


def run_av_centred(E, g, U, p0, alpha, b, discount=0.90, bet_clip=0.5, pi_min_factor=0.25, c0=None, spend_window=50, mark=None):
    """AV-A-lab (PREREGISTRATION_2.md): diagnostic-guided sampling with the centred IPW bet
    W_t = prod (1 + kappa_t S_t (E_t - p0) / pi_t). kappa_t is F_{t-1}-measurable (it may not depend on x_t) and lies in
    [0, bet_clip * pi_min / p0], so every factor is non-negative. E[S_t (E_t - p0)/pi_t | F_{t-1}] = P(E_t=1|F_{t-1}) - p0 <= 0
    under H0, hence W is a test supermartingale. aGRAPA on Y_t = S_t (E_t - p0)/pi_t with per-sample discount gamma^b."""
    R, T = E.shape; pi_min = pi_min_factor * b; kmax = bet_clip * pi_min / p0
    hs = np.sqrt(g); c_sum = np.full(R, c0 if c0 is not None else float(np.mean(hs))); c_cnt = np.ones(R)
    d = discount ** b; w0 = np.ones(R); m1 = np.zeros(R); m2 = np.full(R, p0 * (1 - p0) / b)
    logW = np.zeros(R); spent = np.zeros(R); alarm = np.full(R, -1); refs = np.full(R, -1); spent_mark = np.zeros(R)
    for t in range(T):
        pi = b * hs[:, t] / (c_sum / c_cnt)
        ctrl = np.clip((b * (t + 1) - spent + b * spend_window) / (b * spend_window), 0.0, 2.0)
        pi = np.clip(pi * ctrl, pi_min, 1.0); S = U[:, t] < pi; spent += S
        Y = S * (E[:, t] - p0) / pi
        mu = m1 / w0; var = np.maximum(m2 / w0 - mu * mu, 1e-12)
        kap = np.clip(mu / (var + mu * mu), 0.0, kmax)
        logW = logW + np.log1p(kap * Y)
        w0 = d * w0 + 1; m1 = d * m1 + Y; m2 = d * m2 + Y * Y; c_sum += hs[:, t]; c_cnt += 1
        new = (alarm < 0) & (logW >= np.log(1 / alpha)); alarm[new] = t; refs[new] = spent[new]
        if mark is not None and t == mark: spent_mark = spent.copy()
    return {"alarm": alarm, "refs_at_alarm": refs, "refs_total": spent, "refs_mark": spent_mark}


def av_lab_path(x, p0, discount=0.90, bet_clip=0.5):
    """Log-wealth after each reference result x_1, x_2, ... (0/1 exceedance indicators) for the referenced-sample bet
    (AV-U-lab). Identical arithmetic to run_av_labelled; used for delayed results and by the user-facing monitor."""
    w0, m1, m2, lw = 1.0, p0, p0 * p0 + p0 * (1 - p0), 0.0; out = np.empty(len(x))
    for k, xi in enumerate(np.asarray(x, float)):
        mu = m1 / w0; var = max(m2 / w0 - mu * mu, 1e-12); d = mu - p0
        kap = min(max(d / (var + d * d), 0.0), bet_clip / p0)
        lw += np.log1p(kap * (xi - p0)); out[k] = lw
        w0 = discount * w0 + 1; m1 = discount * m1 + xi; m2 = discount * m2 + xi * xi
    return out


def run_av_labelled_delayed(E, U, p0, alpha, b, lag_sampler, in_order=True, discount=0.90, bet_clip=0.5, seed=0):
    """AV-U-lab with reference results that arrive after a random laboratory turnaround (exploratory, D19).
    in_order=True: results are processed in sampling order, i.e. reference k is used once it and every earlier
    reference have arrived. The wealth sequence is then identical to the undelayed one, so validity is unchanged and
    only the alarm time moves. in_order=False: results are used in arrival order (valid when in-control outcomes are
    independent of each other; shown for contrast)."""
    R, T = E.shape; S = U < b; rng = np.random.default_rng(seed); alarm = np.full(R, -1); refs = np.full(R, -1.0)
    for r in range(R):
        tk = np.flatnonzero(S[r])
        if len(tk) == 0: continue
        arr = tk + lag_sampler(rng, len(tk))
        if in_order: proc = np.maximum.accumulate(arr); order = np.arange(len(tk))
        else: order = np.argsort(arr, kind="stable"); proc = arr[order]
        lw = av_lab_path(E[r, tk[order]], p0, discount, bet_clip)
        hit = np.flatnonzero(lw >= np.log(1 / alpha))
        if len(hit) and proc[hit[0]] < T: alarm[r] = int(proc[hit[0]]); refs[r] = hit[0] + 1
    return {"alarm": alarm, "refs_at_alarm": refs, "refs_total": S.sum(1).astype(float)}
