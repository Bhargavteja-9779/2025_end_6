"""Synthetic design study (no real data): choose the betting rule for test mode and detector mode among pre-specified
candidates, on Bernoulli streams with in-control rate 0.05 < p0 = 0.10, budget 0.05, uniform sampling.
Criterion: mean restricted delay (cap 1500) over post-change rates, subject to empirical false alarm <= alpha.
Note on detector mode: e-CUSUM guarantees ARL >= 1/alpha, not P(ever FA) <= alpha; it is reported separately."""
import os, sys, itertools, yaml
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd
from avopv.monitoring.eprocess import run_av
from avopv.utils import PATHS, ensure_dirs

def main(R=1000, seed=7, quick=False):
    ensure_dirs(); R = 100 if quick else R
    p0, alpha, b, q0, post = 0.10, 0.05, 0.05, 0.05, 1500
    cands = [("agrapa_disc", g) for g in (0.5, 0.8, 0.9, 0.95, 0.98)] + [("agrapa_cum", None), ("mixture", None), ("hedge", None)]
    rows = []
    rng = np.random.default_rng(seed)
    for pre in (500, 5000):
        for p1 in (None, 0.15, 0.2, 0.3, 0.5, 0.8):
            T = pre + post
            E = (rng.random((R, T)) < q0).astype(np.int8)
            if p1 is not None: E[:, pre:] = rng.random((R, post)) < p1
            U = rng.random((R, T)); g = np.full((R, T), 0.1)
            for (bet, gam), mode in itertools.product(cands, ("test", "detector")):
                if mode == "detector" and bet == "mixture": continue
                kw = dict(policy="uniform", estimator="ipw", bet=bet, mode=mode)
                if gam is not None: kw["discount"] = gam
                r = run_av(E, g, U, p0, alpha, b, **kw)
                a = r["alarm"]; fa = np.mean((a >= 0) & (a < pre))
                ok = ~((a >= 0) & (a < pre)); dl = np.where(a >= pre, a - pre + 1, post)[ok]
                rows.append(dict(pre=pre, p1=p1 if p1 else 0.0, bet=bet, gamma=gam, mode=mode, fa_pre=fa, rmd=float(dl.mean()) if p1 else np.nan,
                                 power=float(np.mean(a[ok] >= pre)) if p1 else np.nan))
    df = pd.DataFrame(rows); out = os.path.join(PATHS["results"], "design_study_synthetic.csv"); df.to_csv(out, index=False)
    s = df[df.p1 > 0].groupby(["mode", "bet", "gamma"], dropna=False).agg(rmd=("rmd", "mean"), power=("power", "mean")).reset_index()
    f = df[df.p1 == 0].groupby(["mode", "bet", "gamma"], dropna=False).fa_pre.max().rename("max_null_fa").reset_index()
    s = s.merge(f, on=["mode", "bet", "gamma"]); s.to_csv(os.path.join(PATHS["results"], "design_study_synthetic_summary.csv"), index=False)
    print(s.sort_values(["mode", "rmd"]).to_string())

if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
