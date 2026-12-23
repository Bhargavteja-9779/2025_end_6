"""Summary metrics: false-alarm rates (Clopper-Pearson CI), power, detection delay, restricted mean delay,
reference analyses to detection."""
import numpy as np, pandas as pd
from scipy.stats import beta


def clopper_pearson(k, n, level=0.95):
    a = 1 - level
    lo = beta.ppf(a / 2, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(1 - a / 2, k + 1, n - k) if k < n else 1.0
    return lo, hi


def per_rep_change(df):
    """Add per-replication change-stream quantities."""
    d = df.copy()
    pre, post = d["pre"], d["post"]
    d["false_alarm_pre"] = (d["alarm"] >= 0) & (d["alarm"] < pre)
    d["detected"] = (d["alarm"] >= pre)
    d["delay"] = np.where(d["detected"], d["alarm"] - pre + 1, np.nan)
    d["delay_capped"] = np.where(d["false_alarm_pre"], np.nan, np.where(d["detected"], d["alarm"] - pre + 1, post))
    d["refs_to_detect"] = np.where(d["detected"], d["refs_at_alarm"] - d["refs_mark"], np.nan)
    return d


def summarize_change(df, keys=("scenario", "method")):
    d = per_rep_change(df); out = []
    for k, g in d.groupby(list(keys)):
        n = len(g); fa = int(g["false_alarm_pre"].sum()); lo, hi = clopper_pearson(fa, n)
        ok = g[~g["false_alarm_pre"]]; det = ok["detected"].mean() if len(ok) else np.nan
        out.append(dict(zip(keys, k if isinstance(k, tuple) else (k,)), n=n, fa_pre=fa / n, fa_pre_lo=lo, fa_pre_hi=hi,
                        power=det, power_lo=clopper_pearson(int(ok["detected"].sum()), len(ok))[0] if len(ok) else np.nan,
                        power_hi=clopper_pearson(int(ok["detected"].sum()), len(ok))[1] if len(ok) else np.nan,
                        delay_median=float(np.nanmedian(ok["delay"])) if ok["detected"].any() else np.nan,
                        delay_q25=float(np.nanquantile(ok["delay"], .25)) if ok["detected"].any() else np.nan,
                        delay_q75=float(np.nanquantile(ok["delay"], .75)) if ok["detected"].any() else np.nan,
                        rmd=float(ok["delay_capped"].mean()) if len(ok) else np.nan,
                        refs_to_detect_median=float(np.nanmedian(ok["refs_to_detect"])) if ok["detected"].any() else np.nan,
                        refs_total_mean=float(g["refs_total"].mean()), sec_per_stream=float(g["sec"].mean())))
    return pd.DataFrame(out)


def summarize_null(df, keys=("scenario", "method")):
    out = []
    for k, g in df.groupby(list(keys)):
        n = len(g); fa = int((g["alarm"] >= 0).sum()); lo, hi = clopper_pearson(fa, n)
        out.append(dict(zip(keys, k if isinstance(k, tuple) else (k,)), n=n, fa=fa / n, fa_lo=lo, fa_hi=hi, refs_total_mean=float(g["refs_total"].mean())))
    return pd.DataFrame(out)
