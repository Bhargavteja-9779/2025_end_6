"""Price of horizon-free validity (synthetic, Bernoulli): (a) false-alarm probability of horizon-calibrated Bernoulli
CUSUM when the deployment outlasts its design horizon; (b) detection delay of CUSUM calibrated for horizons
T_design in {2000, 10000, 50000} vs the horizon-free AV test, at equal budget."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd
from avopv.monitoring.eprocess import run_av
from avopv.monitoring import baselines as bl
from avopv.utils import PATHS, ensure_dirs

def cusum_max_on_stream(E, S, p0, p1):
    return bl.bernoulli_cusum_stat(E, S, p0, p1)

def main(quick=False):
    ensure_dirs(); rng = np.random.default_rng(11)
    p0, alpha, b, q_in = 0.10, 0.05, 0.05, 0.05
    Rcal = 2000 if quick else 10000; Rnull = 200 if quick else 1000; Rdet = 200 if quick else 1000
    hs = {}
    for Td in (2000, 10000, 50000):   # calibrate at the ATP boundary p = p0 (worst case in-control)
        # simulate only sampled indicators: number of labels ~ Bin(Td, b); CUSUM only moves on labels
        nl = rng.binomial(Td, b, size=Rcal); L = nl.max()
        E = (rng.random((Rcal, L)) < p0).astype(np.int8); S = np.arange(L)[None, :] < nl[:, None]
        mx = bl.bernoulli_cusum_stat(E, S, p0, 2 * p0).max(1)
        hs[Td] = float(np.quantile(mx, 1 - alpha, method="higher"))
    rows = []
    # (a) false alarms over long in-control deployments at the ATP boundary (p = p0) and at q_in = 0.05
    for q in (p0, q_in):
        Tlong = 50000; nl = rng.binomial(Tlong, b, size=Rnull); L = nl.max()
        E = (rng.random((Rnull, L)) < q).astype(np.int8); S = np.arange(L)[None, :] < nl[:, None]
        path = bl.bernoulli_cusum_stat(E, S, p0, 2 * p0)
        # map label index -> stream time ~ label_index / b  (expected); report FA within label counts for horizons
        for Td, h in hs.items():
            for Th in (2000, 10000, 50000):
                k = int(Th * b); fa = np.mean(path[:, :k].max(1) >= h)
                rows.append(dict(part="false_alarm", q_in=q, method=f"CUSUM(T_design={Td})", horizon=Th, value=fa))
        # AV test (uniform, IPW, discounted aGRAPA gamma=0.9) on equivalent stream: build full stream for Th=50000 in chunks
        T = 50000; Ef = (rng.random((Rnull, T)) < q).astype(np.int8); U = rng.random((Rnull, T))
        r = run_av(Ef, np.full((Rnull, T), .1), U, p0, alpha, b, policy="uniform", discount=0.9)
        for Th in (2000, 10000, 50000):
            rows.append(dict(part="false_alarm", q_in=q, method="AV-U (test, horizon-free)", horizon=Th, value=float(np.mean((r["alarm"] >= 0) & (r["alarm"] < Th)))))
    # (b) detection delay after change at t=500 (in-control q_in) for p1 values
    for p1 in (0.15, 0.2, 0.3, 0.5):
        pre, post = 500, 3000; T = pre + post
        E = (rng.random((Rdet, T)) < q_in).astype(np.int8); E[:, pre:] = rng.random((Rdet, post)) < p1
        U = rng.random((Rdet, T)); S = U < b
        path = bl.bernoulli_cusum_stat(E, S, p0, 2 * p0)
        for Td, h in hs.items():
            a, _ = bl.first_cross(path, h); ok = ~((a >= 0) & (a < pre))
            rows.append(dict(part="delay", p1=p1, method=f"CUSUM(T_design={Td})", value=float(np.mean(np.where(a >= pre, a - pre + 1, post)[ok]))))
        for gam in (0.9, 0.98):
            r = run_av(E, np.full((Rdet, T), .1), U, p0, alpha, b, policy="uniform", discount=gam)
            a = r["alarm"]; ok = ~((a >= 0) & (a < pre))
            rows.append(dict(part="delay", p1=p1, method=f"AV-U (test, gamma={gam})", value=float(np.mean(np.where(a >= pre, a - pre + 1, post)[ok]))))
        r = run_av(E, np.full((Rdet, T), .1), U, p0, alpha, b, policy="uniform", discount=0.8, mode="detector")
        a = r["alarm"]; ok = ~((a >= 0) & (a < pre))
        rows.append(dict(part="delay", p1=p1, method="AV-U (detector, gamma=0.8)", value=float(np.mean(np.where(a >= pre, a - pre + 1, post)[ok]))))
    df = pd.DataFrame(rows); df.to_csv(os.path.join(PATHS["results"], "horizon_synthetic.csv"), index=False)
    print(pd.Series(hs)); print(df[df.part == "false_alarm"].pivot_table(index=["q_in", "method"], columns="horizon", values="value").round(3))
    print(df[df.part == "delay"].pivot_table(index="method", columns="p1", values="value").round(0))

if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
