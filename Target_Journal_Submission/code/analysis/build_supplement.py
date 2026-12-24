"""Builds the Supplementary material (Appendix A) from result files: notes S1-S4 and Tables S1-S17.
Every number is read from tables/*.csv or results/*.json; nothing is typed by hand. Exports Markdown, DOCX and PDF."""
import os, sys, re, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
import pandas as pd
from avopv.utils import PATHS
import build_manuscript as bm

SUB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
T = PATHS["tables"]; MS = os.path.join(SUB, "manuscript")
TITLE = open(os.path.join(MS, "manuscript_template.md")).read().split('title: "')[1].split('"')[0]


def tab(name, cols=None, rename=None, ff=3, query=None, fmt=None, transpose=False):
    """Markdown table from tables/<name>.csv. ff: default decimals; fmt: {column: decimals}; missing values shown as '–'."""
    d = pd.read_csv(os.path.join(T, name + ".csv"))
    if query: d = d.query(query)
    if cols: d = d[cols]
    fmt = fmt or {}
    for c in d.columns:
        if pd.api.types.is_float_dtype(d[c]):
            k = fmt.get(c, ff); d[c] = d[c].map(lambda v, k=k: "–" if pd.isna(v) else f"{v:,.{k}f}")
    d = d.fillna("–")
    if rename: d = d.rename(columns=rename)
    if transpose: d = d.set_index(d.columns[0]).T.reset_index().rename(columns={"index": ""})
    num = re.compile(r"^[-–]?[\d,]*\.?\d*$|^–$")
    al = tuple("right" if d[c].astype(str).map(lambda v: bool(num.match(v))).all() else "left" for c in d.columns)
    return d.to_markdown(index=False, disable_numparse=True, colalign=al)


def body(path, drop_title=True):
    s = open(path).read().strip()
    if drop_title and s.startswith("#"): s = s.split("\n", 1)[1].strip()
    s = re.sub(r"^#{1,6} ", "#### ", s, flags=re.M)
    s = re.sub(r"(?m)^(?!\|)(.+)\n(?=\|)", r"\1\n\n", s)   # a Markdown table needs a blank line before it
    return re.sub(r"(?m)^(?!- |\s)(.+)\n(?=- )", r"\1\n\n", s)   # and so does a list


TABLES = [
    ("table_validity_pooled", "False-alarm rates at the boundary of H0 over 2,000 samples, pooled over units (study 1, Exp-V). fa_pooled: alarms / streams; ci: Clopper–Pearson 95 % interval.", None, None, 4, None),
    ("table_long_horizon_pooled", "False-alarm rates over long in-control deployments (study 1, Exp-H), by horizon.", None, None, 4, None),
    ("table_main_tests", "Primary comparison (study 1, Exp-M, b = 0.05): AV-A against each baseline over the harmful units. Differences are RMD(AV-A) − RMD(comparator) in samples; HL, Hodges–Lehmann estimate with bootstrap 95 % interval; Holm-adjusted two-sided Wilcoxon signed-rank p.",
     ["comparator", "n_scenarios", "n_ref_better", "n_ties", "n_ref_worse", "hl_diff", "hl_ci_lo", "hl_ci_hi", "rank_biserial", "holm_p"], None, 3, None),
    ("table_main_rmd", "Restricted mean delay (samples, capped at 1,500) per unit and monitor (study 1, Exp-M, b = 0.05). rate_tgt: exceedance rate of the target pool.", None, None, 0, {"fmt": {"rate_tgt": 3}}),
    ("table_specificity", "Benign and near-boundary units (study 1): pre-change false-alarm rate (fa_pre), post-change alarm probability (power) and probability of any alarm (alarm_any).",
     ["scenario", "method", "fa_pre", "power", "alarm_any"], None, 3, None),
    ("table_budget", "Effect of the reference budget b (study 1, Exp-B): mean RMD and power over harmful units, maximum pre-change false-alarm rate, mean number of references per stream.", None, None, 3, None),
    ("table_error_analysis", "Error analysis per unit (study 1, Exp-E). bias_over_lambda and sd_over_lambda: mean and SD of target errors relative to λ; rate_after_bias_removal: exceedance rate after subtracting the mean bias; proxy_auc: AUC of the exceedance proxy on the target pool; var_ratio: variance of the adaptive relative to the uniform IPW estimator (proxy and oracle).",
     ["unit", "rate_tgt", "bias_over_lambda", "sd_over_lambda", "rate_after_bias_removal", "proxy_auc", "var_ratio_adaptive", "var_ratio_oracle"], None, 3, None),
    ("table_x_temporal_pooled", "Real scan-date order (Exp-X3, exploratory): alarm rates over 2,000-scan windows of the KSSL vis-NIR in-domain pools and the S01 target pool, chronological versus random order.", None, None, 3, None),
    ("table_x_planning", "Planning (Exp-X4, exploratory): reference analyses to alarm after a change to p1, against the lower bound for any valid monitor (bound_any_test) and the IPW bound (bound_ipw); eff_any = bound / observed mean.", None, None, 2, {"fmt": {"b": 2, "p1": 2}}),
    ("table_multiproperty", "Four corn properties monitored jointly (Exp-R): family-wise false-alarm rate (fwer) at the boundary and detection after instrument transfer, with the K/α threshold.", None, None, 3, None),
    ("table_rep_units", "Study 2 units (pre-registered): calibration and target library, sizes, in-domain and target exceedance rates, and mean RMD (samples) of AV-U-lab, B4-50k and B9 in harmful units.",
     ["unit", "label", "n_cal", "n_tgt", "rate_in", "rate_tgt", "harmful", "AV-U-lab", "B4-cusum-50k", "B9-PR-CMEB"], None, 3, {"fmt": {"AV-U-lab": 0, "B4-cusum-50k": 0, "B9-PR-CMEB": 0}}),
    ("table_rep3_units", "Study 3 units (pre-registered): part, source and target, sizes and exceedance rates. harmful: target exceedance rate > p0.",
     ["unit", "part", "label", "n_cal", "n_tgt", "rate_in", "rate_tgt", "harmful"], None, 3, None),
    ("table_rep3_chrono_strata", "Study 3, mango in real scan order (S6; stratification exploratory, D18): alarm rates over 2,000-spectrum windows with and without a stretch of 200 consecutive spectra exceeding λ in more than 2p0 of cases.", None, None, 3, None),
    ("table_x_delay", "Late reference results (Exp-X6, exploratory, D19), AV-U-lab on the study-1 units: mean RMD over harmful units, maximum pre-change false-alarm rate and boundary false-alarm rate (2,000 samples) with Clopper–Pearson interval. Lags in samples; '-arrival': results used in order of arrival.", None, None, 4, {"fmt": {"rmd_harmful": 0}}),
    ("table_x_refnoise", "Noisier reference laboratory (Exp-X7, exploratory, D20): reference noise SD = k × SD of validation errors; in-control exceedance rate and AV-U-lab alarm rate over 2,000 samples (mean and maximum over the 21 units); n_over_p0: units whose exceedance rate exceeded p0.", None, None, 3, None),
    ("table_iso_corrected", "ISO 12099-type routine checks on the study-3 streams (D21, exploratory): uncorrected (B10) and with α spending (B10-spend), against AV-U-lab. fa_long: false alarms over 20,000 in-domain samples; fa_ideal: the same under simulated normal errors; rmd_harmful: mean RMD over harmful units; alarm_benign: mean alarm probability in benign units; chrono/random: mango windows in date and random order.", None, None, 3, {"transpose": True, "fmt": {"rmd_harmful": 0, "n_long": 0}}),
    ("table_iso_pools", "Study-3 in-domain pools (one per calibration; D21): mean error in units of SEP_val/√20 (bias_z20), SD ratio to validation (sep_ratio), exceedance rate, excess kurtosis, and false-alarm rates over 20,000 samples of B10-spend and of its bias and SEP tests alone.", None, None, 3, None),
]


def leak_narrow(text):
    """Replace the wide leakage-audit table with a narrower one generated from results/leakage_audit.csv."""
    la = pd.read_csv(os.path.join(PATHS["results"], "leakage_audit.csv"))
    ov = [c for c in la.columns if c.startswith("overlap_")]
    nt = la.assign(site_overlaps=la[ov].sum(axis=1))[["scenario", "reproduces_stored_pools", "sites_cal", "sites_val", "sites_indomain", "site_overlaps", "n_target_near_dup_same_y"]]
    nt = nt.rename(columns={"reproduces_stored_pools": "pools reproduced", "site_overlaps": "shared sites (all pairs)", "n_target_near_dup_same_y": "near-duplicates"})
    blk = re.search(r"\n\| scenario +\| reproduces_stored_pools.*?\n(?=\n|$)", text, flags=re.S)
    return text if blk is None else text[:blk.start()] + "\n" + nt.to_markdown(index=False) + "\n" + text[blk.end():]


def notes_s5():
    """Note S5 (extended results) from manuscript/supplement_notes_template.md, filled like the main text."""
    tpl = open(os.path.join(MS, "supplement_notes_template.md")).read()
    N = json.load(open(os.path.join(PATHS["results"], "manuscript_numbers.json")))
    tso = bm.ts_order(open(os.path.join(MS, "manuscript_template.md")).read(), [t[0] for t in TABLES])
    tpl = re.sub(r"\{\{TS:(.+?)\}\}", lambda m: f"S{tso[m.group(1)]}", tpl)
    missing = sorted(set(re.findall(r"\{\{(.+?)\}\}", tpl)) - set(N))
    if missing: raise KeyError(f"numbers missing in Note S5: {missing}")
    return re.sub(r"\{\{(.+?)\}\}", lambda m: N[m.group(1)], tpl)


def main():
    out = [f"---\ntitle: \"Supplementary material\"\nsubtitle: \"{TITLE}\"\n---\n",
           "This supplement is generated from the result files of the code package (`code/analysis/build_supplement.py`). Section and table numbers refer to the main text unless prefixed with S.\n",
           "# Note S1. Planning bounds for the number of reference analyses\n", body(os.path.join(SUB, "supplementary", "planning_bound.md")),
           "\n# Note S2. Data sources, splits and checksums\n", leak_narrow(body(os.path.join(SUB, "supplementary", "data_documentation.md"))),
           "\n# Note S3. Pre-registrations and deviations\n",
           "Three pre-registrations were committed to the repository before the corresponding results were computed: `code/experiments/PREREGISTRATION.md` (study 1), `PREREGISTRATION_2.md` (study 2) and `PREREGISTRATION_3.md` (study 3). The complete deviation log follows.\n",
           body(os.path.join(SUB, "code", "experiments", "DEVIATIONS.md")),
           "\n# Note S4. Using AV-OPV in a laboratory\n",
           "`code/avopv_monitor.py` implements the recommended procedure (uniform random selection; bet on referenced samples):\n\n"
           "```\npython avopv_monitor.py plan   --p0 0.10 --p1 0.30 --alpha 0.05 --budget 0.05\n"
           "python avopv_monitor.py draw   --n 2000 --budget 0.05 --seed 12345 --out schedule.csv\n"
           "python avopv_monitor.py update --data results.csv --lam 20.4 --p0 0.10 --alpha 0.05 --out monitor.csv\n```\n\n"
           "The input table has one row per routine sample in measurement order, with columns `sample`, `prediction` and `reference` (empty when the sample was not selected). The output adds the exceedance indicator, the wealth, the anytime-valid p-value and the alarm flag. Late reference results are used in sampling order (Section 4.5).\n",
           "\n" + notes_s5(), "\n# Supplementary tables\n"]
    tso = bm.ts_order(open(os.path.join(MS, "manuscript_template.md")).read(), [t[0] for t in TABLES])
    for name, cap, cols, ren, ff, q in sorted(TABLES, key=lambda t: tso[t[0]]):
        out += [f"**Table S{tso[name]}.** {cap}\n", tab(name, cols, ren, ff, **(q or {})), "\n"]
    md = "\n".join(out)
    path = os.path.join(MS, "supplementary_material.md"); open(path, "w").write(md)
    bm.export("supplementary_material"); print("tables:", len(TABLES), "| words:", len(md.split()))
    json.dump({name: f"Table S{i}" for name, i in sorted(tso.items(), key=lambda x: x[1])}, open(os.path.join(MS, "supplement_tables.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
