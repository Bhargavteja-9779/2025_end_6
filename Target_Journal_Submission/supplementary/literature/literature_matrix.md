# Literature matrix and novelty map

Each entry was checked against Crossref, OpenAlex or arXiv metadata; see `verified_refs.json` (60 entries, all verified; grey literature verified on official or distributor pages).
Summaries come from the published abstracts or full texts read during the study. Where only the abstract was read, the row says so.

## A. Literature matrix (closest and enabling work)

| # | Reference | Problem addressed | Method | Data | Error guarantee | Labels / reference analyses | Gap relative to this study |
|---|---|---|---|---|---|---|---|
| 1 | Podkopaev & Ramdas, ICLR 2022 (podkopaev2022tracking) | Detect *harmful* distribution shift of a deployed model (risk rises above a tolerance) | Sequential testing with confidence sequences on the risk, source vs target | Image and tabular ML benchmarks | Anytime-valid, horizon-free | Assumes **all** target labels arrive (or a fixed fraction); no adaptive selection of which samples to label | No reference budget allocation; no chemometric diagnostics; no OPV/total-error framing |
| 2 | Xu, Karampatziakis & Mineiro, NeurIPS 2024 (csillag2024active; citation key kept from the search log) | Active, anytime-valid risk-controlling prediction sets | Betting e-process with label-query policy and predictor-based variance reduction | Image classification, simulations | Anytime-valid | Budgeted, adaptive label queries | Targets *calibrating* prediction sets, not monitoring a fixed model for change; no spectroscopy |
| 3 | Prinster et al., ICML 2025 (prinster2025watch) | Monitoring AI deployments for shifts | Weighted-conformal test martingales | ML benchmarks | Anytime-valid (label-free or with labels) | Label-free possible | Detects *distribution* change, not breach of a fitness-for-purpose limit; flags benign shifts (cf. our B7) |
| 4 | Vovk et al., COPA 2021 (vovk2021retrain) | Change detection for "retrain or not" | Conformal test martingales | Benchmarks | Anytime-valid for exchangeability | Labels not needed (label-free variant) | Same as 3; used as baseline B7 |
| 5 | Shin, Ramdas & Rinaldo 2024 (shin2024edetectors) | Nonparametric sequential change detection | e-detectors (e-CUSUM / SR) | Simulations | ARL control | Fully observed data | No sampling of labels; we use its e-CUSUM construction for the detector mode |
| 6 | Waudby-Smith & Ramdas, JRSS-B 2024 (waudbysmith2024betting) | Means of bounded variables | Betting confidence sequences, aGRAPA | Simulations | Anytime-valid | Fully observed | Enabling method (bet selection) |
| 7 | Ramdas et al., Stat. Sci. 2023 (ramdas2023savi) | Review of safe anytime-valid inference | Test supermartingales, e-processes, Ville | — | — | — | Enabling theory |
| 8 | Kossen et al., ICML 2021 (kossen2021active) | Label-efficient model *evaluation* | Active testing with importance weighting | ML benchmarks | Unbiased (fixed sample) | Adaptive acquisition | Fixed-sample estimation, no sequential test or change monitoring |
| 9 | Schmutz, Kadri & Artières, arXiv 2612.05567 (2026) (onlineactivetesting2026) | Unbiased risk estimation in streams | Online adaptive importance sampling | Streams (abstract read) | Unbiasedness / estimation | Adaptive | Estimation rather than an anytime-valid test of a limit; not chemometric |
| 10 | Angelopoulos et al., Science 2023 (angelopoulos2023ppi); Kilian et al., NeurIPS 2025 (kilian2025ppi) | Use predictions to reduce label needs in inference | Prediction-powered (anytime-valid) inference | Science datasets | Valid CIs | Few labels + many predictions | Motivates our DR variant (which we find unhelpful under the IPW bet constraint) |
| 11 | Reynolds & Stoumbos, JQT 1999 (reynolds1999) | Monitoring a proportion | Bernoulli CUSUM | Industrial | ARL / fixed-horizon calibration | Every item inspected | Baseline B4; validity tied to a design horizon (shown in Exp-H) |
| 12 | Page 1954; Roberts 1959 (page1954; roberts1959) | SPC | CUSUM; EWMA | — | ARL | — | Baselines B4/B5 |
| 13 | Jackson & Mudholkar 1979; Kourti & MacGregor 1995; Nomikos & MacGregor 1995 | Multivariate SPC | Q and T² limits on PCA/PLS | Process data | Per-sample control limits | No reference analyses | Baseline B6; detects spectral novelty, not prediction error |
| 14 | Wise & Roginski, IFAC 2015 (wise2015maintenance) | Calibration model maintenance roadmap | Practice guidance: Q/T², periodic reference checks | Industrial NIR | None formal | Periodic | Motivates OPV with periodic references; no error-rate guarantee |
| 15 | Feudale et al. 2002; Workman 2018; Wang et al. 1991 (PDS); Nikzad-Langerodi 2018 (di-PLS) | Calibration transfer | Standardisation (PDS), domain-invariant PLS | NIR | — | Transfer samples | Corrective, not monitoring; our method tells *when* correction is needed |
| 16 | Faber 2003 (faber2003sep) | Sample-specific prediction uncertainty in PLS | Error-propagation | NIR | Approximate | — | Motivates diagnostics-based exceedance proxy |
| 17 | Hubert et al. 2004 (SFSTP) (hubert2004sfstp) | Validation of quantitative procedures | Total-error / accuracy profile with acceptance limit λ | Pharmaceutical | Fixed-sample β-expectation | Validation study | Gives our H₀ formulation (proportion beyond ±λ); no ongoing monitoring |
| 18 | USP <1220> (2022); ICH Q14 / Q2(R2) (2023) | Analytical procedure life cycle | Stage 3: ongoing procedure performance verification | — | Not specified | Periodic checks | Regulatory need for OPV with defined error control, unmet by a formal method |
| 19 | P.N. & S, Talanta 2027, 130941 (pn2027talanta) | NIR prediction intervals for new seasons/instruments/regions | Group-conformal calibration with PLS diagnostics | NIR (abstract and conclusions read) | Marginal coverage (exchangeable groups) | Calibration groups | Concludes that no interval method rescued uncorrected instrument transfer and that labelled samples of the new group plus Q-based rejection are needed: this study supplies the sequential, label-budgeted check |
| 20 | Safanelli et al. 2023, 2025; Viscarra Rossel 2016; Orgiazzi 2018 | Soil spectral libraries | OSSL harmonised MIR/vis-NIR, LUCAS | KSSL, LUCAS, ICRAF-ISRIC, AfSIS, NEON… | — | — | Data source; interlaboratory transfer documented (motivation for S08) |
| 21 | Bates et al., Ann. Stat. 2023 (bates2023outliers) | Conformal outlier tests | Conformal p-values | — | Marginal FDR | Label-free | Enables B7 |
| 22 | Ringel et al., ICML 2024 (ringel2024early) | Early time-series classification with accuracy-gap control | Conformal/sequential | ML | Anytime | — | Considered and abandoned topic (prior art); not used |

## B. Gap statement (what is not done in A)

1. No published method gives **anytime-valid** control of the false-alarm probability for **ongoing performance verification of a chemometric calibration** against a **total-error acceptance limit** (rows 11–19 are either fixed-horizon, label-free, or have no formal error control).
2. The ML monitoring literature (rows 1–5, 8–10) either assumes every label is observed, studies fixed-sample estimation, or detects distribution change, not breach of a fitness-for-purpose limit. None evaluates on spectroscopic calibration transfer or uses PLS diagnostics (T², Q, ensemble spread) to allocate reference analyses.
3. No study quantifies, on real transfer data, (i) how fixed-horizon SPC charts lose error control over long deployments, (ii) how often label-free Q/T² or conformal monitors alarm on benign shifts, and (iii) when diagnostics-guided allocation of reference analyses helps.

## C. Novelty map: claimed vs not claimed

| Element | Status in this paper |
|---|---|
| Betting e-processes, Ville's inequality, aGRAPA, e-CUSUM | **Not new**: credited (rows 5–7) |
| IPW e-process with predictable sampling probabilities | **Not new** as a statistical device (rows 2, 8–9); credited |
| Formulating USP <1220> Stage 3 OPV as an anytime-valid test of a total-error exceedance proportion, with a reference budget | **New** (to our knowledge after the search in `../journal_selection` and this file) |
| Using PLS T², Q and bagged spread as an exceedance proxy to allocate reference analyses, with the guarantee independent of proxy quality | **New in chemometrics**; adaptive allocation idea credited to rows 2 and 8 |
| Real-data benchmark on 21 calibration-transfer units with pre-registered analysis, long-horizon nulls, specificity and adaptive-sampling diagnostics | **New** |
| Empirical finding that diagnostics-guided allocation helps mainly for tail (strict-limit) exceedances and not for bias-driven failures | **New finding** (negative or partly negative results reported) |
| Claim of state-of-the-art detection speed | **Not claimed**: oracle-horizon CUSUM/EWMA detect faster |
