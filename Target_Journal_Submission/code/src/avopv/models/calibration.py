"""PLS calibration with grouped-CV latent-variable selection (one-SE rule), chemometric diagnostics (Hotelling T2,
Q-residual), bagged-PLS prediction spread, and an alternative non-linear model (HistGradientBoosting on PCA scores)."""
import numpy as np
from sklearn.cross_decomposition import PLSRegression
from sklearn.model_selection import GroupKFold
from sklearn.decomposition import PCA
from sklearn.ensemble import HistGradientBoostingRegressor

TRANSFORMS = {"log1p": (np.log1p, np.expm1), "none": (lambda v: v, lambda v: v)}


def _pls_path_predict(pls, X, kmax):
    """Predictions for 1..kmax components from one fitted PLS (scale=False): yhat_k = (X - xbar) R_k Q_k^T + ybar."""
    Xc = X - pls._x_mean
    T = Xc @ pls.x_rotations_[:, :kmax]                    # n x kmax
    q = pls.y_loadings_[0, :kmax]                          # kmax
    return pls._y_mean[0] + np.cumsum(T * q, axis=1)        # n x kmax (column k-1 -> k components)


class PLSCalibration:
    def __init__(self, max_lv=25, cv_folds=5, transform="none", n_bags=10, seed=0):
        self.max_lv, self.cv_folds, self.transform, self.n_bags, self.seed = max_lv, cv_folds, transform, n_bags, seed

    def _fit_pls(self, X, y, k):
        return PLSRegression(n_components=k, scale=False).fit(X, y)

    def select_lv(self, X, yt, groups):
        kmax = min(self.max_lv, X.shape[1], X.shape[0] - X.shape[0] // self.cv_folds - 1)
        sq = np.zeros((len(yt), kmax))
        for tr, te in GroupKFold(n_splits=self.cv_folds).split(X, yt, groups):
            p = self._fit_pls(X[tr], yt[tr], kmax)
            sq[te] = (_pls_path_predict(p, X[te], kmax) - yt[te, None]) ** 2
        folds = np.zeros(len(yt), int)
        for f, (_, te) in enumerate(GroupKFold(n_splits=self.cv_folds).split(X, yt, groups)): folds[te] = f
        fold_mse = np.vstack([sq[folds == f].mean(0) for f in range(self.cv_folds)])   # folds x kmax
        mse = fold_mse.mean(0); se = fold_mse.std(0, ddof=1) / np.sqrt(self.cv_folds)
        kbest = int(np.argmin(mse))
        k1se = int(np.argmax(mse <= mse[kbest] + se[kbest]))          # smallest k within one SE
        self.cv_rmse_ = np.sqrt(mse); self.kmax_ = kmax
        return k1se + 1

    def fit(self, X, y, groups):
        f, _ = TRANSFORMS[self.transform]
        yt = f(y)
        self.n_lv_ = self.select_lv(X, yt, groups)
        self.pls_ = self._fit_pls(X, yt, self.n_lv_)
        T = (X - self.pls_._x_mean) @ self.pls_.x_rotations_
        self.t_var_ = T.var(axis=0, ddof=1)
        rng = np.random.default_rng(self.seed)
        ug = np.unique(groups); self.bags_ = []
        for b in range(self.n_bags):                       # group bootstrap
            sel = rng.choice(ug, size=len(ug), replace=True)
            idx = np.concatenate([np.flatnonzero(groups == g) for g in sel]) if len(ug) < 2000 else \
                np.flatnonzero(np.isin(groups, sel))
            self.bags_.append(self._fit_pls(X[idx], yt[idx], self.n_lv_))
        # out-of-group predictions on the calibration set (for proxy training)
        self.oof_ = np.zeros(len(y)); self.oof_diag_ = np.zeros((len(y), 3))
        for tr, te in GroupKFold(n_splits=self.cv_folds).split(X, yt, groups):
            sub = PLSCalibration(self.max_lv, self.cv_folds, self.transform, n_bags=3, seed=self.seed + 1)
            sub.n_lv_ = self.n_lv_; sub.pls_ = sub._fit_pls(X[tr], yt[tr], self.n_lv_)
            Tt = (X[tr] - sub.pls_._x_mean) @ sub.pls_.x_rotations_; sub.t_var_ = Tt.var(0, ddof=1)
            r2 = np.random.default_rng(self.seed + 7); ugt = np.unique(groups[tr]); sub.bags_ = []
            for _ in range(3):
                s = r2.choice(ugt, len(ugt), replace=True); ii = np.flatnonzero(np.isin(groups[tr], s))
                sub.bags_.append(sub._fit_pls(X[tr][ii], yt[tr][ii], self.n_lv_))
            self.oof_[te] = sub.predict(X[te]); self.oof_diag_[te] = sub.diagnostics(X[te])
        return self

    def predict(self, X):
        _, finv = TRANSFORMS[self.transform]
        return finv(self.pls_.predict(X).ravel())

    def diagnostics(self, X):
        """Columns: Hotelling T2 (score space), Q residual (squared spectral residual), bagged prediction spread."""
        Xc = X - self.pls_._x_mean
        T = Xc @ self.pls_.x_rotations_
        t2 = (T ** 2 / self.t_var_).sum(1)
        q = ((Xc - T @ self.pls_.x_loadings_.T) ** 2).sum(1)
        _, finv = TRANSFORMS[self.transform]
        bp = np.vstack([finv(b.predict(X).ravel()) for b in self.bags_])
        return np.column_stack([t2, q, bp.std(0)])


class HGBCalibration(PLSCalibration):
    """Robustness model: gradient-boosted trees on 30 PCA scores; diagnostics from the PCA model."""
    def __init__(self, n_pc=30, transform="none", n_bags=5, seed=0, cv_folds=5):
        super().__init__(transform=transform, n_bags=n_bags, seed=seed, cv_folds=cv_folds); self.n_pc = n_pc

    def _model(self, s):
        return HistGradientBoostingRegressor(max_iter=300, learning_rate=0.08, random_state=s)

    def fit(self, X, y, groups):
        f, _ = TRANSFORMS[self.transform]; yt = f(y)
        self.pca_ = PCA(self.n_pc, random_state=self.seed).fit(X); S = self.pca_.transform(X)
        self.t_var_ = S.var(0, ddof=1); self.m_ = self._model(self.seed).fit(S, yt); self.n_lv_ = self.n_pc
        rng = np.random.default_rng(self.seed); ug = np.unique(groups); self.bags_ = []
        for b in range(self.n_bags):
            ii = np.flatnonzero(np.isin(groups, rng.choice(ug, len(ug), replace=True)))
            self.bags_.append(self._model(self.seed + b + 1).fit(S[ii], yt[ii]))
        self.oof_ = np.zeros(len(y)); self.oof_diag_ = np.zeros((len(y), 3))
        for tr, te in GroupKFold(n_splits=self.cv_folds).split(X, yt, groups):
            sub = HGBCalibration(self.n_pc, self.transform, n_bags=2, seed=self.seed + 1).fit_simple(X[tr], yt[tr], groups[tr])
            self.oof_[te] = sub.predict(X[te]); self.oof_diag_[te] = sub.diagnostics(X[te])
        return self

    def fit_simple(self, X, yt, groups):
        self.pca_ = PCA(self.n_pc, random_state=self.seed).fit(X); S = self.pca_.transform(X)
        self.t_var_ = S.var(0, ddof=1); self.m_ = self._model(self.seed).fit(S, yt)
        rng = np.random.default_rng(self.seed); ug = np.unique(groups)
        self.bags_ = [self._model(self.seed + b + 1).fit(S[ii], yt[ii]) for b in range(self.n_bags)
                      for ii in [np.flatnonzero(np.isin(groups, rng.choice(ug, len(ug), replace=True)))]]
        return self

    def predict(self, X):
        _, finv = TRANSFORMS[self.transform]; return finv(self.m_.predict(self.pca_.transform(X)))

    def diagnostics(self, X):
        S = self.pca_.transform(X); t2 = (S ** 2 / self.t_var_).sum(1)
        q = ((X - self.pca_.inverse_transform(S)) ** 2).sum(1)
        _, finv = TRANSFORMS[self.transform]
        bp = np.vstack([finv(b.predict(S)) for b in self.bags_])
        return np.column_stack([t2, q, bp.std(0)])
