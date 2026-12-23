"""Spectral pre-processing: resampling to a common grid, SNV, Savitzky-Golay derivative, quality control."""
import numpy as np
from scipy.signal import savgol_filter


def resample(X, grid_from, grid_to):
    """Linear interpolation of each spectrum from grid_from to grid_to (both ascending)."""
    X = np.asarray(X, dtype=np.float64)
    return np.vstack([np.interp(grid_to, grid_from, x) for x in X]) if len(X) else np.empty((0, len(grid_to)))


def snv(X):
    X = np.asarray(X, dtype=np.float64)
    mu = X.mean(axis=1, keepdims=True); sd = X.std(axis=1, keepdims=True)
    sd[sd == 0] = 1.0
    return (X - mu) / sd


def sg_deriv(X, window=11, order=2, deriv=1):
    return savgol_filter(X, window_length=window, polyorder=order, deriv=deriv, axis=1)


def preprocess(X, window=11, order=2):
    """Fixed a-priori pipeline (pre-registered): SNV followed by Savitzky-Golay first derivative."""
    return sg_deriv(snv(X), window=window, order=order, deriv=1)


def qc_mask(X, kind):
    """Quality control rule applied identically to all domains: finite values; reflectance strictly inside (0,1) for
    VisNIR (saturated/clipped spectra removed); finite absorbance for MIR/NIR."""
    X = np.asarray(X)
    m = np.isfinite(X).all(axis=1)
    if kind == "visnir":
        m &= (X > 0).all(axis=1) & (X < 0.999).all(axis=1)
    return m
