"""AV-OPV for routine use: plan the reference budget, draw the random reference schedule, and update the monitor.

  python avopv_monitor.py plan   --p0 0.10 --p1 0.30 --alpha 0.05 --budget 0.05
  python avopv_monitor.py draw   --n 2000 --budget 0.05 --seed 12345 --out schedule.csv
  python avopv_monitor.py update --data results.csv --lam 20.4 --p0 0.10 --alpha 0.05 --out monitor.csv

`update` reads a CSV with one row per routine sample, in the order the samples were measured:
  sample      any identifier
  prediction  calibration prediction
  reference   reference result (empty when the sample was not selected)
The rows with a reference result must be a *random* selection made in advance with a known, constant probability
(for example by `draw`); a fixed schedule or a selection by the analyst voids the guarantee. Reference results are used
in sampling order: if a result is late, wait for it before using later ones.
Output columns: exceed (1 if |prediction - reference| > lam), log_wealth, wealth, anytime_p (= 1 / running max of the
wealth) and alarm (1 from the first sample at which the wealth reaches 1/alpha). The false-alarm probability is at most
alpha for any number of samples, provided the in-control exceedance probability is at most p0.
"""
import argparse, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from avopv.monitoring.eprocess import av_lab_path


def kl(p, q): return p * np.log(p / q) + (1 - p) * np.log((1 - p) / (1 - q))


def plan(p0, p1, alpha, budget):
    lo = np.log(1 / alpha) / kl(p1, p0)
    return {"bound_references": lo, "expected_references_low": 2 * lo, "expected_references_high": 4 * lo,
            "expected_samples_low": 2 * lo / budget, "expected_samples_high": 4 * lo / budget}


def draw(n, budget, seed):
    rng = np.random.default_rng(seed); u = rng.random(n)
    return pd.DataFrame({"sample": np.arange(1, n + 1), "u": u, "take_reference": (u < budget).astype(int)})


def update(df, lam, p0, alpha, discount=0.90, bet_clip=0.5):
    df = df.copy(); ref = df["reference"].notna().to_numpy()
    e = (np.abs(df["prediction"].to_numpy(float) - df["reference"].to_numpy(float)) > lam).astype(float)
    lw_ref = av_lab_path(e[ref], p0, discount, bet_clip)
    full = np.full(len(df), np.nan); full[ref] = lw_ref
    lw = pd.Series(full).ffill().fillna(0.0).to_numpy()  # wealth is constant between reference results
    df["exceed"] = np.where(ref, e, np.nan); df["log_wealth"] = lw; df["wealth"] = np.exp(lw)
    df["anytime_p"] = np.minimum(1.0, 1.0 / np.maximum.accumulate(np.exp(lw)))
    df["alarm"] = (np.maximum.accumulate(lw) >= np.log(1 / alpha)).astype(int)
    return df


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("plan"); a.add_argument("--p0", type=float, required=True); a.add_argument("--p1", type=float, required=True)
    a.add_argument("--alpha", type=float, default=0.05); a.add_argument("--budget", type=float, required=True)
    d = sp.add_parser("draw"); d.add_argument("--n", type=int, required=True); d.add_argument("--budget", type=float, required=True)
    d.add_argument("--seed", type=int, required=True); d.add_argument("--out", required=True)
    u = sp.add_parser("update"); u.add_argument("--data", required=True); u.add_argument("--lam", type=float, required=True)
    u.add_argument("--p0", type=float, required=True); u.add_argument("--alpha", type=float, default=0.05); u.add_argument("--out", required=True)
    x = ap.parse_args()
    if x.cmd == "plan":
        r = plan(x.p0, x.p1, x.alpha, x.budget)
        print(f"Lower bound for any valid monitor: {r['bound_references']:.0f} reference analyses after the change.")
        print(f"Plan for {r['expected_references_low']:.0f}-{r['expected_references_high']:.0f} references, i.e. "
              f"{r['expected_samples_low']:.0f}-{r['expected_samples_high']:.0f} routine samples at budget {x.budget:g}.")
    elif x.cmd == "draw":
        draw(x.n, x.budget, x.seed).to_csv(x.out, index=False); print(f"wrote {x.out}")
    else:
        out = update(pd.read_csv(x.data), x.lam, x.p0, x.alpha); out.to_csv(x.out, index=False)
        first = out.index[out.alarm == 1]
        print(f"{int(out.reference.notna().sum())} reference results; current wealth {out.wealth.iloc[-1]:.3g}; anytime p-value {out.anytime_p.iloc[-1]:.3g}")
        print("ALARM at sample " + str(out["sample"].iloc[first[0]]) if len(first) else "No alarm: the requirement has not been shown to fail.")


if __name__ == "__main__":
    main()
