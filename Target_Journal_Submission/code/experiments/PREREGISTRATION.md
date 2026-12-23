# Pre-registered study design

Written and committed to git **before** any monitoring experiment was run. Model-fitting diagnostics (RMSE of calibrations) may be inspected while building the scenario bundles. Monitoring results may **not** be inspected before this file is committed. Every later deviation is logged in `experiments/DEVIATIONS.md` with its reason.

## 1. Problem
A quantitative multivariate calibration (e.g., PLS on NIR/MIR spectra) is validated once and then used routinely. Under USP <1220> Stage 3 / ICH Q14, its performance must be verified on an ongoing basis. Reference (wet-chemistry) analyses are expensive. Deployment conditions also change: new instruments or accessories, new laboratories, new sample populations, time.

Fitness for purpose is expressed as a **total-error** criterion: the method is fit if the probability that a result deviates from the reference value by more than the acceptance limit λ is at most p0:

H0(t): P(|ŷ_t − y_t| > λ | past) ≤ p0 for all t   (method fit for purpose)
H1: from some (unknown) time on, the exceedance probability is > p0.

Goal: raise an alarm as early as possible after the method stops being fit for purpose. Requirements:
(i) P(any false alarm, ever) ≤ α under continuous monitoring, whatever the stopping rule;
(ii) on average at most a fraction b of routine samples is sent for reference analysis;
(iii) benign spectral changes that do not violate fitness for purpose produce no alarm.

## 2. Proposed monitor (AV-OPV)
* Exceedance indicator E_t = 1{|ŷ_t − y_t| > λ}. It is observed only if the sample is sent for reference analysis (S_t = 1).
* Proxy g(x) ∈ [0,1]: logistic model of P(E = 1 | diagnostics). Diagnostics: log Hotelling T², log Q-residual, bagged-PLS prediction spread (B = 10), and predicted value. It is fitted **only on calibration-domain data**, using out-of-group (grouped 5-fold) residuals.
* Sampling policy: π_t = clip(b · h(g_t) / c_{t−1}, π_min, 1), with h(g) = sqrt(g) (Neyman allocation for the IPW estimator). c_{t−1} is the running mean of h over past stream samples, i.e., predictable. π_min = b/4. A spend controller multiplies π_t by min(1, (b·t − spent_{t−1} + b·w)/(b·w)) with window w = 50, floored at π_min.
* Increment: IPW, Z_t = S_t E_t / π_t. DR variant: Z_t = g_t + S_t (E_t − g_t)/π_t.
* Test supermartingale: W_t = Π_s (1 + κ_s (Z_s − p0)). κ_s is predictable: discounted aGRAPA, discount γ = 0.98 per *labelled* sample, clipped to [0, 0.5·κ_max], with κ_max = 1/p0 (IPW) or 1/(1/π_min − 1 + p0) (DR).
* Alarm when W_t ≥ 1/α (Ville's inequality ⇒ P(false alarm ever) ≤ α).
* Detector mode (extension): e-CUSUM, M_t = (1 + κ_t(Z_t − p0)) · max(M_{t−1}, 1). Guarantee: average run length to false alarm ≥ 1/α.
* Multi-property mode: one W_t^(k) per property; alarm for k when W^(k) ≥ K/α. This gives anytime FWER ≤ α (union bound). The shared sampling policy uses max_k g^(k).

## 3. Research questions → experiments
| RQ | Question | Experiment |
|---|---|---|
| RQ1 | Is the false-alarm probability ≤ α under continuous monitoring, adaptive sampling and non-stationary in-control streams? How do classical monitors behave at equal budget? | Exp-V (validity) |
| RQ2 | At equal reference budget, does diagnostic-guided sampling reduce detection delay and reference analyses-to-alarm relative to uniform sampling and classical charts, on real harmful shifts? | Exp-M (main), Exp-B (budget sweep) |
| RQ3 | Does monitoring fitness for purpose avoid alarms on benign shifts, unlike label-free spectral monitors (Q/T², conformal test martingale)? | Exp-M (benign scenarios) |
| RQ4 | Which components matter (adaptive sampling, DR control variate, discounted bets, proxy features)? | Exp-A (ablation) |
| RQ5 | How robust is the monitor to budget, p0/λ, α, proxy misspecification, model family, multi-property use and detector mode? | Exp-R (robustness / generalization) |
| — | Cost: time and memory per update | Exp-C (computation) |
| — | Why does it fail when it fails? | Exp-E (error analysis) |

## 4. Data and splits (leakage control)
* OSSL v1.3 (CC-BY 4.0), VisNIR and MIR, harmonised 2-nm grids. KSSL is the calibration laboratory. Replicate scans share `id.layer_local_c`, and horizons of one pedon share `id.dataset.site_ascii_txt`. All KSSL splits are **grouped by site**: calibration 60 % / validation 15 % / in-domain monitoring pool 25 % of sites. Target-domain samples are never used for fitting anything.
* Eigenvector **tablets** (IDRC 2002 shoot-out; 2 instruments, the same 655 tablets): calibration = instrument 1 'calibrate'; validation = instrument 1 'validate'; in-domain pool = instrument 1 'test'; target = instrument 2 'test'. The same tablets appear on both instruments, but only the instrument-1 calibration/validation subsets are used for fitting.
* Eigenvector **corn** (80 samples on m5, mp5, mp6): calibration = 50 m5 samples, validation and in-domain pool = remaining 30 m5 samples (resampled with replacement), target = the same 30 samples on mp5 / mp6. Corn is small and serves as illustration and as the multi-property case (moisture, oil, protein, starch).
* Spectral grid: VisNIR 400–2496 nm at 4 nm (from 2 nm). MIR 600–4000 cm⁻¹ at 4 cm⁻¹. Corn/tablets: native grid.

### Scenarios (fixed before results)
| id | spectra | property | calibration domain | target (post-change) domain | shift type |
|---|---|---|---|---|---|
| S01 | VisNIR | SOC (log1p model, error on % scale) | KSSL muglight, scan years 2010–2012 | KSSL muglight 2014–2015 | temporal |
| S02 | VisNIR | SOC | KSSL muglight 2010–2012 | KSSL contact probe | accessory/optics |
| S03 | VisNIR | SOC | KSSL muglight 2010–2012 | LUCAS (ISO 10694) | lab + instrument + reference method + region |
| S04 | VisNIR | clay | KSSL muglight 2010–2012 | ICRAF-ISRIC | lab + instrument + region |
| S05 | VisNIR | clay | KSSL muglight 2010–2012 | BESB (Brazil) | lab + instrument + region |
| S06 | VisNIR | clay | KSSL muglight 2010–2012 | Geocradle | lab + instrument + region |
| S07 | VisNIR | pH(H2O) | KSSL muglight 2010–2012 | LUCAS (ISO 10390) | lab + instrument + method + region |
| S08 | MIR | SOC | KSSL MIR | NEON samples scanned at WCRC | inter-lab instrument, same soils |
| S09 | MIR | clay | KSSL MIR | ICRAF-ISRIC MIR | lab + instrument + region |
| S10 | MIR | clay | KSSL MIR | AfSIS-1 | lab + instrument + region |
| S11 | MIR | pH(H2O) | KSSL MIR | AfSIS-1 | lab + instrument + region |
| S12 | MIR | clay | KSSL MIR | CAF | lab + instrument + region |
| S13 | NIR | API (tablets) | instrument 1 | instrument 2 | instrument |
| S14 | NIR | corn (4 properties) | m5 | mp6 | instrument |
| S15 | NIR | corn (4 properties) | m5 | mp5 | instrument |
For S01/S02 the in-domain pool is KSSL muglight 2010–2012 sites held out from calibration. KSSL MIR calibration subsamples ≤ 12,000 spectra for compute reasons, grouped by site. Each scenario is labelled **harmful** if the target-pool exceedance rate is > p0 and **benign** otherwise. This label is computed from data, never chosen.

## 5. Calibration models
PLS regression. Pre-processing fixed a priori: SNV → Savitzky–Golay 1st derivative (window 11, order 2). Number of LVs selected by grouped 5-fold CV on the calibration set (max 25, one-SE rule). Target transforms: log1p for SOC; none for clay, pH, API, corn. Robustness (RQ5): HistGradientBoosting on 30 PCA scores.

## 6. Fitness-for-purpose parameters (primary)
λ = 0.95-quantile of |error| on the validation set (in-domain); p0 = 0.10; α = 0.05; budget b = 0.05; stream: 500 in-domain samples, then 1,500 target samples (change at t = 500); null streams: 2,000 in-domain samples. Replications R = 200 (Exp-M), R = 1,000 (Exp-V). Seeds fixed: base seed 20261223, replication r uses seed base + r. Common random numbers: the stream order and the uniform variates for the sampling decisions are shared across methods within a replication.

## 7. Baselines (all at the same budget b, uniform random sampling unless stated)
B1 periodic exact binomial test on batches of m = 20 references, no multiplicity correction (common practice).
B2 as B1 with Bonferroni over the expected number of looks in the horizon.
B3 Shewhart p-chart, batch m = 20, UCL = p0 + 3·sqrt(p0(1−p0)/m).
B4 Bernoulli CUSUM (Reynolds & Stoumbos 1999) for p0 → 2p0. Threshold h calibrated by Monte Carlo so that P(alarm within the horizon | p = p0) = α. This is an *oracle* calibration, favourable to the baseline: it needs a known horizon and an exactly known in-control rate.
B5 EWMA (smoothing 0.1) of exceedance indicators, limit calibrated the same way as B4.
B6 Label-free Q/T² monitor: Bernoulli CUSUM on 1{Q > Q95 or T² > T²95} (thresholds from validation), calibrated the same way.
B7 Label-free conformal test martingale (Vovk et al. 2021), nonconformity = standardised Q, simple mixture power martingale; alarm at 1/α.
Proposed and ablations: AV-U (uniform, IPW), AV-A (adaptive, IPW; **primary proposed**), AV-U-DR, AV-A-DR, bet-strategy variants (cumulative aGRAPA, fixed κ, mixture over κ grid), π_min ∈ {b/8, b/4, b/2}, proxy feature subsets, random proxy.

## 8. Metrics
False alarm: P(alarm at t ≤ 500) in change streams; P(alarm within 2,000) in null streams; Clopper–Pearson 95 % CI. Detection: P(alarm within 1,500 post-change samples); detection delay (samples after change, median and IQR; undetected = censored, also reported as restricted mean delay with cap 1,500); reference analyses consumed before alarm. Benign scenarios: P(alarm after change).

## 9. Statistical analysis (pre-specified)
* Validity: a method is "valid at α" if the upper Clopper–Pearson bound of its false-alarm rate is ≤ α + 0.01, or if its point estimate is ≤ α. Reported for each scenario.
* Comparison of the primary proposed method (AV-A) with each baseline: unit = harmful scenario. Statistic = per-scenario restricted mean delay (cap 1,500). Test = two-sided Wilcoxon signed-rank across harmful scenarios, Holm correction over baselines. Effect size = matched-pairs rank-biserial correlation, plus Hodges–Lehmann median difference with bootstrap 95 % CI. A comparison against a baseline that is *not* valid at α is reported but **not** interpreted as superiority.
* Within-scenario: paired (common random numbers) bootstrap CI of the difference in restricted mean delay (10,000 resamples).
* No seed selection; all R replications reported.

## 10. Hypotheses (directional, pre-stated)
H1 (RQ1): AV-* false-alarm rates ≤ α in all null and pre-change segments. B1 and B3 exceed α.
H2 (RQ2): AV-A has a lower restricted mean delay than AV-U in the majority of harmful scenarios whose shift raises the Q/T² diagnostics. No gain is expected when the diagnostics do not respond.
H3 (RQ3): B6/B7 alarm in benign scenarios with probability well above α. AV-* stay near or below α.
H4 (RQ4): the DR control variate gives **no** consistent gain, because it restricts the admissible bet range. This is stated as an uncertain prediction.
