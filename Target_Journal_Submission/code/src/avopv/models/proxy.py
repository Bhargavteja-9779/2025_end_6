"""Exceedance proxy g(x) = P(|error| > lambda | diagnostics), fitted on calibration-domain out-of-group residuals only."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

FEATURES = {"all": [0, 1, 2, 3], "t2": [0], "q": [1], "spread": [2], "t2q": [0, 1]}


def features(diag, yhat):
    """log T2, log Q, log spread, predicted value."""
    eps = 1e-12
    return np.column_stack([np.log(diag[:, 0] + eps), np.log(diag[:, 1] + eps), np.log(diag[:, 2] + eps), yhat])


class ExceedanceProxy:
    def __init__(self, subset="all", C=1.0):
        self.cols = FEATURES[subset]; self.C = C

    def fit(self, F, exceed):
        exceed = np.asarray(exceed).astype(int)
        if exceed.min() == exceed.max():         # degenerate: constant rate
            # degenerate (all 0 or all 1): smoothed constant rate (k + 0.5)/(n + 1), never exactly 0 or 1
            self.const_ = float((exceed.sum() + 0.5) / (len(exceed) + 1.0)); return self
        self.const_ = None
        self.m_ = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(F[:, self.cols], exceed)
        return self

    def predict(self, F):
        if self.const_ is not None: return np.full(len(F), self.const_)
        return np.clip(self.m_.predict_proba(F[:, self.cols])[:, 1], 1e-4, 1 - 1e-4)
