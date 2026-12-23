# Pre-registration 3: confirmatory replication with non-KSSL source calibrations and a non-soil matrix

**Written and committed before any calibration for the units below was built and before any monitoring result on them was
computed** (the git commit timestamp is the registration time). Results of studies 1 and 2 were known. The mango data
(Mendeley Data 10.17632/46htwnp833, v4, CC BY 4.0) was downloaded for this study. Only its structure (columns, counts of
spectra per season, instrument, lot and date) was inspected; no model was fitted.

## 1. Units (fixed list: `experiments/replication3_units.csv`, 70 units T01–T70)
**Part A, soil (46 units).** The source calibrations come from libraries other than KSSL: LUCAS (vis-NIR) and ICRAF-ISRIC (MIR).
Each property (SOC, clay, pH, total N, CEC, sand) with at least 1,000 source samples is included. A unit is every other OSSL
library (KSSL included) with the same spectra type and at least 300 target samples of the property. The reference column is
the listed one with the most values. Groups for splitting are sites: coordinates rounded to 0.01°, or the layer id where
coordinates are missing. The split is 60/15/25 % of groups into calibration, validation and in-domain pool (seed = master seed
+ 900 + index of the (source, property) pair). The calibration is capped at 12,000 spectra by whole groups. Same
preprocessing, PLS, log1p for SOC and N, λ rule and proxy as studies 1–2. One calibration per (source, property) is shared
by its targets. Target pools are capped at 6,000 (random subset).
**Part B, mango dry matter (24 units).** Data v4, `outlier_flag_1 == 0`, 684–990 nm on the native 3-nm grid. Calibration
seasons 2015–2017, split by harvest lot (`population`) 60/15/25 % (seed = master seed + 950), with the calibration capped at
12,000 spectra by whole lots. No transform. A unit is every (season ≥ 2018, instrument) with at least 300 spectra. These
are real season shifts, and for some instruments also new hardware. Replicate spectra of a fruit stay together because lots
are kept together.
A unit is harmful if its target exceedance rate p1 > p0 = 0.10, otherwise benign.

## 2. Fixed settings
As study 2: α = 0.05, p0 = 0.10, b = 0.05, γ = 0.90, 500 in-domain then 1,500 target samples, R = 200 streams per unit;
validity R = 1,000 boundary streams of 2,000 samples per unit. Seeds: master seed + 90,000 + 1,000·(unit index).

## 3. Monitors
AV-U-lab, AV-A, AV-A-lab, B4-cusum (oracle horizon), B4-cusum-50k, B8 bias CUSUM, B9 risk tracking (CM-EB), B6 Q/T² CUSUM,
B7 conformal martingale, and a new practitioner baseline:
**B10, ISO 12099-type routine check.** After every m = 20 reference analyses, the batch mean error and batch SEP
(bias-corrected s.d.) are tested against the validation SEP: alarm if |bias| > t(0.975, m−1)·SEP_val/√m, or if
SEP_batch² > SEP_val²·F(0.95, m−1, n_val−1). There is no correction for repeated checks, as in routine practice.

## 4. Hypotheses
Primary (confirmatory; Holm across D2 and D3; all harmful units of parts A and B pooled):
- **D1 (validity).** The pooled boundary false-alarm rates of AV-U-lab and AV-A over all 70 units satisfy the study-1 rule
  (upper Clopper–Pearson bound ≤ α + 0.01, or point estimate ≤ α).
- **D2.** Restricted mean delay: AV-U-lab < B4-cusum-50k (two-sided Wilcoxon signed-rank on per-unit RMD).
- **D3.** Restricted mean delay: AV-U-lab < B9.

Secondary (reported whatever the outcome; one Holm family for the tests S1–S3):
- S1, S2. D2 and D3 within part A and within part B separately.
- S3. Cluster-level D2 and D3: per-unit differences averaged within each calibration (part A) and within each instrument
  (part B), then an exact Wilcoxon test across clusters.
- S4 (B10 validity). False-alarm rate of B10 over 20,000 in-domain samples (in random order, 200 streams per unit) exceeds
  α. Reported with Clopper–Pearson intervals, together with AV-U-lab on the same streams.
- S5 (specificity, descriptive). Alarm probability of B6, B7, B8, B10 and AV-U-lab in benign units.
- S6 (real time order, descriptive). Mango in-domain pool in date order: 200 windows of 2,000 consecutive spectra (random
  start; random order within a day), against random order of the same pool. False-alarm rates of AV-A, AV-U-lab, B4,
  B4-50k, B8, B9, B10, B6 and B7, and of AV-U-lab with systematic sampling (every 20th spectrum, random start), which does
  not meet the randomisation condition.

## 5. Analysis and reporting rules
Statistics as in studies 1–2. If a part has fewer than 6 harmful units, its S-test is reported as underpowered and not
tested. All outcomes are reported. No unit, seed or setting may change after results are seen. Deviations are listed in
DEVIATIONS.md under "Study 3".
