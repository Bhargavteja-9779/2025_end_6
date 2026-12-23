"""Loaders for OSSL v1.3 (VisNIR, MIR) and Eigenvector corn / tablet shoot-out data.
All spectra are returned on a common grid; each sample carries a grouping id used for leakage-free splits."""
import os, re
import numpy as np, pandas as pd, pyarrow.parquet as pq, scipy.io as sio
from ..utils import PATHS
from ..preprocessing.spectra import resample, qc_mask

GRIDS = {"visnir": np.arange(400, 2497, 4, dtype=float), "mir": np.arange(600, 4001, 4, dtype=float)}
TARGETS = {  # first existing column wins (harmonised OSSL names; reference method recorded in metadata)
    "soc": ["oc_usda.c729_w.pct", "oc_iso.10694_w.pct", "oc_usda.c1059_w.pct"],
    "clay": ["clay.tot_usda.a334_w.pct", "clay.tot_iso.11277_w.pct"],
    "ph": ["ph.h2o_usda.a268_index", "ph.h2o_iso.10390_index"],
}
# study 2 (PREREGISTRATION_2.md): candidate reference columns; the one with most non-missing values is used per library
TARGETS2 = {"soc": ["oc_usda.c729_w.pct", "oc_iso.10694_w.pct", "oc_usda.c1059_w.pct", "oc_wb1934_w.pct"],
            "clay": ["clay.tot_usda.a334_w.pct", "clay.tot_iso.11277_w.pct"], "ph": ["ph.h2o_usda.a268_index", "ph.h2o_iso.10390_index"],
            "n": ["n.tot_usda.a623_w.pct", "n.tot_iso.11261_w.pct"], "cec": ["cec_usda.a723_cmolc.kg", "cec_iso.11260_cmolc.kg"],
            "sand": ["sand.tot_usda.c60_w.pct", "sand.tot_usda.c405_w.pct", "sand.tot_iso.11277_w.pct"]}


def _spec_cols(names, kind):
    pat = re.compile(r"scan_visnir\.(\d+)_ref" if kind == "visnir" else r"scan_mir\.(\d+)_abs")
    cols = [(int(m.group(1)), n) for n in names if (m := pat.fullmatch(n))]
    cols.sort()
    return [c for _, c in cols], np.array([w for w, _ in cols], dtype=float)


def load_ossl(dataset: str, kind: str, prop: str, raw=None, col=None, coord_groups=False):
    """Return dict(X, y, groups, meta, wl) for one OSSL source dataset, spectra type and property.
    Rows without the property or failing QC are dropped."""
    raw = raw or os.path.join(PATHS["raw"], "ossl")
    f = os.path.join(raw, dataset, f"ossl_{kind}_v1.3.parquet")
    names = pq.ParquetFile(f).schema.names
    scols, wl = _spec_cols(names, kind)
    meta_cols = [c for c in names if not c.startswith("scan_") and not c.isdigit()]
    df = pd.read_parquet(f, columns=meta_cols + scols)
    lab = pd.read_parquet(os.path.join(raw, dataset, "ossl_soillab_v1.3.parquet"))
    tcol = col if col is not None else next((c for c in TARGETS[prop] if c in lab.columns), None)
    if tcol is None:
        raise KeyError(f"{dataset} has no column for {prop}")
    lab = lab[["id.layer_local_c", tcol]].dropna().drop_duplicates("id.layer_local_c")
    df = df.merge(lab, on="id.layer_local_c", how="inner")
    site_f = os.path.join(raw, dataset, "ossl_soilsite_v1.3.parquet")
    if dataset == "KSSL" and os.path.exists(site_f):
        site = pd.read_parquet(site_f, columns=["id.layer_local_c", "id.dataset.site_ascii_txt"]).drop_duplicates("id.layer_local_c")
        df = df.merge(site, on="id.layer_local_c", how="left")
        df["group"] = df["id.dataset.site_ascii_txt"].fillna(df["id.layer_local_c"]).astype(str)
    elif coord_groups and os.path.exists(site_f):   # study 3: sites = coordinates rounded to 0.01 degree
        site = pd.read_parquet(site_f, columns=["id.layer_local_c", "latitude.point_wgs84_dd", "longitude.point_wgs84_dd"]).drop_duplicates("id.layer_local_c")
        df = df.merge(site, on="id.layer_local_c", how="left")
        key = df["latitude.point_wgs84_dd"].round(2).astype(str) + "_" + df["longitude.point_wgs84_dd"].round(2).astype(str)
        df["group"] = key.where(df["latitude.point_wgs84_dd"].notna() & df["longitude.point_wgs84_dd"].notna(), df["id.layer_local_c"].astype(str))
    else:
        df["group"] = df["id.layer_local_c"].astype(str)
    X = df[scols].to_numpy(dtype=np.float64)
    keep = qc_mask(X, kind) & np.isfinite(df[tcol].to_numpy(dtype=float))
    df, X = df.loc[keep].reset_index(drop=True), X[keep]
    Xg = resample(X, wl, GRIDS[kind])
    meta = df[[c for c in df.columns if c not in scols]].copy()
    meta["dataset"] = dataset; meta["ref_method"] = tcol
    return {"X": Xg, "y": df[tcol].to_numpy(dtype=float), "groups": df["group"].to_numpy(), "meta": meta, "wl": GRIDS[kind]}


def _ev(obj):
    return np.asarray(obj.data, dtype=np.float64)


def load_corn(raw=None):
    raw = raw or os.path.join(PATHS["raw"], "eigenvector")
    d = sio.loadmat(os.path.join(raw, "corn.mat"), squeeze_me=True, struct_as_record=False)
    wl = np.asarray(np.ravel(d["m5spec"].axisscale)[2], dtype=float) if np.size(np.ravel(d["m5spec"].axisscale)[2]) else np.arange(1100, 2500, 2.0)
    Y = _ev(d["propvals"]); props = ["moisture", "oil", "protein", "starch"]
    return {inst: {"X": _ev(d[f"{inst}spec"]), "Y": Y, "props": props, "groups": np.arange(len(Y)).astype(str), "wl": wl} for inst in ["m5", "mp5", "mp6"]}


def load_tablets(raw=None):
    raw = raw or os.path.join(PATHS["raw"], "eigenvector")
    d = sio.loadmat(os.path.join(raw, "nir_shootout_2002.mat"), squeeze_me=True, struct_as_record=False)
    out = {}
    for part in ["calibrate", "validate", "test"]:
        Y = _ev(d[f"{part}_Y"])[:, 2]   # column 3 = assay (active ingredient, mg)
        for inst in (1, 2):
            out[(part, inst)] = {"X": _ev(d[f"{part}_{inst}"]), "y": Y, "groups": np.array([f"{part}{i}" for i in range(len(Y))])}
    return out


def load_mango(raw=None, wl_min=684, wl_max=990):
    """Mango dry matter (Mendeley Data 10.17632/46htwnp833 v4, CC BY 4.0). Rows with outlier_flag_1 == 0;
    684-990 nm on the native 3-nm grid. Returns X, y, groups (harvest lot), meta (season, instrument, date)."""
    raw = raw or os.path.join(PATHS["raw"], "mango")
    f = os.path.join(raw, "MangoDMC_NIR_Data_v4.csv")
    head = pd.read_csv(f, nrows=0).columns
    wl = np.array([int(c) for c in head if c.isdigit() and wl_min <= int(c) <= wl_max]); wcols = [str(w) for w in wl]
    mcols = ["outlier_flag_1", "season", "instrument", "population", "date", "reference_no", "dry_matter", "region", "physio_stage", "temp"]
    df = pd.read_csv(f, usecols=mcols + wcols, dtype={c: str for c in mcols}, low_memory=False)
    df = df[df.outlier_flag_1 == "0"].reset_index(drop=True)
    X = df[wcols].to_numpy(float); y = df["dry_matter"].astype(float).to_numpy()
    ok = np.isfinite(X).all(1) & np.isfinite(y); df, X, y = df[ok].reset_index(drop=True), X[ok], y[ok]
    meta = df[mcols].copy(); meta["season"] = meta.season.astype(int); meta["instrument"] = meta.instrument.astype(int)
    meta["date"] = pd.to_datetime(meta["date"], errors="coerce", format="%Y-%m-%d")
    return {"X": X, "y": y, "groups": df["population"].astype(str).to_numpy(), "meta": meta, "wl": wl.astype(float)}