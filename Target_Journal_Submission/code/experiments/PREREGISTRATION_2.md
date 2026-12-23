# Pre-registration 2: confirmatory replication on new calibration-transfer units

**Written and committed before any calibration for the units below was built, and before any monitoring result on them
was computed.** The git commit timestamp of this file is the registration time. The results of the first study,
including the review-stage analyses, were known when this was written. This study tests whether the review-stage
findings replicate on data not used before.

## 1. Units (fixed list: `experiments/replication_units.csv`, 40 units R01–R40)
Rule: every combination of spectra type (vis-NIR, MIR), property (SOC, clay, pH, total N, CEC, sand) and non-KSSL OSSL
library with at least 300 target samples that have both the spectra and the property, excluding the combinations already
used in the first study. The calibration is always built on KSSL. For each library and property, the reference column is
the listed column with the most non-missing values. The inventory counted samples only; no model was fitted.

Calibration (identical to study 1, `config/default.yaml`): KSSL split by site 60/15/25 % into calibration, validation and
in-domain pool (seed = master seed + 500 + index of the (spectra type, property) pair). vis-NIR restricted to muglight
scans 2010–2012, MIR calibration capped at 12,000 spectra. SNV + SG first derivative, PLS (LV by grouped 5-fold CV,
1-SE rule), log1p transform for SOC and N. λ = 95th percentile of |validation error|. Proxy fitted on out-of-group
calibration residuals. One calibration per (spectra type, property) is shared by all its target libraries. Target pools
are capped at 6,000 samples (random subset, same seed rule), and samples in KSSL calibration layers are excluded.
Units with p1 = target exceedance rate > p0 = 0.10 are harmful; the others are benign.

## 2. Fixed settings
α = 0.05, p0 = 0.10, b = 0.05, γ = 0.90, 500 in-domain then 1,500 target samples, R = 200 streams per unit
(validity: R = 1,000 boundary streams of 2,000 samples). Seeds: master seed + 70,000 + 1,000·(unit index).

## 3. Monitors
AV-U-lab, AV-A, AV-U, AV-A-lab (defined below), B4-cusum (oracle horizon), B4-cusum-50k, B8 bias CUSUM, B9 risk tracking
(CM-EB), B6 Q/T² CUSUM, B7 conformal test martingale.
AV-A-lab: diagnostic-guided sampling (π as in AV-A) with the centred IPW bet 1 + κ_t S_t (E_t − p0)/π_t, where κ_t is
F_{t−1}-measurable, κ_t ∈ [0, 0.5·π_min/p0], set by discounted aGRAPA on Y_t = S_t (E_t − p0)/π_t (discount γ^b per sample).

## 4. Hypotheses
Primary (confirmatory; Holm across C2 and C3):
- **C1 (validity).** For AV-U-lab and AV-A, the pooled false-alarm rate at the i.i.d. boundary null (2,000 samples) over all
  40 units satisfies the study-1 rule: upper Clopper–Pearson bound ≤ α + 0.01, or point estimate ≤ α.
- **C2.** Over the harmful units, the restricted mean delay of AV-U-lab is lower than that of B4-cusum-50k
  (two-sided Wilcoxon signed-rank on per-unit RMD).
- **C3.** Over the harmful units, the restricted mean delay of AV-U-lab is lower than that of B9.

Secondary (reported whatever the outcome; separate Holm family):
- S1. AV-A versus B4-cusum-50k (replication of the study-1 result).
- S2. AV-A-lab versus AV-U-lab.
- S3. AV-U-lab versus B4-cusum (expected: AV-U-lab slower, the price of horizon-free validity).
- S4 (descriptive). Alarm probability of B6, B7 and B8 in benign units, against AV-U-lab.

## 5. Analysis and reporting rules
Statistics as in study 1: Wilcoxon signed-rank (zero differences dropped), Hodges–Lehmann with bootstrap CI, matched-pairs
rank-biserial, Holm. If fewer than 6 harmful units result, C2 and C3 are reported as underpowered and not tested. All
outcomes are reported, including failures. No unit, seed or setting may be changed after results are seen. Any
deviation is listed in DEVIATIONS.md under "Study 2".
