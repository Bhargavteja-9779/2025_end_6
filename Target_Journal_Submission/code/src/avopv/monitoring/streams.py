"""Deployment streams built from scenario pools, with common random numbers across monitors."""
import numpy as np


def make_streams(n_in, n_tgt, R, pre, post, seed, replace_in=None, replace_tgt=None):
    """Return index arrays (R x (pre+post)) into the concatenation [indomain pool, target pool].
    Sampling is without replacement when the pool is large enough (unless forced), with replacement otherwise."""
    rng = np.random.default_rng(seed)
    ri = (n_in < pre) if replace_in is None else replace_in
    rt = (n_tgt < post) if replace_tgt is None else replace_tgt
    idx = np.empty((R, pre + post), dtype=np.int64)
    for r in range(R):
        a = rng.choice(n_in, pre, replace=ri) if pre else np.empty(0, np.int64)
        b = (n_in + rng.choice(n_tgt, post, replace=rt)) if post else np.empty(0, np.int64)
        idx[r] = np.concatenate([a, b])
    U = rng.random((R, pre + post))          # sampling uniforms (shared by all monitors)
    theta = rng.random((R, pre + post))      # smoothing variates for conformal p-values
    return idx, U, theta


def gather(pools, idx, field):
    v = np.concatenate([pools["indomain"][field], pools["target"][field]])
    return v[idx]
