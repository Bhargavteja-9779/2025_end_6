<!-- Manuscript export for internal review round 01; generated 2026-12-24 from manuscript.md and supplementary_material.md -->
---
title: "Anytime-valid ongoing performance verification of multivariate spectroscopic calibrations with a reference-analysis budget"
---

**Authors:** [Author names, affiliations and ORCID iDs to be completed by the authors]

**Corresponding author:** [name, postal address, e-mail]

# Abstract

Ongoing performance verification (OPV) checks, with occasional reference analyses, whether a calibration remains fit for purpose. Control charts lose their false-alarm guarantee when a deployment outlasts their design horizon, and spectral Q/T² monitors react to harmless spectral change. We formulate OPV as a sequential test of a total-error requirement: at most a fraction $p_0$ of predictions may deviate from the reference by more than an acceptance limit $\lambda$. A betting e-process, fed by reference analyses taken with known probabilities, keeps the false-alarm probability below $\alpha$ for any deployment length; an information bound gives the reference analyses a failure costs. In a pre-registered benchmark of 21 calibration-transfer units (soil, tablet and corn spectra; 5 % referenced), the false-alarm rate over 20,000 in-control samples was 3.2 % ($\alpha$ = 5 %), against 51.9 % for a CUSUM designed for 2,000 samples. In real scan-date order, label-free monitors alarmed in 67.4–100.0 % of in-control windows and the e-process in 0.8 %. Detection was slower than with charts calibrated to a known horizon. A variant betting only on referenced samples, found during review, was confirmed in two further pre-registered studies on 110 new units: soil transfers from three source libraries, and mango dry matter across seasons and instruments. Its false-alarm rates were 0.45 % and 0.44 %. It detected faster than a 50,000-sample CUSUM and than confidence-sequence risk tracking in 70 of 75 harmful units, and was never slower. An ISO 12099-type routine check alarmed in 92.6 % of 20,000-sample in-control streams.

**Keywords:** ongoing performance verification; calibration transfer; near-infrared spectroscopy; partial least squares; sequential testing; e-values

# 1. Introduction

Multivariate calibrations of near-infrared (NIR), mid-infrared (MIR) and related spectra are used to predict concentrations, soil properties or product attributes in laboratories and in process analytical technology. After validation, a calibration operates for months or years. During that time instruments age or are replaced, sample populations drift and reference laboratories change procedures. The analytical procedure life-cycle framework therefore requires a third stage after design and qualification: ongoing performance verification (OPV). In OPV the user shows continuously that the procedure still meets its analytical target profile [1–3]. Calibration-maintenance practice implements OPV with two kinds of evidence [4–6]. One is spectral diagnostics such as Hotelling's T² and the residual Q statistic, which flag samples unlike the calibration set [7–9]. The other is periodic comparison of predictions with reference analyses, assessed with bias and slope checks, a significance test or a control chart of reference-minus-prediction differences [10–13].

Both kinds of evidence have a statistical weakness that becomes acute in long deployments. Periodic tests and Shewhart, CUSUM or EWMA charts control false alarms only for the number of looks, or the horizon, for which they were designed. Each further batch of reference results is another opportunity for a false alarm. Over an indefinite deployment, an unadjusted chart is certain to alarm eventually. Spectral diagnostics need no reference analyses, but they answer a different question: whether the spectra have changed, not whether the predictions have become unacceptable. Many spectral changes are harmless, and some harmful ones, such as a bias in a new reference laboratory, leave the spectra untouched. A recent study of conformal prediction intervals for NIR calibrations under new seasons, instruments and regions reached a related conclusion [14]. No interval method rescued uncorrected instrument transfer, and labelled samples from the new group were needed. That study did not say how many such samples are needed, or when.

Sequential testing offers tools with guarantees that hold at every time point. A non-negative supermartingale under the null hypothesis, also called a test martingale or e-process, crosses $1/\alpha$ with probability at most $\alpha$ over an unbounded horizon (Ville's inequality) [15–18]. Betting constructions turn a stream of bounded observations into such processes with good power [19, 20], and e-detectors extend them to change detection [21]. In machine learning these ideas have been used for several related tasks. One is tracking the risk of a deployed model [22]. Another is detecting distribution shift with conformal test martingales [23–25]. A third is calibrating prediction sets under a label budget with actively chosen labels [26]. Label-efficient model evaluation by importance sampling [27–29] and prediction-powered inference [30, 31] reduce the number of labels needed for fixed-sample estimates.

These methods differ from OPV in important ways. Risk tracking [22] observes the labels of all, or a fixed fraction of, deployed samples and does not choose which samples to label. Active risk-controlling prediction sets [26] calibrate a set-valued predictor rather than test a fixed model against a limit. Conformal martingales [23, 24] test exchangeability of the inputs, not prediction quality. To our knowledge, no published method combines these elements for the chemometric OPV problem. That problem has three features: (i) a fitness-for-purpose criterion stated as a total-error limit, (ii) reference analyses that are expensive and must be rationed, and (iii) calibration diagnostics (T², Q, ensemble spread) that could direct the rationed analyses to the samples most likely to fail. No study has measured, on real calibration-transfer data, how the classical tools behave in long deployments or how specific the label-free monitors are. This paper makes three contributions.

1. We formulate OPV as an anytime-valid test of a composite total-error null hypothesis and give a monitor, AV-OPV, that uses a reference budget (Section 2). Its error guarantee holds for any deployment length, any non-stationary in-control behaviour and any diagnostic-based sampling rule. The statistical building blocks are known; the formulation and its chemometric instantiation are new. We also derive how many reference analyses a valid monitor needs to detect a given failure, a planning question left open in earlier work [14].
2. We pre-registered and ran a benchmark on 21 calibration-transfer units from public soil, pharmaceutical and agricultural data sets. It compares AV-OPV with periodic tests, Shewhart, CUSUM and EWMA charts, a label-free Q/T² chart and a conformal test martingale (Sections 3–4). Review-stage analyses add an ISO 12099-type bias chart, confidence-sequence risk tracking [22], the originally registered tuning and deployments in real scan-date order. The most useful review-stage finding, a bet placed only on referenced samples, was then tested in two further pre-registered studies: 40 KSSL-based transfers not used before (study 2), and 46 transfers from other source libraries plus 24 season and instrument shifts of a mango dry-matter calibration (study 3).
3. We report, including negative results, when diagnostic-guided allocation of reference analyses shortens detection and when it does not. We explain the difference with an error analysis that separates bias-driven from dispersion-driven failures.

# 2. Theory

## 2.1 OPV as a sequential hypothesis

Let $f$ be a validated calibration, $x_t$ the spectrum of the $t$-th routine sample, $y_t$ its (usually unobserved) reference value and $E_t = 1\{|f(x_t)-y_t|>\lambda\}$ the indicator that the prediction error exceeds the acceptance limit $\lambda$. In the total-error (accuracy-profile) view of method validation, a procedure is fit for purpose if at most a small proportion of results fall outside $\pm\lambda$ [32]. We therefore define the in-control (null) hypothesis as

$$H_0:\quad \Pr(E_t = 1 \mid \mathcal F_{t-1}) \le p_0 \quad \text{for every } t,$$

where $\mathcal F_{t-1}$ contains everything observed before sample $t$: spectra, sampling decisions and the reference values actually measured. $H_0$ is composite and allows non-stationarity: the exceedance probability may vary from sample to sample, for example with seasons or sample types, provided it never exceeds $p_0$. An alarm means that the evidence against $H_0$ has become strong. The guarantee required is that $\Pr_{H_0}(\text{alarm at any time}) \le \alpha$, without a fixed horizon.

## 2.2 Betting e-process with sampled reference analyses

A reference analysis of sample $t$ is taken with probability $\pi_t\in[\pi_{\min},1]$, chosen before the sampling decision and allowed to depend on $x_t$ and on the past. Let $S_t\sim\text{Bernoulli}(\pi_t)$ be the sampling decision, drawn independently of $y_t$. The inverse-probability-weighted (IPW) [33] increment

$$Z_t = \frac{S_t E_t}{\pi_t}$$

is computable (it needs $E_t$ only when $S_t=1$) and is non-negative. It satisfies $\mathrm E[Z_t\mid\mathcal F_{t-1},x_t,y_t]=E_t$, so $\mathrm E[Z_t\mid\mathcal F_{t-1}] = \Pr(E_t=1\mid\mathcal F_{t-1}) \le p_0$ under $H_0$. For a predictable betting fraction $\kappa_t\in[0,1/p_0]$ (computed from data before $t$), the wealth process

$$W_t = \prod_{s=1}^{t}\{1+\kappa_s (Z_s-p_0)\}, \qquad W_0=1,$$

is non-negative, because $Z_s\ge 0$ and $\kappa_s p_0\le 1$. It satisfies $\mathrm E[W_t\mid\mathcal F_{t-1}]\le W_{t-1}$ under $H_0$. By Ville's inequality [15, 16], the rule "alarm as soon as $W_t\ge 1/\alpha$" has false-alarm probability at most $\alpha$ over an unlimited horizon. This holds whatever the sampling probabilities, the betting fractions and the deployment length, provided that two conditions are met: $\pi_t$ and $\kappa_t$ are fixed before $y_t$ is measured, and the sampling decision is randomised independently of $y_t$. The quality of the diagnostics affects only power, never validity. At any time, $p_t = 1/\max_{s\le t}W_s$ is an anytime-valid p-value for $H_0$ [16].

**Intuition.** $W_t$ is the wealth of a gambler who starts with one unit and, at each sample, bets a fraction of it that exceedances are more frequent than $p_0$. A referenced exceedance pays $1/\pi_t$; every sample costs $p_0$. If the calibration is fit for purpose, the bet loses money on average and the wealth cannot grow large except by luck, and Ville's inequality bounds that luck at $\alpha$. If exceedances become more frequent than $p_0$, the wealth grows exponentially, at a rate set by the excess rate and the number of references, and crosses $1/\alpha$.

**Betting fraction.** We use the approximate growth-rate-adaptive rule aGRAPA [19]: $\kappa_t=\mathrm{clip}\{(\hat\mu_{t-1}-p_0)/(\hat\sigma^2_{t-1}+(\hat\mu_{t-1}-p_0)^2),\,0,\,c/p_0\}$. Here $\hat\mu$ and $\hat\sigma^2$ are exponentially discounted means and variances of past $Z$ (per-sample discount $\gamma^{b}$, i.e. a memory of about $1/(1-\gamma)$ reference analyses), and $c=0.5$ keeps wealth away from zero. Discounting lets the bet react to a change that occurs after a long in-control period. The discounted moments use only past data, so they remain predictable and validity is unaffected. The discount $\gamma=0.90$ was selected in a synthetic design study (Section 3.6).

**Betting on referenced samples only.** With uniform sampling ($\pi_t=b$) the referenced samples are a random subsequence of the stream, so a referenced sample exceeds the limit with the same conditional probability as any sample. The bet can then be placed only when a reference is taken: $W_t=\prod_{s\le t:\,S_s=1}\{1+\kappa_s(E_s-p_0)\}$ with predictable $\kappa_s\in[0,1/p_0]$. This is again a test supermartingale, and the same discounted aGRAPA rule (discount $\gamma$ per reference) sets $\kappa_s$. It is not valid for diagnostic-guided sampling, because the referenced samples are then deliberately atypical. This variant (AV-U-lab) was added during internal review, motivated by Section 2.5, and then tested in two further pre-registered studies on new data (Sections 3.7 and 3.8).

**Centred bet with guided sampling.** For diagnostic-guided sampling, the centred increment $Y_t=S_t(E_t-p_0)/\pi_t$ is zero when no reference is taken and has conditional mean $\Pr(E_t=1\mid\mathcal F_{t-1})-p_0\le 0$ under $H_0$. With $\kappa_t$ fixed from data before $t$ (it may not depend on $x_t$) and $0\le\kappa_t\le c\,\pi_{\min}/p_0$, the product $\prod_t(1+\kappa_t Y_t)$ is again a non-negative test supermartingale. Unlike $Z_t-p_0$, which charges $p_0$ at every sample, this bet moves the wealth only at referenced samples. We call it AV-A-lab; it was defined in the second pre-registration, before any of its real-data results.

**Doubly robust variant.** Replacing $Z_t$ with $g_t+S_t(E_t-g_t)/\pi_t$, where $g_t$ is a predicted exceedance probability [34], keeps the conditional mean, as in prediction-powered inference [30]. The increment can now be negative, down to $-(1/\pi_{\min}-1)$, so the admissible bet shrinks to $\kappa\le 1/(1/\pi_{\min}-1+p_0)$. We pre-registered the prediction that this restriction outweighs the variance reduction (H4).

## 2.3 Allocation of reference analyses with PLS diagnostics

For a fixed budget $b$ (expected fraction of samples referenced), the variance of the IPW increment, $\mathrm E[E_t/\pi_t]-p_t^2$, is minimised by $\pi_t\propto\sqrt{\Pr(E_t=1\mid x_t)}$ (a Neyman-type allocation). We estimate $\Pr(E_t=1\mid x_t)$ with an exceedance proxy $g_t$. The proxy is a logistic regression of out-of-group calibration exceedances on $\log T^2$, $\log Q$, the log standard deviation of predictions across 10 group-bootstrap PLS models ("bagged spread", a sample-specific uncertainty in the spirit of [35]), and $\hat y$. It is fitted only on calibration-domain data. The sampling probability is $\pi_t=\mathrm{clip}(b\,c_t\sqrt{g_t}/m_t,\ \pi_{\min},\ 1)$. Here $m_t$ is the running mean of $\sqrt{g}$, $\pi_{\min}=b/4$, and $c_t=\mathrm{clip}\{(bt-n_t+bw)/(bw),0,2\}$ is a spend controller that keeps the number of references $n_t$ close to $bt$ ($w=50$). Uniform sampling ($\pi_t=b$) is the special case without diagnostics. Fig. 1 summarises the workflow.

## 2.4 Detector mode and several properties

When a change is expected only after a long in-control period, the test process can accumulate a deficit. The e-CUSUM recursion $M_t=\{1+\kappa_t(Z_t-p_0)\}\max(M_{t-1},1)$, with alarm at $M_t\ge 1/\alpha$, restarts implicitly and guarantees an average run length to false alarm of at least $1/\alpha$ [21, 36]. It does not bound the probability of ever alarming. For $K$ properties predicted from the same spectrum (e.g. moisture, oil, protein and starch), one e-process per property with alarm at $K/\alpha$ controls the family-wise false-alarm probability. A shared sampling rule driven by $\max_k g_{k,t}$ provides one reference analysis for all properties.

## 2.5 How many reference analyses are needed?

Suppose that after a change the exceedance probability is $p_1>p_0$. Each reference analysis then carries on average $\mathrm{KL}(p_1\Vert p_0)=p_1\ln(p_1/p_0)+(1-p_1)\ln[(1-p_1)/(1-p_0)]$ nats of evidence against $H_0$. By Wald's argument, no monitor with false-alarm probability at most $\alpha$ can alarm, on average, after fewer than about $\ln(1/\alpha)/\mathrm{KL}(p_1\Vert p_0)$ reference analyses [36]. The IPW increment of Section 2.2 uses only $S_tE_t$ and does not distinguish "not referenced" from "referenced and within the limit". For a small budget its best possible growth rate per reference is $p_1\ln(p_1/p_0)-p_1+p_0$, which is smaller (derivation in Note S1 of the Supplementary material). For $p_0$ = 0.10, $\alpha$ = 0.05 and $p_1$ = 0.30 the two bounds are 19 and 23 reference analyses. Dividing by $b$ gives the number of samples. The bounds are first-order approximations. Section 4.6 measures how far practical monitors are from them, which gives a planning rule.

# 3. Materials and methods

## 3.1 Data sets

All data are public (Table 1; sources, splits and checksums in Note S2). Soil spectra came from the Open Soil Spectral Library (OSSL) v1.3 [37], which harmonises the USDA NRCS Kellogg Soil Survey Laboratory (KSSL) library with other libraries [38–40]. We modelled soil organic carbon (SOC), clay and pH from vis-NIR (400–2,496 nm) or MIR (600–4,000 cm⁻¹) spectra. Calibrations were built on KSSL and transferred to later KSSL years (S01), KSSL contact-probe scans (S02), LUCAS (S03, S07), ICRAF-ISRIC (S04, S09), BESB (S05), Geocradle (S06), NEON soils scanned at a different laboratory (S08), AfSIS-1 (S10, S11) and CAF (S12). Pharmaceutical tablets from the IDRC 2002 shootout [41] provided an instrument-transfer unit for the active-ingredient assay (S13; instrument 1 to 2). The corn data set [42] provided two instrument-transfer scenarios (m5 to mp6, S14; m5 to mp5, S15) for four properties each. This gives 21 monitoring units in total. A mango dry-matter data set was planned for study 1, but its repository blocked automated download at the time; it was obtained later and used only in study 3 (Section 3.8).

## 3.2 Calibration models, acceptance limits and leakage control

Spectra were resampled to a common grid, quality-controlled, SNV-transformed [43] and differentiated with a Savitzky–Golay first derivative (window 11, order 2) [44, 45]. PLS regression [46] with 3–23 latent variables was fitted, with the number chosen by grouped five-fold cross-validation and the one-standard-error rule [47]. SOC was modelled on the log(1+y) scale. KSSL data were split by site into calibration, validation and in-domain pools (60/15/25 % of sites; 8,111–12,006 calibration spectra). The acceptance limit $\lambda$ was the 95th percentile of absolute validation errors, so that $p_0=0.10$ allows twice the validation exceedance rate. The exceedance proxy was fitted on out-of-group calibration predictions. No target-domain data entered the model, $\lambda$ or the proxy. A leakage audit confirmed four things. The splits reproduce the stored pools exactly. No site is shared between pools (0 overlaps). No target spectrum is a near-duplicate of a calibration spectrum with the same reference value (0 cases). And the tablet and corn targets are the same physical samples measured on another instrument, which is the intended transfer design. In-domain exceedance rates were 0.035–0.061. Target rates ranged from 0.062 to 1.000 (Table 1). Units with a target rate $\le p_0$ (S01, S11) are benign: the calibration remains fit for purpose although the spectra have changed.

## 3.3 Deployment streams

Each stream contained 500 in-domain samples followed by 1,500 target samples, drawn without replacement where the pool allowed. The budget was $b=0.05$, about 100 reference analyses per stream. All monitors saw the same samples and the same sampling uniforms (common random numbers), with $R$ = 200 streams per unit for change experiments and 1,000 for validity experiments.

## 3.4 Compared monitors

All label-based monitors used the same reference indicators $E_t$ at the same budget, with uniform sampling.

- **B1** is a periodic exact binomial test of each batch of 20 references at level $\alpha$, without multiplicity correction.
- **B2** is B1 with a Bonferroni correction for the five looks expected in 2,000 samples.
- **B3** is a Shewhart p-chart (3σ) on the same batches. With 20 references per batch, B2 and B3 have the same critical count (7) and therefore identical results.
- **B4** is a Bernoulli CUSUM [13] designed for an increase from $p_0$ to $2p_0$. Its threshold was calibrated by Monte-Carlo simulation (20,000 runs) for a false-alarm probability $\alpha$ at $p=p_0$ over the known stream length (an oracle horizon).
- **B4-50k** is the same chart calibrated for 50,000 samples. Its horizon matches the length over which the e-process is checked in the long-horizon experiment, without the e-process's horizon-free guarantee.
- **B5** is an EWMA chart ($\lambda_{\mathrm{EWMA}}=0.1$) [12] calibrated like B4.
- **B6** is a label-free Bernoulli CUSUM on the flag "Q or T² above its validation 95th percentile" for every sample.
- **B7** is a label-free conformal test martingale on Q [23, 48].

The proposed monitors were AV-A (adaptive sampling) and AV-U (uniform sampling), both in test mode at $\alpha=0.05$. Three monitors were added at the review stage (deviations D10–D11):

- **B8** is an ISO 12099-type bias chart [10]: a two-sided tabular CUSUM ($k$ = 0.5) on reference-minus-prediction differences, standardised with the validation mean and standard deviation. Its threshold was calibrated by bootstrap resampling of validation differences for the known stream length, like B4. It tests for a change in mean error, not for the total-error requirement.
- **B9** is risk tracking after Podkopaev and Ramdas [22]. It computes a time-uniform conjugate-mixture empirical-Bernstein lower confidence sequence [20] for the exceedance rate from the referenced samples. It alarms when the running maximum of the lower bound exceeds $p_0$. The source-risk bound plus tolerance of the original method is replaced by the fixed limit $p_0$, so the whole $\alpha$ goes to the target bound.
- **AV-U-lab** is the referenced-subsequence e-process of Section 2.2.

## 3.5 Experiments, metrics and statistics

The pre-registered experiments are listed below.

- **Exp-M (main comparison).** All units, $b=0.05$.
- **Exp-V (validity).** In-domain streams of 2,000 samples at the exact boundary $p=p_0$, with $\lambda$ reset to the in-domain $(1-p_0)$ quantile. A non-stationary variant cycles blocks of 250 samples drawn from proxy terciles, each with a rate $\le p_0$.
- **Exp-H (long horizon).** 20,000-sample boundary streams for 13 units.
- **Exp-B (budget).** $b\in\{0.02,0.05,0.10,0.20\}$.
- **Exp-A (ablation).** Fifteen variants at $b=0.10$ on the units used for proxy development.
- **Exp-R (robustness).** $\alpha\in\{0.01,0.05,0.10\}$; acceptance limits at the 90th, 95th and 99th percentiles with $p_0=0.20$, 0.10 and 0.02; a gradient-boosting calibration instead of PLS; four-property monitoring; and a 5,000-sample in-control period for detector mode.
- **Exp-C (compute)** and **Exp-E (error analysis).**

Seven review-stage experiments were added after all pre-registered results had been seen. They are exploratory and use the same streams and sampling draws as the corresponding pre-registered experiments.

- **Exp-X1.** The main design with the pre-registered discount (γ = 0.98), AV-U-lab, B8 and B9.
- **Exp-X2.** Validity of AV-U-lab and B9 at the boundary over 2,000 and 20,000 samples, and B8 (designed for 2,000 samples) over 20,000 in-domain samples.
- **Exp-X3.** Real chronological order. For the 7 KSSL vis-NIR in-domain pools (scans 2010-08-03 to 2012-12-28) and the S01 target pool, each of 200 streams was a window of 2,000 consecutive scans in scan-date order, with a random start and random order within a day. The comparison was random order of the same pool. The pre-registered $\lambda$ was used, so the streams are in control on average.
- **Exp-X4.** Planning: Bernoulli streams with $p_1\in\{0.15,0.2,0.3,0.5,0.8\}$ and $b\in\{0.02,0.05,0.10\}$ (1,000 streams each), compared with the bounds of Section 2.5.
- **Exp-X5.** The ablation of Exp-A repeated on all 19 harmful units, with AV-U-lab and AV-A-lab added.
- **Exp-X6 and Exp-X7.** AV-U-lab with reference results that arrive late, and with a noisier reference laboratory (Section 4.5).

Metrics were the following:

- the false-alarm rate (before the change, or at any time under a null), with a Clopper–Pearson 95 % interval [49];
- the power to alarm within 1,500 post-change samples;
- the restricted mean delay (RMD), capped at 1,500 and computed on streams without a pre-change false alarm;
- the number of reference analyses after the change until the alarm.

The primary comparison set AV-A against each baseline. The unit of analysis was the harmful unit. The statistic was the per-unit RMD, tested with a two-sided Wilcoxon signed-rank test [50] with Holm correction across baselines [51]. Effect sizes were the matched-pairs rank-biserial correlation [52] and the Hodges–Lehmann median difference [53] with a bootstrap 95 % interval [54, 55]. Within units we used paired bootstrap intervals (10,000 resamples) of RMD differences. Zero differences were dropped from the Wilcoxon test (Wilcoxon's convention). Holm correction was applied within each family of comparisons: the primary family (AV-A against nine monitors at $b$ = 0.05) and, separately, each secondary family (budget level, limit quantile, ablation, detector mode). Secondary analyses are reported as supporting evidence. Review-stage analyses formed their own Holm families. Two sensitivity analyses repeated the primary comparison: one without the near-boundary units ($p_1 < 0.15$), and one restricted to units whose target pool did not need resampling with replacement (≥ 1,500 samples).

## 3.6 Pre-registration and deviations

The design, hypotheses (H1–H4) and analysis plan were committed to a version-controlled repository before any monitoring result was computed. All seeds derive from a single master seed fixed in advance, and no seed was selected after seeing results. Twenty-one deviations and additions are documented with their timing (Note S3). The one that matters most for interpretation is:

- (D4) The discount was changed from the pre-registered 0.98 to 0.90 after a synthetic design study on Bernoulli streams. Mean RMD over five post-change rates: test-mode aGRAPA 921 for γ = 0.90 versus 1,002 for 0.98, 1,156 for a mixture bet and 1,169 for an undiscounted bet, all with null false-alarm rates ≤ 0.003. This change was made after a smoke test on one real unit had been seen, so γ = 0.98 is reported as an ablation.

The other deviations concern implementation details (D1–D3, D6–D8), added horizon-specific charts (D5, D9) and review-stage analyses (D10–D21), which are labelled as exploratory throughout.

## 3.7 Confirmatory replication (study 2)

Because AV-U-lab was found after the results of study 1 were known, we tested it on new data under a second pre-registration, committed to the repository before any of the new calibrations was built. The unit-selection rule was fixed in advance: every combination of spectra type (vis-NIR, MIR), property (SOC, clay, pH, total N, CEC, sand) and non-KSSL OSSL library with at least 300 target samples, excluding the combinations of study 1. The libraries had been downloaded for study 1, but no calibration for these combinations had been fitted and no prediction error on them had been computed. This gave 40 units (Table S1) from 9 libraries. They are covered by 12 KSSL calibrations, each built exactly as in Section 3.2 and shared by its target libraries. Target pools were capped at 6,000 samples. All other settings were those of Exp-M and Exp-V, with new seeds. The primary hypotheses were C1, boundary false-alarm rates of AV-U-lab and AV-A within the validity rule of H1; C2, AV-U-lab faster than B4-50k; and C3, AV-U-lab faster than B9. C2 and C3 formed one Holm family over the harmful units. Secondary hypotheses (separate Holm family) were S1, AV-A against B4-50k; S2, AV-A-lab against AV-U-lab; and S3, AV-U-lab against the oracle-horizon CUSUM. Units sharing a calibration or a target library are not independent. As an exploratory sensitivity analysis, added after the primary results were seen, we therefore averaged the paired differences within each calibration, and within each library, and tested across these clusters.

## 3.8 Second confirmatory replication (study 3)

Study 2 used one source library and one matrix. A third pre-registration, committed before any of its calibrations was built, therefore changed both. Part A used source calibrations from LUCAS (vis-NIR) and ICRAF-ISRIC (MIR) for every property with at least 1,000 source samples. These were transferred to every other OSSL library, KSSL included, with at least 300 target samples (46 units, 11 calibrations). Sites were defined by coordinates rounded to 0.01°. Part B used the public mango dry-matter data set [56, 57]: spectra of intact fruit from portable vis-NIR instruments (684–990 nm), seasons 2015–2021. A PLS calibration was built on seasons 2015–2017, split by harvest lot (12,454 calibration spectra, 11 latent variables, λ = 2.32 % dry matter). Every later season × instrument combination with at least 300 spectra was a unit (24 units; 16 instruments, 3 seasons; all study-3 units in Table S2). Settings, monitors and statistics were those of study 2, with new seeds. One baseline was added. B10 is an ISO 12099-type routine check [10]: after every 20 reference analyses, the batch bias is tested with a t-test and the batch SEP with an F-test against the validation SEP, each at 5 %, without correction for repeated checks, as in routine practice. The primary hypotheses were D1, validity of AV-U-lab and AV-A at the boundary; D2, AV-U-lab faster than B4-50k; and D3, AV-U-lab faster than B9, over all harmful units of both parts. Secondary hypotheses were the same comparisons within each part (S1, S2) and across clusters, i.e. calibrations and instruments (S3); B10's false-alarm rate over 20,000 in-domain samples (S4); specificity (S5); and real scan order of the mango in-domain pool (S6). S6 used 2,000-spectrum windows in date order, including AV-U-lab with systematic sampling of every 20th spectrum. Systematic sampling does not meet the randomisation condition.

## 3.9 Software

All code (Python 3.13; NumPy, SciPy, scikit-learn, pandas, Matplotlib) runs on a CPU and reproduces every table and figure with one command. The study-1 monitoring experiments took about 10 min on four CPU cores, excluding model fitting. Every number in this paper is read from machine-generated result files. A stand-alone script (`avopv_monitor.py`; Note S4) implements the recommended procedure for routine use. It plans the budget, draws the random reference schedule, and updates the monitor from a table of predictions and reference results. A unit test checks it against the code used in the experiments, and it reproduces the worked example of Section 4.6.

# 4. Results and discussion

## 4.1 False-alarm control over unbounded deployments (H1)

At the exact boundary of $H_0$ (Fig. 2a; pooled rates for every monitor in Tables S3 and S4), the pooled false-alarm rate over 2,000 samples (21,000 streams) was 0.26 % for AV-A (95 % CI 0.19–0.34 %) and 0.32 % for AV-U. The maximum over units was 1.0 %. In the non-stationary null it was 0.01 %. The uncorrected periodic test B1 alarmed in 18.07 % of in-control streams (maximum 19.7 %), which confirms H1 for B1. The oracle-horizon charts B4 and B5 were calibrated to exactly $\alpha$ and reached 5.04 % and 4.88 % (unit maxima 6.2 % and 5.9 %, Monte-Carlo and pool variation). B2/B3 reached 1.17 %. Before the change point in Exp-M, no AV monitor alarmed in any unit (maximum rate 0.000). This is expected, because the in-domain exceedance rates (0.035–0.061) lie well inside $H_0$; the validity experiments therefore use the boundary $p = p_0$.

The decisive difference appears in long deployments (Fig. 2b). After 20,000 in-control samples, AV-A had alarmed in 3.2 % of streams (CI 2.6–3.9 %, 2,600 streams, 13 units) and AV-U in 3.5 %. A Bernoulli CUSUM designed for 2,000 samples, the study horizon, reached 51.9 % (CI 49.9–53.8 %). The corresponding EWMA reached 44.0 %, the p-chart 12.0 % and the periodic test 88.3 %. In a synthetic study the same pattern continued to 50,000 samples. The 2,000-design CUSUM reached 82.5 % and the 10,000-design CUSUM 23.1 %, against 2.8 % for AV-U. Charts can be recalibrated for a longer horizon, as B4-50k shows (1.8 % at 20,000). That requires knowing the deployment length in advance and, as shown next, costs detection speed comparable to that of the e-process. At 20,000 samples, 1 of 13 units had a point estimate above α for AV-A (6.0 %, 12 of 200 streams), and 1 for AV-U (6.5 %). This is compatible with sampling variation around a guarantee that holds exactly, and the pooled rate was well below α.

The label-free monitors behaved differently. Under in-domain conditions, with no change at all, B6 alarmed within 2,000 samples in 16.4 % and B7 in 15.6 % of streams, and in 40.7 % and 28.3 % within 20,000. These alarms concentrated in particular units. For the tablets (S13), the test tablets on the calibration instrument already exceeded the validation Q/T² limits, and B6 alarmed before the change in every stream (rate 1.00). The cause is that spectral monitors calibrated on a validation set detect any departure from it, including the ordinary heterogeneity of a later batch.

## 4.2 Detection of harmful transfer

Fig. 3 and Table 2 (per-unit delays in Table S5; full test statistics in Table S6) show the delays for the 19 harmful units. For large failures (target exceedance rate ≥ 0.5), AV-A had an RMD of 150–329 samples, a median of 9–17 reference analyses after the change. For moderate failures (rates 0.20–0.50), its power ranged from 0.17 to 1.00. Failures within a few percentage points of $p_0$ (S02, S03, S13, rates 0.105–0.122) were essentially undetectable within 1,500 samples at $b$ = 0.05 by every valid label-based monitor (AV-A power 0.00). This limit is inherent: a fixed-sample test needs about 1,471 reference analyses to distinguish a rate of 0.12 from 0.10 with 80 % power.

In the pre-registered comparison (Table 2), AV-A had a shorter RMD than the 50,000-design CUSUM in 15 units, a longer one in 1, and tied in 3. The Hodges–Lehmann difference was -33 samples (95 % CI -50 to -20; Holm-adjusted p < 0.001; rank-biserial 0.97). Within units, the paired bootstrap showed AV-A significantly faster in 14 and slower in none. Excluding the near-boundary units, where every valid monitor saturates, gave the same conclusion (14 of 15 units faster; HL -44 samples, CI -59 to -31; Holm p < 0.001). This advantage depends on the discount. With the originally registered γ = 0.98 (AV-A-g98, Exp-X1), AV-A was faster than B4-50k in 6 units and slower in 10 (HL 10 samples, CI -1 to 33; Holm p 0.233; Table 3). The value 0.90 was chosen on synthetic data before the real-data runs, but after the pre-registration (D4). We therefore regard the advantage of AV-A over long-horizon charts as dependent on tuning. Validity does not depend on the discount. Charts calibrated to the known 2,000-sample horizon were faster in every unit: the difference was 121 samples for B4 (CI 54 to 210) and 122 for B5 (CI 72 to 200). This is the price of validity at every horizon. In a synthetic study, the e-process behaved like a CUSUM tuned for a horizon between 10,000 and 50,000 samples, without needing to know that horizon (Note S5). The label-free monitors were fastest in harmful units (median RMD 10 and 20 samples) because most transfer scenarios also change the spectra. Their speed came with the non-specificity shown next.

## 4.3 Specificity: benign shifts (H3)

In S11 (KSSL-MIR to AfSIS-1, pH) the spectra changed but the exceedance rate fell to 0.062, so the calibration remained fit for purpose. Both label-free monitors alarmed in every stream (1.00 and 1.00), whereas AV-A and AV-U never alarmed (Fig. 4). In S01 (later KSSL years, rate 0.089), B6 and B7 alarmed in 0.37 and 0.28 of streams, most of them before the change point. The two near-boundary units S02 and S03 behaved the same way: they were flagged in every stream by B6 and B7 and in 0.06–0.08 of streams by the oracle CUSUM. These results support H3 (Table S7). They also show why spectral monitors and the reference-based test answer different questions. A spectral alarm says "this population is new". An AV-OPV alarm says "the total-error requirement is violated" with a stated error probability. A practical OPV scheme can use both: spectral alarms trigger investigation, while decisions about the fitness of the calibration (recalibration, transfer correction [58, 59], or release) rest on the e-process.

## 4.4 When does diagnostic-guided sampling help? (H2)

H2 predicted that AV-A would be faster than AV-U where the diagnostics respond to the shift. At the pre-registered budget of 5 % this was not supported. AV-A was faster in 7 units and slower in 12 (HL 4 samples, CI -7 to 19, Holm p 0.675). Within units, it was significantly faster in 4 and slower in 6. The effect depended on budget and limit (Fig. 5, Table S8). At $b$ = 0.10 and 0.20 AV-A was faster in 15/19 units (Holm p 0.029 and 0.028). At $b$ = 0.02 it was slower in 16 units (p < 0.001), because with $\pi_{\min}$ = 0.005 the IPW increments become large and the clipped bet grows slowly. With stricter limits the gain grew. The median delay ratio AV-A/AV-U was 1.03, 0.95 and 0.86 for limits at the 90th, 95th and 99th percentiles. At the 99th percentile ($p_0$ = 0.02) AV-A was faster in all 12 harmful units (HL -66 samples, CI -104 to -44, p < 0.001).

The error analysis (Fig. 6, Table S9, Exp-E) explains these patterns. The value of the allocation is set by how well the proxy separates exceeding from non-exceeding target samples. Proxy AUCs on the target domains ranged from 0.49 to 0.98. Offline variance ratios of the adaptive to the uniform IPW estimator ranged from 0.47 to 1.16, far above the ratios 0.13–0.90 that an oracle proxy would reach. In clay transfers between soil libraries (S04, S05, S09, S10, S12), a large part of the failure was a systematic bias. Mean errors reached -0.79λ (S04) and -1.08λ (S10), and removing the mean bias removed 28 % and 45 % of the exceedances. A different reference laboratory or a different clay method shifts all predictions without making the affected spectra atypical, so T², Q and ensemble spread cannot locate the failing samples (AUC 0.60–0.74). In contrast, when failures concentrate in unusual samples (SOC transfers, S01–S03 and S08, AUC 0.89–0.98), the proxy is informative. Strict limits also make exceedances tail events that the diagnostics flag. The per-unit variance ratio did not predict the observed gain at $b$ = 0.05 (Spearman ρ = 0.25, p 0.305, n = 19). In the most informative case, S08 (VR 0.47), the shift was too small for any method: the predicted delay was 9,898 samples with uniform and 4,091 with adaptive sampling, against a window of 1,500. Diagnostic-guided sampling is therefore a cheap, validity-preserving option. It pays off when failures are tail events concentrated in atypical samples, and it should not be expected to accelerate detection of laboratory bias.

## 4.5 Ablation and robustness

On the 7 ablation units at $b$ = 0.10 (Table 4), no variant differed significantly from the full AV-A after Holm correction. Repeated on all 19 harmful units (Exp-X5, Table 4), AV-A was faster than a random proxy in 19 of 19 units (HL -24 samples, Holm p < 0.001), so the diagnostics carry real information. It was also faster than the doubly robust increment (as predicted by H4), the undiscounted bet, the mixture bet and the discount 0.98 (all 19 of 19, Holm p < 0.001). Against uniform sampling the direction held (15 of 19) but not significantly (Holm p 0.231). AV-A-lab was the fastest variant (mean RMD 552, against 582 for AV-A) but not different from AV-U-lab (8 better, 11 worse; p 0.953). Results for every variant are in Note S5.

Smaller $\alpha$ lengthened all delays in a similar proportion: AV-A mean RMD 937, 837 and 775 for α = 0.01, 0.05 and 0.10, against 954, 895 and 865 for B4-50k. With a gradient-boosting calibration, the ordering of methods was unchanged (S04: AV-A 318, AV-U 334, B4 237, B4-50k 410), with no pre-change false alarms. For the four corn properties monitored jointly, the family-wise false-alarm rate at the boundary was 0.3 % and 0.1 % with the $K/\alpha$ threshold (Table S10). All instrument transfers were detected (median delay 86 and 80 samples). After a 5,000-sample in-control period, detector mode shortened the AV-A delay in 10 of 11 harmful units (HL -47 samples, Holm p 0.006). It also beat B4-50k in 10 of 11. Detector mode guarantees an average run length rather than a probability of ever alarming, so it suits continuous process monitoring. Test mode suits verification statements.

Two practical complications were examined for AV-U-lab on the 21 study-1 units (exploratory, D19–D20; Tables S11 and S12; Note S5). Reference results arrive late. When they are used in sampling order, the wealth sequence is the same as without delay, so the guarantee holds and only the alarm moves: boundary false alarms stayed at or below 0.8 % in every unit, and a fixed turnaround of 500 samples raised the mean delay in harmful units from 697 to 1,026 samples. A noisier reference laboratory raises the observed exceedance rate. With reference noise as large as the calibration error, the in-control rate rose to 18.7 % and AV-U-lab alarmed in 36.4 % of streams; in the 59 unit–noise combinations that stayed at or below $p_0$ it alarmed in at most 0.5 %. The monitor tests the total error, so it cannot tell a degraded calibration from a degraded reference method.

The monitor is computationally trivial. It required 16 µs per sample and stores 8 numbers, compared with 20 µs for the PLS prediction, diagnostics and bagged spread.

## 4.6 Review-stage analyses: bias charts, risk tracking, real time order and planning

**Referenced-subsequence bet.** AV-U-lab was faster than AV-U in 18 of 19 harmful units and slower in none (HL -24 samples, CI -54 to -14). It was faster than B4-50k in 19 of 19 (HL -67, CI -109 to -43; Holm p < 0.001; Table 3). With the pre-registered discount 0.98 it was still faster than B4-50k in 17 units and slower in none (HL -33, CI -44 to -21). It remained slower than the oracle-horizon CUSUM (HL 71 samples). Its boundary false-alarm rate was 0.50 % over 2,000 samples and 3.54 % over 20,000 samples (largest unit 6.0 %).

**Risk tracking (B9).** The confidence-sequence monitor was valid (boundary false-alarm rate 0.01 %; 0.04 % over 20,000 samples) but conservative. AV-A was faster in 16 units and slower in none (HL -125 samples, CI -208 to -69), and AV-U-lab in 19 of 19. A confidence sequence must bound the rate at every level, whereas the betting test only has to reject one value, $p_0$.

**Bias chart (B8).** The bias CUSUM was the fastest label-based monitor in harmful units (mean RMD 323 samples, faster than AV-A in all 19), as expected when failures are bias-driven. But it answers a different question. Its alarm probability was 0.77 in the benign unit S11, where the calibration remained fit for purpose, and, designed for 2,000 samples, it alarmed in 50.23 % of 20,000-sample in-domain streams (Note S5).

**Real chronological order (Exp-X3, Fig. 7b, Table S13).** Exceedances were clustered in time, because samples from one site are scanned together: the largest exceedance rate in any 200 consecutive in-domain scans was 10–30 %, against an average of 4.0–5.6 %. Such episodes violate $H_0$ locally, although an analyst would call them in-control operation. AV-A alarmed in 0.8 % of chronological windows, AV-U-lab in 1.0 %, B9 in 0.0 % and the oracle-horizon CUSUM in 4.4 % (0.3 % in random order). The Q/T² CUSUM alarmed in 100.0 % (32.2 % in random order) and the conformal martingale in 67.4 % (18.4 %): spectra drift with scanning sessions even when predictions do not, so label-free alarms are of little use as evidence of calibration failure (Note S5).

**Planning (Exp-X4, Fig. 7a, Table S14).** For $p_1$ between 0.2 and 0.8, AV-U-lab needed 1.7–3.6 times the reference analyses of the lower bound of Section 2.5, AV-U 2.1–4.4 times and B9 2.9–4.5 times. The budget had almost no effect on the number of references, only on the number of samples. For $p_1$ = 0.3 at $b$ = 0.05, AV-U-lab needed 41 references on average, AV-U 49 and B9 74. A practical planning rule is therefore: expect about two to four times $\ln(1/\alpha)/\mathrm{KL}(p_1\Vert p_0)$ reference analyses after a change to rate $p_1$, and divide by $b$ to get samples.

**Worked example (Fig. 8).** Fig. 8 shows the first stream of unit S04 (KSSL vis-NIR to ICRAF-ISRIC, clay); the stream was not chosen by outcome. Before the transfer, exceedances among referenced samples tracked the tolerated $p_0$ times the number of references, and the wealth stayed near 1. After the transfer, 8 of the next 14 reference results exceeded $\lambda$ = 20.4 % clay. The referenced-subsequence bet reached $1/\alpha$ at sample 819 (319 samples after the change, 38 reference analyses in total), and AV-A at sample 857. At that moment the anytime-valid p-value is below 0.05, and the verification record consists only of the reference results, their sampling probabilities and the random draws.

## 4.7 Confirmatory replication on 40 new transfer units (study 2)

Of the 40 new units, 29 were harmful ($p_1$ up to 0.693; 13 of them below 0.20) and 11 benign. All three primary hypotheses were confirmed (Table 5). C1: the boundary false-alarm rate over 40,000 streams was 0.45 % for AV-U-lab (largest unit 1.0 %) and 0.27 % for AV-A (largest 0.6 %); AV-A-lab gave 0.66 % and B9 0.00 %. C2: AV-U-lab was faster than B4-50k in 28 of 29 harmful units, with one tie and no losses (HL -97 samples, CI -122 to -64; Holm p < 0.001). C3: it was faster than B9 in 28 of 29 (HL -255, CI -305 to -139). Both results held when the units were grouped by calibration (11 of 11 calibrations, p < 0.001) or by target library (8 of 8, p 0.008).

The secondary results were mixed. AV-A, the registered monitor of study 1, was faster than B4-50k in 20 of 29 units (HL -19, Holm p 0.003). Grouped by calibration, this was no longer significant (p 0.102). AV-A-lab was not faster than AV-U-lab (9 better, 19 worse; p 0.081), so S2 was not supported: on these units diagnostic-guided sampling added nothing to the referenced-subsequence bet. As expected, the oracle-horizon CUSUM remained faster than AV-U-lab in all units (HL 178 samples). Mean delays were long (AV-U-lab 1,113 of at most 1,500 samples) because many failures were moderate. Specificity was replicated: in the 11 benign units, the Q/T² CUSUM alarmed with mean probability 0.92, the conformal martingale 1.00, the bias chart 0.16 and AV-U-lab 0.00. Before the change, in in-domain data, the Q/T² CUSUM already alarmed in up to 0.585 of streams in some units.

## 4.8 Second confirmatory replication: other source libraries and a fruit matrix (study 3)

Of the 70 units, 46 were harmful (33 soil, 13 mango) and 24 benign. All primary hypotheses were confirmed (Table 6, Fig. 9a). D1: the boundary false-alarm rate over 70,000 streams was 0.44 % for AV-U-lab (largest unit 0.8 %) and 0.25 % for AV-A. D2 and D3: AV-U-lab was faster than B4-50k and than B9 in 42 of 46 harmful units each, with 4 ties and no losses (HL -74 and -185 samples; Holm p < 0.001). The result held within the soil part (30 of 33), within the mango part (12 of 13) and across the 21 clusters (21 of 21). Over studies 2 and 3 together, AV-U-lab was faster than both comparators in 70 of 75 harmful units and never slower. Most harmful mango units were close to $p_0$ (8 of 13 below 0.15), so the gains there were smaller (HL -32 samples).

The ISO 12099-type routine check (B10) alarmed in 92.6 % of 20,000-sample in-domain streams (95 % CI 92.2–93.0 %), against 1.10 % for AV-U-lab on the same streams (S4 confirmed). It was also the fastest monitor in harmful units (mean RMD 383 against 922), but it alarmed with mean probability 0.69 in the 24 benign units. The bias chart (0.23), the Q/T² CUSUM (0.64) and the conformal martingale (0.89) also alarmed there. The anytime-valid monitors stayed at 0.00. A routine check without multiplicity control does not distinguish a failing calibration from a working one: it eventually alarms on both.

A fairer comparison corrects the routine check for repeated testing (exploratory, D21; Tables S15 and S16; Note S5). In B10-spend, check $k$ is run at level $\alpha_k = 6\alpha/(\pi^2 k^2)$, split equally between the bias and the SEP test. Because $\sum_k \alpha_k = \alpha$, the false-alarm probability is at most $\alpha$ for any number of checks if the batch errors are normal with the validation bias and SEP; with simulated normal errors it was 3.1 % over 20,000 samples. On the study-3 in-domain streams, all of which met the requirement, it was still 56.5 % (95 % CI 55.7–57.4 %). The SEP F-test alone gave 53.6 % and the bias test 11.1 %: the real errors had heavy tails (excess kurtosis up to 74), which the F-test does not allow for. B10-spend was faster than AV-U-lab in 32 of 46 harmful units, but it alarmed with mean probability 0.33 in benign units. The routine check tests whether the errors are unchanged since validation, which is rarely exactly true; AV-OPV tests whether the calibration is still fit for purpose, with an exceedance indicator that needs no distributional assumption.

Real scan order (S6; Fig. 9b) was more demanding for mango than for soil. The 13,418 in-domain spectra came from 19 scanning days. Exceedances clustered by day and harvest lot, so many 2,000-spectrum windows contained stretches in which the requirement was locally violated: in 113 of 200 windows, some 200 consecutive spectra exceeded λ in more than $2p_0$ of cases. AV-U-lab alarmed in 28.5 % of chronological windows (random order 0.0 %), AV-A in 24.5 % and B9 in 12.5 %. All these alarms occurred in windows with such a stretch; in the other 87 windows the alarm rate was 0.0 % for AV-U-lab, AV-A, B9 and B4-50k. The bias chart, B10 and the label-free monitors alarmed in 26.4–89.7 % of those windows. This stratification was added after S6 had been seen (D18; Table S17). Systematic sampling of every 20th spectrum gave 24.5 % in date order and 1.0 % in random order. It did no visible harm here, but its validity is not guaranteed.

## 4.9 Practical recommendations

The following steps implement OPV with AV-OPV.

1. State the fitness-for-purpose requirement as $(\lambda, p_0)$. Ideally $\lambda$ comes from the analytical target profile. Otherwise use, for example, the 95th percentile of validation errors with $p_0$ = 0.10. Because $E_t$ compares the prediction with a reference result, $\lambda$ must allow for the uncertainty of the reference method as well as of the calibration. Choose $\alpha$, and choose a reference budget from the delay–budget curve (Fig. 5b).
2. Plan the budget with the rule of Section 4.6 for the smallest failure rate $p_1$ that matters. Draw reference samples with known probabilities. By default, sample uniformly and bet on the referenced samples only (AV-U-lab), the variant confirmed in studies 2 and 3. Randomise the selection; do not replace it with a fixed schedule. Use sampling proportional to $\sqrt{g}$ only when failures are expected to be tail events, such as under strict limits.
3. Update the e-process with each reference result and report $W_t$. The anytime-valid p-value $1/\max_{s\le t}W_s$ can be quoted in verification reports. Record the sampling probability and the random draw for every sample, so that an auditor can verify the guarantee. If a reference result is late, wait for it before using later results; this delays the alarm but keeps the guarantee.
4. Keep the reference method under its own quality control (control samples, proficiency tests). The monitor cannot tell a noisier reference laboratory from a failing calibration.
5. Treat spectral Q/T² alarms as triggers for investigation, not as evidence of failure. In real time order they occurred in most in-control windows. Do not use repeated ISO 12099-type batch checks as a stopping rule. Without multiplicity control they alarm almost surely over a long deployment. With it, the SEP F-test still reacts to heavy-tailed errors and to harmless changes, so a batch-check alarm calls for investigation, not for recalibration.
6. Expect batch structure. Alarms in real order coincided with lots or scanning days in which the calibration really failed; investigate the lot, not only the instrument.
7. With several properties, use the $K/\alpha$ threshold and a shared sampling rule.

The monitor can run indefinitely without recalibration of its threshold. After an alarm and corrective action (recalibration, standardisation, or a corrected reference method), a new monitoring period starts with $W_0=1$. Because the e-process is insensitive to the bias-versus-dispersion distinction, a simple chart of the mean difference between reference and prediction (bias check [10]) remains a useful complement for diagnosing *why* an alarm occurred. It is the faster detector when bias is the expected failure mode and when any bias is unacceptable. It should not decide fitness for purpose on its own, because it also flags biases that the acceptance limit tolerates.

## 4.10 Limitations

- Bias-driven failures. Moderate failures within a few percentage points of $p_0$ need many reference analyses with any valid method, and diagnostic-guided sampling does not help with bias-driven failures.
- Simulated deployments. Most deployments were simulated by resampling real pools, and no prospective deployment in a working laboratory was possible. Real scan-date order was available for KSSL vis-NIR (Exp-X3) and mango (S6) only, and overlapping windows of one pool are not independent replicates. The long-horizon null used sampling with replacement from finite pools.
- Small pools. For corn, the in-domain pool coincides with the validation set (80 samples only). The small target pools (30 corn samples; 333 for S08; 460 tablets) were resampled with replacement, so post-change streams repeat the same samples.
- Tuning. The discount γ was tuned on synthetic data after one real smoke test (D4). With the registered value, the advantage of AV-A over the long-horizon CUSUM was not significant in study 1. In study 2 it was significant per unit but not per calibration. The advantage of AV-U-lab was confirmed in two pre-registered studies with three source libraries and two matrices (soil, mango), but all data were archival and the fruit matrix was represented by one data set.
- Horizon-specific baselines. Charts can be recalibrated to long horizons, and we compared against such a chart (B4-50k). Charts with more refined design (other shift sizes than $2p_0$, adaptive CUSUM or charts using diagnostic-weighted sampling) may perform better. All baselines used uniform sampling. The bias chart (B8) and risk tracking (B9) were implemented by us from the published descriptions.
- Independence. Units that share a calibration or a target library are correlated. Cluster-level tests (Sections 4.7 and 4.8; pre-registered in study 3) gave the same conclusions for AV-U-lab. In mango, replicate spectra of one fruit and fruits of one lot are correlated within a stream.

# 5. Conclusions

Anytime-valid betting e-processes turn the ongoing performance verification of multivariate calibrations into a formal sequential test of a total-error requirement. The false-alarm guarantee does not depend on the deployment length, on non-stationary in-control behaviour or on how reference analyses are allocated, and an information bound tells the analyst how many reference analyses a failure will cost. On 21 calibration-transfer units, classical charts lost their error control beyond their design horizon, and label-free spectral monitors alarmed in most in-control windows of real scan order. The price of horizon-free validity is speed: charts tuned to a known short horizon detected failures sooner, and the pre-registered e-process beat a chart designed for a comparably long horizon only with a tuned discount. Betting on the referenced samples alone, found during review, was confirmed in two pre-registered studies on 110 new units (three source libraries, six soil properties and a fruit matrix). It kept the guarantee and detected faster than the long-horizon CUSUM and than confidence-sequence risk tracking in 70 of 75 harmful units, never slower. Routine ISO 12099-type batch checks alarmed in almost every long in-control deployment, and in most of them even with multiplicity correction. Diagnostic-guided allocation never compromised validity but helped only under strict acceptance limits. These results give analysts a defensible, budgeted procedure for Stage 3 of the analytical procedure life cycle, with realistic expectations of its speed.

# CRediT authorship contribution statement

[To be completed by the authors: Conceptualization; Methodology; Software; Validation; Formal analysis; Data curation; Writing – original draft; Writing – review & editing; Visualization.]

# Declaration of competing interest

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

# Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the authors used an AI assistant (Claude, Anthropic) for literature screening, code development, analysis and drafting. After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the published article.

# Data availability

All data are public: OSSL v1.3 (https://storage.googleapis.com/soilspec4gg-public/; CC-BY 4.0) the corn and IDRC 2002 tablet data sets distributed by Eigenvector Research, and the mango dry-matter data set (Mendeley Data, doi:10.17632/46htwnp833; CC BY 4.0). Code, configuration, the three pre-registrations, raw per-replication results and a download script with checksums are provided as Supplementary material [repository link to be added on acceptance].

# Appendix A. Supplementary data

Supplementary data to this article: Notes S1–S5 (planning bounds; data sources, splits and checksums; pre-registrations and deviation log; use of the monitoring script; extended results) and Tables S1–S17.

# Acknowledgements

We thank the providers of the Open Soil Spectral Library, the KSSL, LUCAS, ICRAF-ISRIC, AfSIS, NEON and partner libraries, Eigenvector Research, and the providers of the mango dry-matter data set (N. Anderson, K. Walsh, P. Subedi and J. Walsh) for public data.

# Funding

[To be completed by the authors.]

# References

[1] United States Pharmacopeia, General Chapter <1220> Analytical Procedure Life Cycle, USP–NF, United States Pharmacopeial Convention, Rockville, MD, official 1 May 2022.

[2] International Council for Harmonisation of Technical Requirements for Pharmaceuticals for Human Use, ICH Q14: Analytical Procedure Development, Step 4, 2023.

[3] International Council for Harmonisation of Technical Requirements for Pharmaceuticals for Human Use, ICH Q2(R2): Validation of Analytical Procedures, Step 4, 2023.

[4] B. M. Wise, R. T. Roginski, A Calibration Model Maintenance Roadmap, IFAC-PapersOnLine 48 (2015) 260–265. https://doi.org/10.1016/j.ifacol.2015.08.191

[5] R. N. Feudale, N. A. Woody, H. Tan, A. J. Myles, S. D. Brown, J. Ferré, Transfer of multivariate calibration models: a review, Chemometrics and Intelligent Laboratory Systems 64 (2002) 181–192. https://doi.org/10.1016/s0169-7439(02)00085-0

[6] J. J. Workman, A Review of Calibration Transfer Practices and Instrument Differences in Spectroscopy, Applied Spectroscopy 72 (2018) 340–365. https://doi.org/10.1177/0003702817736064

[7] J. E. Jackson, G. S. Mudholkar, Control Procedures for Residuals Associated With Principal Component Analysis, Technometrics 21 (1979) 341–349. https://doi.org/10.1080/00401706.1979.10489779

[8] T. Kourti, J. F. MacGregor, Process analysis, monitoring and diagnosis, using multivariate projection methods, Chemometrics and Intelligent Laboratory Systems 28 (1995) 3–21. https://doi.org/10.1016/0169-7439(95)80036-9

[9] P. Nomikos, J. F. MacGregor, Multivariate SPC Charts for Monitoring Batch Processes, Technometrics 37 (1995) 41–59. https://doi.org/10.1080/00401706.1995.10485888

[10] ISO 12099:2017, Animal feeding stuffs, cereals and milled cereal products — Guidelines for the application of near infrared spectrometry, International Organization for Standardization, Geneva, 2017.

[11] E. S. Page, Continuous inspection schemes, Biometrika 41 (1954) 100–115. https://doi.org/10.1093/biomet/41.1-2.100

[12] S. W. Roberts, Control Chart Tests Based on Geometric Moving Averages, Technometrics 1 (1959) 239–250. https://doi.org/10.1080/00401706.1959.10489860

[13] M. R. Reynolds, Z. G. Stoumbos, A CUSUM Chart for Monitoring a Proportion When Inspecting Continuously, Journal of Quality Technology 31 (1999) 87–108. https://doi.org/10.1080/00224065.1999.11979900

[14] P.N. Bhargav Teja, D.m. S, Group-conformal calibration of near-infrared prediction intervals for new seasons, instruments and regions using PLS diagnostics, Talanta 314 (2027) 130941. https://doi.org/10.1016/j.talanta.2026.130941

[15] J. Ville, Étude critique de la notion de collectif, Gauthier-Villars, Paris, 1939.

[16] A. Ramdas, P. Grünwald, V. Vovk, G. Shafer, Game-Theoretic Statistics and Safe Anytime-Valid Inference, Statistical Science 38 (2023) 576–601. https://doi.org/10.1214/23-sts894

[17] V. Vovk, R. Wang, E-values: Calibration, combination and applications, The Annals of Statistics 49 (2021) 1736–1754. https://doi.org/10.1214/20-aos2020

[18] P. Grünwald, R. de Heide, W. Koolen, Safe testing, Journal of the Royal Statistical Society Series B: Statistical Methodology 86 (2024) 1091–1128. https://doi.org/10.1093/jrsssb/qkae011

[19] I. Waudby-Smith, A. Ramdas, Estimating means of bounded random variables by betting, Journal of the Royal Statistical Society Series B: Statistical Methodology 86 (2024) 1–27. https://doi.org/10.1093/jrsssb/qkad009

[20] S. R. Howard, A. Ramdas, J. McAuliffe, J. Sekhon, Time-uniform, nonparametric, nonasymptotic confidence sequences, The Annals of Statistics 49 (2021) 1055–1080. https://doi.org/10.1214/20-aos1991

[21] J. Shin, A. Ramdas, A. Rinaldo, E-detectors: A Nonparametric Framework for Sequential Change Detection, The New England Journal of Statistics in Data Science (2023) 229–260. https://doi.org/10.51387/23-nejsds51

[22] A. Podkopaev, A. K. Ramdas, Tracking the risk of a deployed model and detecting harmful distribution shifts, in: International Conference on Learning Representations (ICLR), 2022. https://doi.org/10.48550/arxiv.2110.06177

[23] V. Vovk, I. Petej, I. Nouretdinov, E. Ahlberg, L. Carlsson, A. Gammerman, Retrain or not retrain: Conformal test martingales for change-point detection, in: Proceedings of the Symposium on Conformal and Probabilistic Prediction with Applications, PMLR, 2021. https://doi.org/10.48550/arxiv.2102.10439

[24] D. Prinster, X. Han, A. Liu, S. Saria, WATCH: Adaptive Monitoring for AI Deployments via Weighted-Conformal Martingales, in: Proceedings of the International Conference on Machine Learning (ICML), 2025. https://doi.org/10.48550/arxiv.2505.04608

[25] S. Bates, E. Candès, L. Lei, Y. Romano, M. Sesia, Testing for outliers with conformal p-values, The Annals of Statistics 51 (2023) 149–178. https://doi.org/10.1214/22-aos2244

[26] Z. Xu, N. Karampatziakis, P. Mineiro, Active, anytime-valid risk controlling prediction sets, in: Advances in Neural Information Processing Systems (NeurIPS), 2024. https://doi.org/10.52202/079017-1920

[27] J. Kossen, S. Farquhar, Y. Gal, T. Rainforth, Active Testing: Sample-Efficient Model Evaluation, in: Proceedings of the International Conference on Machine Learning (ICML), 2021. https://doi.org/10.48550/arxiv.2103.05331

[28] H. Imberg, J. Jonasson, M. Axelson-Fisk, Optimal sampling in unbiased active learning, in: Proceedings of the International Conference on Artificial Intelligence and Statistics (AISTATS), 2020.

[29] H. Schmutz, H. Kadri, T. Artières, Online Active Testing: Adaptive Importance Sampling for Unbiased Risk Estimation in Data Streams, arXiv:2612.05567 (preprint), 2026. https://arxiv.org/abs/2612.05567

[30] A. N. Angelopoulos, S. Bates, C. Fannjiang, M. I. Jordan, T. Zrnic, Prediction-powered inference, Science 382 (2023) 669–674. https://doi.org/10.1126/science.adi6000

[31] V. Kilian, S. Cortinovis, F. Caron, Anytime-valid, Bayes-assisted, Prediction-Powered Inference, in: Advances in Neural Information Processing Systems (NeurIPS), 2025. https://doi.org/10.52202/085713-0033

[32] P. Hubert, J.-J. Nguyen-Huu, B. Boulanger, E. Chapuzet, P. Chiap, N. Cohen, et al., Harmonization of strategies for the validation of quantitative analytical procedures, Journal of Pharmaceutical and Biomedical Analysis 36 (2004) 579–586. https://doi.org/10.1016/j.jpba.2004.07.027

[33] D. G. Horvitz, D. J. Thompson, A Generalization of Sampling Without Replacement from a Finite Universe, Journal of the American Statistical Association 47 (1952) 663–685. https://doi.org/10.1080/01621459.1952.10483446

[34] J. M. Robins, A. Rotnitzky, L. P. Zhao, Estimation of Regression Coefficients When Some Regressors are not Always Observed, Journal of the American Statistical Association 89 (1994) 846–866. https://doi.org/10.1080/01621459.1994.10476818

[35] N. Faber, X.-H. Song, P. Hopke, Sample-specific standard error of prediction for partial least squares regression, TrAC Trends in Analytical Chemistry 22 (2003) 330–334. https://doi.org/10.1016/s0165-9936(03)00503-x

[36] G. Lorden, Procedures for Reacting to a Change in Distribution, The Annals of Mathematical Statistics 42 (1971) 1897–1908. https://doi.org/10.1214/aoms/1177693055

[37] J. L. Safanelli, T. Hengl, L. L. Parente, R. Minarik, D. E. Bloom, K. Todd-Brown, et al., Open Soil Spectral Library (OSSL): Building reproducible soil calibration models through open development and community engagement, PLOS ONE 20 (2025) e0296545. https://doi.org/10.1371/journal.pone.0296545

[38] R. Viscarra Rossel, T. Behrens, E. Ben-Dor, D. Brown, J. Demattê, K. Shepherd, et al., A global spectral library to characterize the world's soil, Earth-Science Reviews 155 (2016) 198–230. https://doi.org/10.1016/j.earscirev.2016.01.012

[39] A. Orgiazzi, C. Ballabio, P. Panagos, A. Jones, O. Fernández‐Ugalde, LUCAS Soil, the largest expandable soil dataset for Europe: a review, European Journal of Soil Science 69 (2018) 140–153. https://doi.org/10.1111/ejss.12499

[40] J. L. Safanelli, J. Sanderman, D. Bloom, K. Todd-Brown, L. L. Parente, T. Hengl, et al., An interlaboratory comparison of mid-infrared spectra acquisition: Instruments and procedures matter, Geoderma 440 (2023) 116724. https://doi.org/10.1016/j.geoderma.2023.116724

[41] International Diffuse Reflectance Conference 2002 shootout data set (pharmaceutical tablets), distributed by Eigenvector Research, https://eigenvector.com/wp-content/uploads/2019/06/nir_shootout_2002.mat_.zip (accessed 23 December 2026).

[42] Corn NIR data set (Cargill; instruments m5, mp5, mp6), distributed by Eigenvector Research, https://eigenvector.com/wp-content/uploads/2019/06/corn.mat_.zip (accessed 23 December 2026).

[43] R. J. Barnes, M. S. Dhanoa, S. J. Lister, Standard Normal Variate Transformation and De-Trending of Near-Infrared Diffuse Reflectance Spectra, Applied Spectroscopy 43 (1989) 772–777. https://doi.org/10.1366/0003702894202201

[44] A. Savitzky, M. J. E. Golay, Smoothing and Differentiation of Data by Simplified Least Squares Procedures, Analytical Chemistry 36 (1964) 1627–1639. https://doi.org/10.1021/ac60214a047

[45] Å. Rinnan, F. v. d. Berg, S. B. Engelsen, Review of the most common pre-processing techniques for near-infrared spectra, TrAC Trends in Analytical Chemistry 28 (2009) 1201–1222. https://doi.org/10.1016/j.trac.2009.07.007

[46] S. Wold, M. Sjöström, L. Eriksson, PLS-regression: a basic tool of chemometrics, Chemometrics and Intelligent Laboratory Systems 58 (2001) 109–130. https://doi.org/10.1016/s0169-7439(01)00155-1

[47] M. Stone, Cross-Validatory Choice and Assessment of Statistical Predictions, Journal of the Royal Statistical Society Series B: Statistical Methodology 36 (1974) 111–133. https://doi.org/10.1111/j.2517-6161.1974.tb00994.x

[48] V. Vovk, A. Gammerman, G. Shafer, Algorithmic Learning in a Random World, Springer International Publishing, 2022. https://doi.org/10.1007/978-3-031-06649-8

[49] C. J. Clopper, E. S. Pearson, The use of confidence or fiducial limits illustrated in the case of the binomial, Biometrika 26 (1934) 404–413. https://doi.org/10.1093/biomet/26.4.404

[50] F. Wilcoxon, Individual Comparisons by Ranking Methods, Biometrics Bulletin 1 (1945) 80. https://doi.org/10.2307/3001968

[51] S. Holm, A Simple Sequentially Rejective Multiple Test Procedure, Scandinavian Journal of Statistics 6 (1979) 65–70.

[52] D. S. Kerby, The Simple Difference Formula: An Approach to Teaching Nonparametric Correlation, Comprehensive Psychology 3 (2014) 11.IT.3.1. https://doi.org/10.2466/11.it.3.1

[53] J. L. Hodges, E. L. Lehmann, Estimates of Location Based on Rank Tests, The Annals of Mathematical Statistics 34 (1963) 598–611. https://doi.org/10.1214/aoms/1177704172

[54] B. Efron, Bootstrap Methods: Another Look at the Jackknife, The Annals of Statistics 7 (1979) 1–26. https://doi.org/10.1214/aos/1176344552

[55] J. Demšar, Statistical Comparisons of Classifiers over Multiple Data Sets, Journal of Machine Learning Research 7 (2006) 1–30.

[56] A. N.t., W. K.b., S. P.p., H. C.h., Achieving robustness across season, location and cultivar for a NIRS model for intact mango fruit dry matter content, Postharvest Biology and Technology 168 (2020) 111202. https://doi.org/10.1016/j.postharvbio.2020.111202

[57] N. Anderson, K. Walsh, P. Subedi, J. Walsh, Mango DMC and NIR spectra, Mendeley Data, version 6, file MangoDMC_NIR_Data_v4.csv, https://doi.org/10.17632/46htwnp833.6 (accessed 23 December 2026).

[58] Y. Wang, D. J. Veltkamp, B. R. Kowalski, Multivariate instrument standardization, Analytical Chemistry 63 (1991) 2750–2756. https://doi.org/10.1021/ac00023a016

[59] R. Nikzad-Langerodi, W. Zellinger, E. Lughofer, S. Saminger-Platz, Domain-Invariant Partial-Least-Squares Regression, Analytical Chemistry 90 (2018) 6693–6701. https://doi.org/10.1021/acs.analchem.8b00498


# Tables

**Table 1.** Monitoring units. λ, acceptance limit (95th percentile of absolute validation error; units of the property). p₁, target exceedance rate. Units with p₁ ≤ p₀ = 0.10 are benign.

| Unit         | Transfer (property)                            |   LV |      λ |   n cal |   n target |   RMSEP target |   Bias target |   p in-domain |   p₁ target |
|:-------------|:-----------------------------------------------|-----:|-------:|--------:|-----------:|---------------:|--------------:|--------------:|------------:|
| S01          | KSSL muglight 2010-12 -> KSSL muglight 2014-15 |   20 |  8.25  |    9733 |       3482 |         11.6   |       -1.46   |         0.04  |       0.089 |
| S02          | KSSL muglight -> KSSL contact probe            |   16 |  7.33  |    9756 |       1318 |         10.1   |        0.145  |         0.048 |       0.105 |
| S03          | KSSL -> LUCAS (SOC)                            |   17 |  6.46  |    9822 |       6000 |          7.31  |       -3.96   |         0.056 |       0.106 |
| S04          | KSSL -> ICRAF-ISRIC (clay)                     |   11 | 20.4   |    8111 |       3739 |         25.1   |      -16.2    |         0.056 |       0.344 |
| S05          | KSSL -> BESB (clay)                            |   12 | 21.1   |    8142 |       6000 |         25.7   |      -13      |         0.042 |       0.319 |
| S06          | KSSL -> Geocradle (clay)                       |   14 | 21.6   |    8161 |       1676 |         20.4   |      -11.4    |         0.047 |       0.201 |
| S07          | KSSL -> LUCAS (pH)                             |   23 |  1.53  |    8356 |       6000 |          3.99  |        3.79   |         0.051 |       0.978 |
| S08          | KSSL MIR -> NEON soils scanned at WCRC (SOC)   |   21 |  2.74  |   12004 |        333 |          4.09  |        1.37   |         0.052 |       0.138 |
| S09          | KSSL MIR -> ICRAF-ISRIC (clay)                 |   20 | 13     |   12006 |       3738 |         12.4   |       -0.243  |         0.054 |       0.228 |
| S10          | KSSL MIR -> AfSIS-1 (clay)                     |   15 | 13     |   12000 |       1896 |         20.3   |      -14.1    |         0.061 |       0.586 |
| S11          | KSSL MIR -> AfSIS-1 (pH)                       |   23 |  1.19  |   12005 |       1904 |          0.65  |        0.356  |         0.053 |       0.062 |
| S12          | KSSL MIR -> CAF (clay)                         |   22 | 12.7   |   12001 |        494 |         18.9   |        0.2    |         0.056 |       0.498 |
| S13          | Tablets instrument 1 -> instrument 2 (API)     |    5 |  7.83  |     155 |        460 |          6.3   |       -1.73   |         0.035 |       0.122 |
| S14-moisture | Corn m5 -> mp6 (4 properties) (moisture)       |    5 |  0.37  |      50 |         30 |          1.81  |       -1.77   |         0.067 |       1     |
| S14-oil      | Corn m5 -> mp6 (4 properties) (oil)            |   13 |  0.1   |      50 |         30 |          0.257 |        0.235  |         0.067 |       0.9   |
| S14-protein  | Corn m5 -> mp6 (4 properties) (protein)        |   10 |  0.193 |      50 |         30 |          1.49  |       -1.48   |         0.067 |       1     |
| S14-starch   | Corn m5 -> mp6 (4 properties) (starch)         |   17 |  0.192 |      50 |         30 |          1.38  |        1.35   |         0.067 |       1     |
| S15-moisture | Corn m5 -> mp5 (4 properties) (moisture)       |    3 |  0.279 |      50 |         30 |          1.39  |       -1.37   |         0.067 |       1     |
| S15-oil      | Corn m5 -> mp5 (4 properties) (oil)            |    3 |  0.165 |      50 |         30 |          0.116 |        0.0477 |         0.067 |       0.167 |
| S15-protein  | Corn m5 -> mp5 (4 properties) (protein)        |    8 |  0.248 |      50 |         30 |          0.918 |       -0.899  |         0.067 |       1     |
| S15-starch   | Corn m5 -> mp5 (4 properties) (starch)         |   14 |  0.233 |      50 |         30 |          2.22  |        2.2    |         0.067 |       1     |

**Table 2.** Pre-registered comparison of AV-A with each monitor over the 19 harmful units at b = 0.05. Δ = RMD(AV-A) − RMD(comparator), in samples; negative values favour AV-A. HL, Hodges–Lehmann estimate with bootstrap 95 % CI. p, two-sided Wilcoxon signed-rank, Holm-adjusted. r, matched-pairs rank-biserial correlation (positive favours AV-A).

| Comparator                           | Error control                                   |   Mean RMD | AV-A better/tie/worse   | HL Δ (95 % CI)   | p (Holm)   | r     |
|:-------------------------------------|:------------------------------------------------|-----------:|:------------------------|:-----------------|:-----------|:------|
| AV-A (proposed)                      | anytime-valid                                   |        741 | –                       | –                | –          | –     |
| AV-U (uniform)                       | anytime-valid                                   |        733 | 7/0/12                  | 4 (-7 to 19)     | 0.675      | -0.22 |
| B1 periodic binomial                 | invalid (no multiplicity control)               |        641 | 8/0/11                  | 93 (-17 to 205)  | 0.675      | -0.33 |
| B2 Bonferroni binomial               | valid only for the planned number of looks      |        784 | 10/0/9                  | -49 (-79 to 5)   | 0.675      | 0.37  |
| B3 p-chart                           | valid only for the planned horizon              |        784 | 10/0/9                  | -49 (-79 to 5)   | 0.675      | 0.37  |
| B4 CUSUM (oracle horizon)            | valid only at the known horizon (2,000; oracle) |        597 | 0/0/19                  | 121 (54 to 210)  | <0.001     | -1.00 |
| B4-50k CUSUM                         | valid up to 50,000 samples                      |        777 | 15/3/1                  | -33 (-50 to -20) | <0.001     | 0.97  |
| B5 EWMA (oracle horizon)             | valid only at the known horizon (2,000; oracle) |        595 | 0/0/19                  | 122 (72 to 200)  | <0.001     | -1.00 |
| B6 Q/T² CUSUM (label-free)           | label-free (does not test H0)                   |         16 | 0/0/18                  | 773 (216 to 884) | <0.001     | -1.00 |
| B7 conformal martingale (label-free) | label-free (does not test H0)                   |         27 | 0/0/19                  | 788 (295 to 934) | <0.001     | -1.00 |

**Table 3.** Review-stage comparisons over the 19 harmful units at b = 0.05 (exploratory; not pre-registered; separate Holm families). Δ = RMD(reference) − RMD(comparator), in samples; negative values favour the reference monitor. γ, discount of the betting fraction.

| Reference                     | Comparator                     | Mean RMD (ref / comp)   | Ref better/tie/worse   | HL Δ (95 % CI)     | p (Holm)   |
|:------------------------------|:-------------------------------|:------------------------|:-----------------------|:-------------------|:-----------|
| AV-A (γ 0.98, pre-registered) | AV-U (γ 0.98)                  | 793 / 771               | 4/2/13                 | 17 (3 to 33)       | 0.022      |
| AV-A (γ 0.98, pre-registered) | B4 CUSUM (oracle horizon)      | 793 / 597               | 0/0/19                 | 157 (94 to 288)    | <0.001     |
| AV-A (γ 0.98, pre-registered) | B4-50k CUSUM                   | 793 / 777               | 6/3/10                 | 10 (-1 to 33)      | 0.233      |
| AV-A (γ 0.90)                 | B8 bias CUSUM (oracle horizon) | 741 / 323               | 0/0/19                 | 377 (170 to 657)   | <0.001     |
| AV-A (γ 0.90)                 | B9 risk tracking (CM-EB)       | 741 / 884               | 16/3/0                 | -125 (-208 to -69) | <0.001     |
| AV-A (γ 0.90)                 | AV-U-lab (γ 0.90)              | 741 / 698               | 2/0/17                 | 30 (12 to 67)      | <0.001     |
| AV-U-lab (γ 0.90)             | AV-U (γ 0.90)                  | 698 / 733               | 18/1/0                 | -24 (-54 to -14)   | <0.001     |
| AV-U-lab (γ 0.90)             | B9 risk tracking (CM-EB)       | 698 / 884               | 19/0/0                 | -147 (-274 to -84) | <0.001     |
| AV-U-lab (γ 0.90)             | B8 bias CUSUM (oracle horizon) | 698 / 323               | 0/0/19                 | 304 (131 to 612)   | <0.001     |
| AV-U-lab (γ 0.90)             | B4 CUSUM (oracle horizon)      | 698 / 597               | 0/0/19                 | 71 (37 to 150)     | <0.001     |
| AV-U-lab (γ 0.90)             | B4-50k CUSUM                   | 698 / 777               | 19/0/0                 | -67 (-109 to -43)  | <0.001     |
| AV-U-lab (γ 0.98)             | B9 risk tracking (CM-EB)       | 743 / 884               | 17/2/0                 | -112 (-213 to -63) | <0.001     |
| AV-U-lab (γ 0.98)             | B4-50k CUSUM                   | 743 / 777               | 17/2/0                 | -33 (-44 to -21)   | <0.001     |

**Table 4.** Ablation at b = 0.10. Mean restricted delay (samples) over the 7 pre-registered proxy-development units and over all 19 harmful units (Exp-X5, exploratory). AV-A better/tie/worse and Holm-adjusted Wilcoxon p compare the full method with each variant over the 19 units. Maximum pre-change false-alarm rate over the 19 units. Sorted by the 19-unit mean.

| Variant                                                 | Mean RMD, 7 units   |   Mean RMD, 19 units | AV-A better/tie/worse (19)   | p (Holm, 19)   |   Max pre-change FA (19) |
|:--------------------------------------------------------|:--------------------|---------------------:|:-----------------------------|:---------------|-------------------------:|
| Adaptive, centred bet (AV-A-lab)                        | –                   |                  552 | 0/0/19                       | <0.001         |                     0    |
| Uniform, bet on referenced samples (AV-U-lab)           | –                   |                  567 | 6/0/13                       | 1.000          |                     0    |
| Proxy: T² + Q                                           | 519                 |                  581 | –                            | –              |                     0    |
| π_min = b/2                                             | 510                 |                  581 | 11/1/7                       | 1.000          |                     0    |
| Full method (adaptive, IPW, discounted aGRAPA γ = 0.90) | 506                 |                  582 | –                            | –              |                     0    |
| π_min = b/8                                             | 503                 |                  582 | 8/6/5                        | 1.000          |                     0    |
| Proxy: bagged spread only                               | 511                 |                  582 | 11/2/6                       | 1.000          |                     0    |
| Proxy: Q only                                           | 516                 |                  583 | 10/2/7                       | 1.000          |                     0    |
| Proxy: T² only                                          | 519                 |                  588 | 12/2/5                       | 1.000          |                     0    |
| Hedge over 5 discounts                                  | 508                 |                  588 | 10/0/9                       | 1.000          |                     0    |
| Uniform sampling                                        | 537                 |                  593 | 15/0/4                       | 0.231          |                     0    |
| Random proxy                                            | 536                 |                  615 | 19/0/0                       | <0.001         |                     0    |
| Discount 0.98 (pre-registered value)                    | 554                 |                  637 | 19/0/0                       | <0.001         |                     0    |
| Mixture over fixed bets                                 | 569                 |                  667 | 19/0/0                       | <0.001         |                     0.01 |
| Undiscounted aGRAPA                                     | 588                 |                  688 | 19/0/0                       | <0.001         |                     0    |
| Uniform + doubly robust                                 | 749                 |                  857 | –                            | –              |                     0    |
| Doubly robust increment                                 | 745                 |                  859 | 19/0/0                       | <0.001         |                     0    |

**Table 5.** Confirmatory replication (study 2; pre-registered) over the 29 harmful units among 40 new KSSL-to-OSSL transfer units at b = 0.05. Δ = RMD(reference) − RMD(comparator), in samples; negative values favour the reference. Holm correction within the primary (C2, C3) and secondary (S1–S3) families. Last column: exploratory Wilcoxon test across the 11 calibrations that contain harmful units, after averaging differences within each.

| Hypothesis     | Reference vs comparator               | Mean RMD (ref / comp)   | Ref better/tie/worse   | HL Δ (95 % CI)      | p (Holm)   | p, clustered by calibration   |
|:---------------|:--------------------------------------|:------------------------|:-----------------------|:--------------------|:-----------|:------------------------------|
| C2 (primary)   | AV-U-lab vs B4-50k CUSUM              | 1113 / 1207             | 28/1/0                 | -97 (-122 to -64)   | <0.001     | <0.001                        |
| C3 (primary)   | AV-U-lab vs B9 risk tracking (CM-EB)  | 1113 / 1349             | 28/1/0                 | -255 (-305 to -139) | <0.001     | <0.001                        |
| S1 (secondary) | AV-A vs B4-50k CUSUM                  | 1185 / 1207             | 20/2/7                 | -19 (-36 to -4)     | 0.003      | 0.102                         |
| S2 (secondary) | AV-A-lab vs AV-U-lab                  | 1125 / 1113             | 9/1/19                 | 7 (-1 to 21)        | 0.081      | –                             |
| S3 (secondary) | AV-U-lab vs B4 CUSUM (oracle horizon) | 1113 / 935              | 0/0/29                 | 178 (129 to 217)    | <0.001     | –                             |

**Table 6.** Second confirmatory replication (study 3; pre-registered) at b = 0.05: 46 soil units with LUCAS or ICRAF-ISRIC source calibrations and 24 mango season × instrument units. Δ = RMD(AV-U-lab) − RMD(comparator), in samples; negative values favour AV-U-lab. Holm correction within the primary (D2, D3) and secondary (S1–S3) families. For clusters, the median of cluster-mean differences is given.

| Hypothesis     | Units                                | AV-U-lab vs              |   n | Better/tie/worse   | HL Δ (95 % CI)      | p (Holm)   |
|:---------------|:-------------------------------------|:-------------------------|----:|:-------------------|:--------------------|:-----------|
| D2 (primary)   | all harmful                          | B4-50k CUSUM             |  46 | 42/4/0             | -74 (-98 to -51)    | <0.001     |
| D3 (primary)   | all harmful                          | B9 risk tracking (CM-EB) |  46 | 42/4/0             | -185 (-234 to -119) | <0.001     |
| S1 (secondary) | soil (LUCAS, ICRAF sources)          | B4-50k CUSUM             |  33 | 30/3/0             | -86 (-107 to -68)   | <0.001     |
| S1 (secondary) | soil (LUCAS, ICRAF sources)          | B9 risk tracking (CM-EB) |  33 | 30/3/0             | -208 (-277 to -145) | <0.001     |
| S2 (secondary) | mango                                | B4-50k CUSUM             |  13 | 12/1/0             | -32 (-104 to -4)    | <0.001     |
| S2 (secondary) | mango                                | B9 risk tracking (CM-EB) |  13 | 12/1/0             | -66 (-228 to -4)    | <0.001     |
| S3 (secondary) | clusters (calibrations, instruments) | B4-50k CUSUM             |  21 | 21/0/0             | -66 (median)        | <0.001     |
| S3 (secondary) | clusters (calibrations, instruments) | B9 risk tracking (CM-EB) |  21 | 21/0/0             | -134 (median)       | <0.001     |

# Figure captions

![](../figures/fig1_workflow.png){width=16cm}

**Fig. 1.** AV-OPV workflow. Every routine spectrum is predicted and diagnosed. A reference analysis is taken with a known probability $\pi_t$, which may depend on the diagnostics. Each reference result updates a betting e-process, which alarms when its wealth reaches 1/α.

![](../figures/fig2_validity.png){width=16cm}

**Fig. 2.** False-alarm control. (a) False-alarm rate over 2,000 in-control samples at the boundary of H₀ (exceedance rate exactly p₀) for each of 21 units (dots; 1,000 streams each) and the mean (bar). The periodic binomial test exceeds α. (b) Cumulative false-alarm rate over 20,000 samples (mean of 13 units). Charts calibrated for 2,000 samples (dashed) lose control. The e-process does not depend on the horizon.

![](../figures/fig3_delay.png){width=16cm}

**Fig. 3.** Restricted mean detection delay after the change (500 in-domain, then 1,500 target samples; b = 0.05) for the harmful units, ordered by target exceedance rate p₁. 1,500 means not detected.

![](../figures/fig4_specificity.png){width=16cm}

**Fig. 4.** Probability of an alarm within a 2,000-sample stream in benign units (S01, S11) and in units barely above p₀ (S02, S03, S13). Label-free monitors (Q/T² CUSUM; conformal test martingale) alarm on spectral change regardless of prediction quality. In S13 the Q/T² alarms occurred before the change.

![](../figures/fig5_adaptive_budget.png){width=16cm}

**Fig. 5.** (a) Ratio of restricted mean delays, adaptive over uniform sampling (b = 0.10), for acceptance limits at the 90th, 95th and 99th percentiles of validation errors (p₀ = 0.20, 0.10, 0.02). Grey lines: harmful units. Blue: median. (b) Mean restricted delay versus reference budget.

![](../figures/fig6_error_analysis.png){width=16cm}

**Fig. 6.** Error analysis. (a) Proxy discrimination (AUC) on the target domain against the variance ratio of the adaptive to the uniform IPW estimator (below 1 means adaptive sampling is more efficient). (b) Share of exceedances removed by subtracting the mean target bias, against |bias|/λ. Bias-driven failures are invisible to spectral diagnostics.

![](../figures/fig7_planning_chronological.png){width=16cm}

**Fig. 7.** Review-stage analyses. (a) Mean number of reference analyses from the change to the alarm on synthetic Bernoulli streams (p₀ = 0.10, α = 0.05, b = 0.05; 1,000 streams per point), with the lower bound for any valid test and the bound for IPW increments (Section 2.5). (b) False-alarm rate over 2,000 in-control samples for KSSL vis-NIR pools in random order and in real scan-date order (eight pools, 200 windows each). Dashed line: α.

![](../figures/fig8_worked_example.png){width=16cm}

**Fig. 8.** Worked example: the first stream of unit S04 (KSSL vis-NIR to ICRAF-ISRIC, clay; $b$ = 0.05, change at sample 500). (a) Wealth of the referenced-subsequence bet (AV-U-lab) and of AV-A (log scale); dots mark the alarms at $1/\alpha$. (b) Cumulative exceedances among referenced samples against $p_0$ times the number of references. Ticks mark the referenced samples.

![](../figures/fig9_confirmation.png){width=16cm}

**Fig. 9.** Confirmatory evidence. (a) Difference in restricted mean delay between AV-U-lab and the CUSUM designed for 50,000 samples in each harmful unit (b = 0.05), for the post hoc study 1 (grey) and the pre-registered studies 2 and 3. Bars: medians. Counts: units in which AV-U-lab was faster. (b) Mango in-domain spectra in real scan order: alarm rates over 2,000-spectrum windows, separated by whether any 200 consecutive spectra exceeded λ in more than $2p_0$ of cases (87 windows without, 113 with such a stretch; exploratory stratification, D18).


# ===== SUPPLEMENTARY MATERIAL =====
---
title: "Supplementary material"
subtitle: "Anytime-valid ongoing performance verification of multivariate spectroscopic calibrations with a reference-analysis budget"
---

This supplement is generated from the result files of the code package (`code/analysis/build_supplement.py`). Section and table numbers refer to the main text unless prefixed with S.

# Note S1. Planning bounds for the number of reference analyses

Setting: an in-control exceedance probability ≤ p0, a post-change probability p1 > p0, uniform sampling with probability b,
and a monitor whose false-alarm probability is at most α.

**Lower bound for any valid monitor.** Per sample, the observed data are S_t ~ Bernoulli(b), independent of the
sample, and E_t when S_t = 1. The Kullback–Leibler divergence per sample between the post-change and the boundary
in-control laws is b·KL(p1‖p0), with KL(p1‖p0) = p1 ln(p1/p0) + (1 − p1) ln[(1 − p1)/(1 − p0)]. By Wald's argument
and Lorden's (1971) lower bound for change detection, the expected number of post-change samples to an alarm of any
procedure with false-alarm probability ≤ α is at least ln(1/α)/(b·KL(p1‖p0))·(1 + o(1)) as α → 0. Multiplying by b gives
the number of reference analyses: ln(1/α)/KL(p1‖p0).

**Growth rate of the IPW betting e-process.** The IPW increment Z_t = S_t E_t / b depends on the data only through the
binary variable X_t = S_t E_t, which is Bernoulli(b p) when the exceedance probability is p. The wealth factor
1 + κ(X_t/b − p0) equals the likelihood ratio of Bernoulli(b p1) against Bernoulli(b p0) when
κ* = b(p1 − p0)/(p0(1 − b p0)), which is admissible (κ* ≤ 1/p0). So the best constant bet grows at
KL(Bernoulli(b p1) ‖ Bernoulli(b p0)) per sample, and no predictable bet does better asymptotically. For small b,
KL(Bernoulli(b p1) ‖ Bernoulli(b p0)) = b[p1 ln(p1/p0) − p1 + p0] + O(b²). The number of reference analyses to reach
wealth 1/α is therefore about ln(1/α)/[p1 ln(p1/p0) − p1 + p0]. This exceeds the bound for any valid monitor, because
p1 ln(p1/p0) − p1 + p0 < KL(p1‖p0) for p1 > p0. The difference is the information in "referenced and within the limit",
which the IPW increment treats like "not referenced".

**Referenced-subsequence bet.** With uniform sampling, betting only at referenced samples with the factor
1 + κ(E_t − p0) attains the likelihood ratio of Bernoulli(p1) against Bernoulli(p0) at κ = (p1 − p0)/(p0(1 − p0)).
Its growth rate per reference is KL(p1‖p0), the rate of the lower bound.

Both bounds ignore the cost of learning the bet. The discounted aGRAPA rule needs several references to estimate
the post-change rate, so the observed counts (Exp-X4; results/exp_x_planning.csv) are 1.7–4.4 times the bound for
0.2 ≤ p1 ≤ 0.8.

# Note S2. Data sources, splits and checksums

All values below are generated by `code/scripts/build_scenarios.py` (results/scenarios.csv) and `code/scripts/audit_leakage.py` (results/leakage_audit.csv).

#### Sources (public; downloaded by `code/scripts/download_data.py`; SHA-256 in `code/data/checksums.json`)
* **Open Soil Spectral Library (OSSL) v1.3** (Safanelli et al., PLOS ONE 2025; CC-BY 4.0): per-dataset parquet tables (soillab, soilsite, visnir, mir) for KSSL, LUCAS, ICRAF-ISRIC, BESB, Geocradle, NEON, AfSIS-1, CAF.
  Properties: soil organic carbon (SOC, %; log1p-modelled), clay (%), pH (H₂O). Reference-method columns are the OSSL harmonised USDA/ISO columns listed in `code/src/avopv/data/loaders.py`.
* **IDRC 2002 shootout tablets** (Eigenvector Research distribution): NIR spectra (650 variables) of 655 tablets measured on two instruments; active ingredient assay (mg). Calibration 155, validation 40, test 460 (official partition).
* **Corn** (Cargill; Eigenvector Research distribution): 80 samples measured on three NIR instruments (m5, mp5, mp6); moisture, oil, protein, starch.
* A mango dry-matter dataset (Mendeley Data) was considered but could not be downloaded (bot-protection page). It was excluded and not circumvented.

- **Mango dry matter (study 3).** N. Anderson, K. Walsh, P. Subedi, J. Walsh, *Mango DMC and NIR spectra*, Mendeley Data, doi:10.17632/46htwnp833 (file MangoDMC_NIR_Data_v4.csv; CC BY 4.0). Rows with `outlier_flag_1 == 0`; 684–990 nm (103 wavelengths, 3-nm grid); calibration seasons 2015–2017 split by harvest lot (`population`); target units = season ≥ 2018 × instrument with ≥ 300 spectra. Source article: Anderson et al., Postharvest Biol. Technol. 168 (2020) 111202. The dataset authors ask users not to split replicate spectra of one fruit across training and test sets; lot-level splitting satisfies this.
- **Study 3 soil sources.** LUCAS (vis-NIR) and ICRAF-ISRIC (MIR) calibrations; sites = coordinates rounded to 0.01° (layer id where missing), so LUCAS revisits of one point and the layers of one ICRAF profile stay in one split.

#### Preprocessing (fixed in the pre-registration)
Resampling to a common grid (vis-NIR 400–2496 nm step 4; MIR 600–4000 cm⁻¹ step 4), quality-control removal of saturated or non-positive reflectance (D2), SNV, Savitzky–Golay first derivative (window 11, order 2). PLS components chosen by grouped 5-fold CV with the one-standard-error rule (≤ 25).

#### Splits (leakage control)
* KSSL: split by **site** into calibration / validation / in-domain pools (60/15/25 % of sites). vis-NIR in-domain = muglight scans 2010–2012; MIR calibration capped at ~12,000 spectra (whole sites).
* Targets: other OSSL libraries (different laboratories, instruments, regions), KSSL later years (S01), KSSL contact-probe scans (S02) or NEON soils scanned at another laboratory (S08); target pools capped at 6,000 spectra.
* λ (acceptance limit) = 95th percentile of |error| on validation; exceedance proxy fitted on out-of-group calibration residuals only. **No target-domain data enter model fitting, λ or the proxy.**
* Tablets: official calibration/validation sets; in-domain = test tablets on instrument 1, target = the same test tablets on instrument 2 (instrument transfer by design).
* Corn: 50 calibration / 30 validation samples on m5; target = the same 30 samples on mp5 or mp6. The in-domain pool equals the validation set (D8, limitation).

#### Scenario summary

| unit         | label                                          |   n_lv |    lam |   n_cal |   n_val |   n_in |   n_tgt |   rmsep_val |   rmsep_tgt |   bias_tgt |   rate_in |   rate_tgt |
|:-------------|:-----------------------------------------------|-------:|-------:|--------:|--------:|-------:|--------:|------------:|------------:|-----------:|----------:|-----------:|
| S01          | KSSL muglight 2010-12 -> KSSL muglight 2014-15 |     20 |  8.251 |    9733 |    2467 |   4126 |    3482 |       5.591 |      11.621 |     -1.456 |     0.04  |      0.089 |
| S02          | KSSL muglight -> KSSL contact probe            |     16 |  7.33  |    9756 |    2515 |   4055 |    1318 |       5.378 |      10.062 |      0.145 |     0.048 |      0.105 |
| S03          | KSSL -> LUCAS (SOC)                            |     17 |  6.462 |    9822 |    2429 |   4075 |    6000 |       5.979 |       7.309 |     -3.963 |     0.056 |      0.106 |
| S04          | KSSL -> ICRAF-ISRIC (clay)                     |     11 | 20.405 |    8111 |    2013 |   3439 |    3739 |      10.571 |      25.062 |    -16.222 |     0.056 |      0.344 |
| S05          | KSSL -> BESB (clay)                            |     12 | 21.117 |    8142 |    2078 |   3343 |    6000 |      11.376 |      25.746 |    -13.005 |     0.042 |      0.319 |
| S06          | KSSL -> Geocradle (clay)                       |     14 | 21.573 |    8161 |    1992 |   3410 |    1676 |      10.648 |      20.424 |    -11.39  |     0.047 |      0.201 |
| S07          | KSSL -> LUCAS (pH)                             |     23 |  1.529 |    8356 |    2046 |   3564 |    6000 |       0.79  |       3.994 |      3.789 |     0.051 |      0.978 |
| S08          | KSSL MIR -> NEON soils scanned at WCRC (SOC)   |     21 |  2.743 |   12004 |    8910 |  14879 |     333 |       2.279 |       4.086 |      1.374 |     0.052 |      0.138 |
| S09          | KSSL MIR -> ICRAF-ISRIC (clay)                 |     20 | 13.037 |   12006 |    8136 |  13594 |    3738 |       6.373 |      12.395 |     -0.243 |     0.054 |      0.228 |
| S10          | KSSL MIR -> AfSIS-1 (clay)                     |     15 | 13.048 |   12000 |    8100 |  13198 |    1896 |       6.581 |      20.309 |    -14.126 |     0.061 |      0.586 |
| S11          | KSSL MIR -> AfSIS-1 (pH)                       |     23 |  1.189 |   12005 |    8582 |  13973 |    1904 |       0.601 |       0.65  |      0.356 |     0.053 |      0.062 |
| S12          | KSSL MIR -> CAF (clay)                         |     22 | 12.671 |   12001 |    8075 |  13348 |     494 |       6.358 |      18.94  |      0.2   |     0.056 |      0.498 |
| S13          | Tablets instrument 1 -> instrument 2 (API)     |      5 |  7.833 |     155 |      40 |    460 |     460 |       4.265 |       6.298 |     -1.733 |     0.035 |      0.122 |
| S14-moisture | Corn m5 -> mp6 (4 properties)                  |      5 |  0.37  |      50 |      30 |     30 |      30 |       0.171 |       1.806 |     -1.767 |     0.067 |      1     |
| S14-oil      | Corn m5 -> mp6 (4 properties)                  |     13 |  0.1   |      50 |      30 |     30 |      30 |       0.054 |       0.257 |      0.235 |     0.067 |      0.9   |
| S14-protein  | Corn m5 -> mp6 (4 properties)                  |     10 |  0.193 |      50 |      30 |     30 |      30 |       0.107 |       1.491 |     -1.481 |     0.067 |      1     |
| S14-starch   | Corn m5 -> mp6 (4 properties)                  |     17 |  0.192 |      50 |      30 |     30 |      30 |       0.112 |       1.381 |      1.348 |     0.067 |      1     |
| S15-moisture | Corn m5 -> mp5 (4 properties)                  |      3 |  0.279 |      50 |      30 |     30 |      30 |       0.168 |       1.393 |     -1.371 |     0.067 |      1     |
| S15-oil      | Corn m5 -> mp5 (4 properties)                  |      3 |  0.165 |      50 |      30 |     30 |      30 |       0.088 |       0.116 |      0.048 |     0.067 |      0.167 |
| S15-protein  | Corn m5 -> mp5 (4 properties)                  |      8 |  0.248 |      50 |      30 |     30 |      30 |       0.149 |       0.918 |     -0.899 |     0.067 |      1     |
| S15-starch   | Corn m5 -> mp5 (4 properties)                  |     14 |  0.233 |      50 |      30 |     30 |      30 |       0.124 |       2.217 |      2.198 |     0.067 |      1     |

#### Leakage audit (OSSL scenarios)
Near-duplicates = target spectra closer to a calibration spectrum than the 0.1 % quantile of validation→calibration nearest-neighbour distances **and** with a reference value within 1 %.

| scenario   | pools reproduced   |   sites_cal |   sites_val |   sites_indomain |   shared sites (all pairs) |   near-duplicates |
|:-----------|:-------------------|------------:|------------:|-----------------:|---------------------------:|------------------:|
| S01        | True               |        2151 |         545 |              904 |                          0 |                 0 |
| S02        | True               |        2160 |         554 |              886 |                          0 |                 0 |
| S03        | True               |        2162 |         530 |              908 |                          0 |                 0 |
| S04        | True               |        1641 |         406 |              691 |                          0 |                 0 |
| S05        | True               |        1645 |         411 |              682 |                          0 |                 0 |
| S06        | True               |        1658 |         394 |              686 |                          0 |                 0 |
| S07        | True               |        1766 |         440 |              726 |                          0 |                 0 |
| S08        | True               |        2545 |        1891 |             3150 |                          0 |                 0 |
| S09        | True               |        2536 |        1695 |             2826 |                          0 |                 0 |
| S10        | True               |        2528 |        1695 |             2826 |                          0 |                 0 |
| S11        | True               |        2531 |        1769 |             2949 |                          0 |                 0 |
| S12        | True               |        2501 |        1695 |             2826 |                          0 |                 0 |

Result: the deterministic split reproduces every stored pool. No site is shared across calibration, validation and in-domain pools, or between the KSSL target pools and calibration. No near-duplicate calibration samples occur in any target pool.

# Note S3. Pre-registrations and deviations

Three pre-registrations were committed to the repository before the corresponding results were computed: `code/experiments/PREREGISTRATION.md` (study 1), `PREREGISTRATION_2.md` (study 2) and `PREREGISTRATION_3.md` (study 3). The complete deviation log follows.

| # | When | Deviation | Reason | Results inspected before the change? |
|---|---|---|---|---|
| D1 | During implementation (synthetic check only) | Spend controller changed from `min(1, ·)` to the symmetric `clip(·, 0, 2)` | In a synthetic boundary-null check, the asymmetric controller under-spent the budget by ≈6 % (93.8 vs 100 references per 2,000 samples). That handicaps the adaptive policy relative to uniform sampling at the "same" budget. The symmetric version can also catch up. | No real-data monitoring result had been computed. |
| D2 | During implementation | Data QC rule: VisNIR spectra with any reflectance ≤ 0 or ≥ 0.999 are removed (all domains identically). | Saturated or clipped spectra (value = 1.0) occur in KSSL. | No. |
| D3 | During implementation | Discount "γ = 0.98 per labelled sample" is implemented as a per-step factor γ^b, i.e., γ per expected labelled sample, so that it stays predictable. | Discounting on realised labels is also predictable; the per-step form is simpler and gives the same expected memory. | No. |
| D4 | After a smoke test on real scenario S04 (R = 30) showed slow post-change adaptation | Primary discount γ changed from 0.98 to **0.90**. Variants added: "hedge" (average over γ ∈ {0.5, 0.8, 0.9, 0.95, 0.98}) and "AV-A-g98" (the pre-registered setting, reported as sensitivity). | γ was chosen by a **synthetic** design study (`experiments/exp_design_synthetic.py`; Bernoulli streams, no real data) using the pre-stated criterion (lowest mean restricted delay subject to false alarm ≤ α). The pre-registered γ is still reported. | Yes: the S04 smoke test (R = 30) had been seen. The choice itself used synthetic data only. |
| D5 | After the synthetic horizon study | Added baseline **B4-cusum-50k**: Bernoulli CUSUM calibrated for a 50,000-sample horizon. Also added the synthetic horizon experiment (`exp_horizon_synthetic.py`) and a real-data long-horizon null experiment. | B4 is calibrated for the known 2,000-sample stream horizon. In real deployments the horizon is unknown, and over long horizons a 2,000-sample design has a large false-alarm probability (82.5 % by 50,000 samples at the ATP boundary). A horizon-matched comparison is required for fairness. | Synthetic results only. |
| D6 | Implementation | CUSUM/EWMA thresholds are calibrated by simulating the label sequence directly (Binomial number of labels). | Exact for monitors that change only at sampled times; makes long horizons computable. | No. |

#### D7 — Degenerate exceedance proxy (found in the quick pipeline run, before any full run)
When no out-of-group calibration residual exceeded λ (corn S14/S15 protein), the proxy fell back to the constant 0,
which makes the adaptive sampling rule undefined (division by zero). The constant fallback is now the smoothed rate
(k + 0.5)/(n + 1). Corn bundles were rebuilt. No other scenario uses the fallback. The non-stationary null (Exp-V)
uses rank terciles of g (so that tied proxies still give three non-empty blocks).

#### D8 — Corn in-domain pool equals the validation set
The pre-registered corn split (50 calibration / 30 validation of 80 samples) leaves no separate in-domain pool; the 30
validation samples (instrument m5) are reused as the in-domain pre-change pool, so the pre-change exceedance rate is
≈ 1 − 0.95 by construction. Corn is used only for gross instrument-transfer and multi-property checks; this reuse is
reported as a limitation.

#### D9 — Long-horizon experiment: explicit short-design-horizon charts
In Exp-H the oracle charts B4/B5 are Monte-Carlo calibrated to the exact stream length (20,000). To show what happens
when a chart designed for the 2,000-sample study horizon is simply left running (the practical situation), the
variants B4-cusum-2k and B5-ewma-2k (thresholds calibrated for 2,000 samples) were added to Exp-H after its first run.

#### D10–D14 — Review-stage additions (after all pre-registered results had been seen)
These were added in response to the internal review (REVIEW/review_11.md). They do **not** replace any pre-registered
analysis. All of them are reported as exploratory, in `experiments/review_additions.py`. They use the same
streams and sampling uniforms as the corresponding pre-registered experiments (identical seeds).

| # | Addition | Why |
|---|---|---|
| D10 | Baselines B8 (two-sided CUSUM on standardised reference-minus-prediction differences, k = 0.5, threshold bootstrap-calibrated from validation residuals, ISO 12099-type bias control) and B9 (Podkopaev–Ramdas risk tracking: CM-EB lower confidence sequence of the exceedance rate from uniformly sampled references, alarm when it exceeds p0). | Reviewers asked for the bias chart used in practice and for the closest prior anytime-valid method. |
| D11 | Variant AV-U-lab: e-process on the referenced subsequence (bet only when a reference is taken), same discounted aGRAPA (γ = 0.90 per reference). | Derived from the information bound (Exp-X4). With uniform sampling, the IPW increment conflates "not sampled" with "sampled and within limit". The design came from theory; nothing was tuned on real data. |
| D12 | Pre-registered discount γ = 0.98 (AV-A-g98, AV-U-g98) run on all 21 units of the main design. | Removes the dependence of the primary conclusions on deviation D4. |
| D13 | Real chronological order (Exp-X3): windows of 2,000 consecutive KSSL vis-NIR scans ordered by scan date. | Streams in the main study are random permutations. |
| D14 | Sensitivity analysis excluding units whose target pool (< 1,500 samples) is resampled with replacement. | Reviewer concern about repeated samples. |

#### D15–D16 — further review-stage additions to study 1 (exploratory)

| # | Addition | Why |
|---|---|---|
| D15 | Ablation (Exp-A) repeated on all 19 harmful units, not only the 7 proxy-development units (Exp-X5). | Seven units were too few for corrected significance. |
| D16 | AV-A-lab (centred IPW bet with diagnostic-guided sampling, defined in PREREGISTRATION_2.md before any of its real-data results) run on the study-1 units. | It is the adaptive counterpart of AV-U-lab. |

#### Study 2 (PREREGISTRATION_2.md, commit 7a3bc21)
No registered setting, unit, seed or analysis was changed. One analysis was added:

- D17 (addition, exploratory). After the primary results were seen, a cluster-level sensitivity analysis was added: paired RMD differences averaged within each calibration (11 clusters with harmful units) and within each target library (8), then an exact Wilcoxon signed-rank test across clusters. Reason: units sharing a calibration or a library are not independent.

#### Study 3 (PREREGISTRATION_3.md, commit fa587d9)
No registered unit, seed, setting or test was changed. Implementation notes and one addition:

- Calibration caps "by whole groups" add whole sites or lots until at least 12,000 spectra are reached, as in studies 1–2; the mango calibration therefore has 12,454 spectra.
- After the build, the mango unit labels were reformatted (season and instrument printed as integers). This changed no data; the bundle checksum was unchanged.
- The unused v3 mango file was deleted after download; only v4 (registered) is used and checksummed.
- D18 (addition, exploratory). After the S6 results had been seen, the chronological windows were stratified by their largest 200-sample exceedance rate (> 0.20 = 2 p0, a local violation of H0, versus ≤ 0.20). The window composition is recomputed deterministically (identical S6 summary; checked).

#### Round 14 additions (exploratory; after all pre-registered results were known)

- D19. Late reference results (Exp-X6, `review_additions.py x_delay`): AV-U-lab on the 21 study-1 units with fixed (100, 500 samples) and exponential (mean 100, 500) turnaround; results used in sampling order (guarantee unchanged; proved by construction and checked by a unit test) or, for contrast, in arrival order. Change streams use the Exp-M seeds; boundary streams use seeds master + 1000 i + 77 (1,000 per unit); turnaround seeds master + 6000/7000 + i.
- D20. Noisier reference laboratory (Exp-X7, `x_refnoise`): Gaussian reference noise with SD k × SD(validation errors), k = 0, 0.25, 0.5, 1; λ unchanged; 200 in-domain streams of 2,000 samples per unit; seeds master + 8000 + i.
- `avopv_monitor.py` (user-facing plan/draw/update script) added; tested against `run_av_labelled` and against the Fig. 8 stream (alarm at sample 819).
- D21 (round 15, exploratory). Multiplicity-corrected routine check B10-spend: check k at alpha_k = 6 alpha / (pi^2 k^2), split equally between the bias t-test and the SEP F-test; also each test alone. Run by `experiments/iso_corrected.py` on the study-3 streams regenerated with the registered seeds; the stored AV-U-lab and B10 results are reproduced exactly (results/iso_check.json: max |difference| 6e-14). Ideal-condition check: 4 x 1,000 normal streams of 20,000 samples, seed master + 95000. Not pre-registered; added after all study-3 results were known, to answer the objection that uncorrected B10 is a straw man.

# Note S4. Using AV-OPV in a laboratory

`code/avopv_monitor.py` implements the recommended procedure (uniform random selection; bet on referenced samples):

```
python avopv_monitor.py plan   --p0 0.10 --p1 0.30 --alpha 0.05 --budget 0.05
python avopv_monitor.py draw   --n 2000 --budget 0.05 --seed 12345 --out schedule.csv
python avopv_monitor.py update --data results.csv --lam 20.4 --p0 0.10 --alpha 0.05 --out monitor.csv
```

The input table has one row per routine sample in measurement order, with columns `sample`, `prediction` and `reference` (empty when the sample was not selected). The output adds the exceedance indicator, the wealth, the anytime-valid p-value and the alarm flag. Late reference results are used in sampling order (Section 4.5).


# Note S5. Extended results

Section, table and figure numbers without the prefix S refer to the main text. The paragraphs below give the full results that the main text summarises.

#### S5.1 Study 1: further comparisons (Section 4.2)

Restricting the analysis to the 7 harmful units whose target pools were large enough to avoid resampling gave the same direction (5 faster, 1 slower) without significance (Holm p 0.312).

The mean RMD of the charts calibrated to the known 2,000-sample horizon (B4, B5) was 597 and 595 samples, against 741 for AV-A. This is the price of validity at every horizon. The synthetic study gives the same picture. For a post-change rate of 0.3, the mean delays were 571 (CUSUM, 2,000 design), 850 (10,000), 1,125 (50,000) and 1,046 samples (AV-U). The e-process therefore behaves like a CUSUM tuned for a horizon between 10,000 and 50,000 samples, without needing to know that horizon. The differences from B1 (93 samples, Holm p 0.675) and B2/B3 (-49, p 0.675) were not significant. B1 is not a valid comparator in any case, because of its false alarms.

#### S5.2 Ablation, variant by variant (Section 4.5)

Across the 7 ablation units at $b$ = 0.10 (Table 4), the full AV-A had a mean RMD of 506 samples, against 537 for uniform sampling and 536 for a random proxy. The random proxy removes the gain, so the gain comes from proxy information rather than from the sampling mechanics. Single-diagnostic proxies (T², Q or spread) gave 519, 516 and 511. The doubly robust estimator was much slower (745), as predicted (H4): the negative increments force small bets. An undiscounted bet (588), a mixture bet (569) and the slower discount 0.98 (554) were also slower. A hedge over five discounts (508) and the $\pi_{\min}$ settings (503–510) had little effect. With only 7 units none of these differences survived Holm correction (smallest unadjusted p 0.031, AV-A faster in 6 of 7 units against AV-U and DR). They are therefore reported as directional. Repeated on all 19 harmful units (Exp-X5, Table 4), most directions held and several became significant after Holm correction. AV-A was faster than the random proxy in 19 of 19 units (HL -24 samples, Holm p < 0.001), so the diagnostics carry real information. It was also faster than the doubly robust increment (19 of 19, HL -228), the undiscounted bet, the mixture bet and the discount 0.98 (all 19 of 19, Holm p < 0.001). Against uniform sampling the direction held (15 of 19) but not significantly (Holm p 0.231). Single-diagnostic proxies, the hedge and the $\pi_{\min}$ settings made no significant difference. AV-A-lab was the fastest variant (mean RMD 552, against 582 for AV-A), and at $b$ = 0.05 it was faster than AV-A in 17 of 19 units but not different from AV-U-lab (8 better, 11 worse; p 0.953).

#### S5.3 Late reference results and a noisier reference laboratory (Section 4.5)

Two practical complications were examined for AV-U-lab on the 21 study-1 units (exploratory, D19–D20; Tables S11 and S12). First, reference results arrive late. When they are used in sampling order, the wealth sequence is the same as without delay, so the guarantee is unchanged and only the alarm moves. With a fixed turnaround of 100 or 500 samples the mean delay in harmful units rose from 697 to 765 and 1,026 samples (restricted to 1,500). With exponentially distributed turnaround (mean 500), one slow result held back the later ones (1,465 samples); using results in order of arrival gave 933. That is valid only if in-control exceedances are independent of turnaround. The boundary false-alarm rate stayed at or below 0.8 % in every unit and setting (21,000 streams each). Second, the reference laboratory may become noisier than during validation. Adding reference noise with a standard deviation of 0.25, 0.5 and 1 times that of the validation errors raised the in-control exceedance rate from 5.6 % to 6.2, 8.3 and 18.7 % on average. AV-U-lab then alarmed in 0.0, 0.5 and 36.4 % of 2,000-sample streams. In the 59 of 84 unit–noise combinations in which the exceedance rate stayed at or below $p_0$, the alarm rate was at most 0.5 %. The monitor tests the total error. It cannot tell a degraded calibration from a degraded reference method, so the reference method needs its own quality control.

#### S5.4 Multiplicity-corrected routine check (Section 4.8)

A fairer comparison corrects the routine check for repeated testing (exploratory, D21; Tables S15 and S16). In B10-spend, check $k$ is run at level $\alpha_k = 6\alpha/(\pi^2 k^2)$, split equally between the bias and the SEP test. Because $\sum_k \alpha_k = \alpha$, the false-alarm probability is at most $\alpha$ for any number of checks if the batch errors are normal with the validation bias and SEP. With simulated normal errors it was 3.1 % over 20,000 samples (4,000 streams; uncorrected 98.8 %). On the study-3 in-domain streams it was still 56.5 % (95 % CI 55.7–57.4 %), although all 12 in-domain pools met the requirement (exceedance rate 2.1–9.9 %). The SEP F-test alone gave 53.6 % and the bias test alone 11.1 %. The real prediction errors had heavy tails (excess kurtosis up to 74), so a few large errors inflated the SEP of a 20-sample batch; the F-test assumes normal errors. B10-spend was faster than AV-U-lab in 32 of 46 harmful units (mean RMD 538). But it alarmed with mean probability 0.33 in benign units and in 65.5 % of real-order mango windows (54.5 % in random order). The routine check tests whether the errors are unchanged since validation, which is rarely exactly true. AV-OPV tests whether the calibration is still fit for purpose, through an exceedance indicator that needs no distributional assumption.

#### S5.5 Bias chart (Section 4.6)

The bias CUSUM was the fastest label-based monitor in harmful units (mean RMD 323 samples, faster than AV-A in all 19). This agrees with the error analysis: most failures in this benchmark were bias-driven, and a chart of continuous differences uses more information than exceedance indicators. But it answers a different question. Its alarm probability was 0.77 in the benign unit S11 and 0.22 in S01, where the calibration remained fit for purpose. A small bias inside a generous limit is not a failure of the total-error requirement. Designed for 2,000 samples, it alarmed in 50.23 % of 20,000-sample in-domain streams, and already in 11.08 % within 2,000 samples. The latter exceeds α because the in-domain error distribution differs slightly from the validation distribution used to calibrate the chart. The total-error test tolerates such differences.

#### S5.6 Real chronological order of the KSSL pools (Section 4.6)

Exceedances were clustered in time: the largest exceedance rate in any 200 consecutive in-domain scans was 10–30 %, against an average of 4.0–5.6 %. It reached 48 % in the S01 target pool, because samples from the same site are scanned together. Such episodes violate $H_0$ locally, so an alarm during them is not strictly a false alarm. In practice they are what an analyst would call in-control operation. AV-A alarmed in 0.8 % of chronological windows (largest unit 5.0 %), AV-U-lab in 1.0 % and B9 in 0.0 %. The oracle-horizon CUSUM alarmed in 4.4 % (largest unit 22.5 %), against 0.3 % in random order. The label-free monitors were the most affected: the Q/T² CUSUM alarmed in 100.0 % of chronological windows (32.2 % in random order) and the conformal martingale in 67.4 % (18.4 %). Spectra drift with scanning sessions even when predictions do not, so in real time order label-free monitors are of little use as evidence of calibration failure.


# Supplementary tables

**Table S1.** Study 2 units (pre-registered): calibration and target library, sizes, in-domain and target exceedance rates, and mean RMD (samples) of AV-U-lab, B4-50k and B9 in harmful units.

| unit   | label                              |   n_cal |   n_tgt |   rate_in |   rate_tgt | harmful   |   AV-U-lab |   B4-cusum-50k |   B9-PR-CMEB |
|:-------|:-----------------------------------|--------:|--------:|----------:|-----------:|:----------|-----------:|---------------:|-------------:|
| R01    | KSSL MIR -> AFSIS1 (soc)           |   12000 |    1902 |     0.059 |      0.012 | False     |          – |              – |            – |
| R02    | KSSL MIR -> AFSIS1 (n)             |   12007 |    1902 |     0.053 |      0.057 | False     |          – |              – |            – |
| R03    | KSSL MIR -> AFSIS1 (sand)          |   12002 |    1891 |     0.053 |      0.563 | True      |        302 |            418 |          642 |
| R04    | KSSL vis-NIR -> BESB (soc)         |    9782 |    6000 |     0.049 |      0.012 | False     |          – |              – |            – |
| R05    | KSSL vis-NIR -> BESB (ph)          |    8385 |    3458 |     0.046 |      0.522 | True      |        343 |            477 |          755 |
| R06    | KSSL vis-NIR -> BESB (cec)         |    9803 |    6000 |     0.048 |      0.343 | True      |        701 |            876 |        1,276 |
| R07    | KSSL vis-NIR -> BESB (sand)        |    8127 |    6000 |     0.068 |      0.339 | True      |        670 |            880 |        1,255 |
| R08    | KSSL MIR -> CAF (ph)               |   12004 |     483 |     0.056 |      0.085 | False     |          – |              – |            – |
| R09    | KSSL MIR -> CAF (n)                |   12007 |    1578 |     0.053 |      0.125 | True      |      1,497 |          1,500 |        1,500 |
| R10    | KSSL MIR -> CAF (sand)             |   12002 |     464 |     0.053 |      0.200 | True      |      1,367 |          1,433 |        1,492 |
| R11    | KSSL MIR -> GEMAS (soc)            |   12000 |    3856 |     0.059 |      0.181 | True      |      1,419 |          1,468 |        1,497 |
| R12    | KSSL MIR -> GEMAS (cec)            |   12005 |    4062 |     0.042 |      0.162 | True      |      1,465 |          1,487 |        1,500 |
| R13    | KSSL vis-NIR -> Geocradle (soc)    |    9782 |    1621 |     0.049 |      0.001 | False     |          – |              – |            – |
| R14    | KSSL vis-NIR -> Geocradle (ph)     |    8385 |     612 |     0.046 |      0.139 | True      |      1,486 |          1,494 |        1,500 |
| R15    | KSSL vis-NIR -> Geocradle (sand)   |    8127 |    1489 |     0.068 |      0.067 | False     |          – |              – |            – |
| R16    | KSSL vis-NIR -> HSDOS (soc)        |    9782 |    5488 |     0.049 |      0.000 | False     |          – |              – |            – |
| R17    | KSSL vis-NIR -> HSDOS (n)          |   10077 |    5488 |     0.055 |      0.011 | False     |          – |              – |            – |
| R18    | KSSL vis-NIR -> ICRAF_ISRIC (soc)  |    9782 |    3699 |     0.049 |      0.007 | False     |          – |              – |            – |
| R19    | KSSL vis-NIR -> ICRAF_ISRIC (ph)   |    8385 |    3775 |     0.046 |      0.229 | True      |      1,189 |          1,345 |        1,484 |
| R20    | KSSL vis-NIR -> ICRAF_ISRIC (cec)  |    9803 |    3653 |     0.048 |      0.445 | True      |        434 |            595 |          921 |
| R21    | KSSL vis-NIR -> ICRAF_ISRIC (sand) |    8127 |    3680 |     0.068 |      0.225 | True      |      1,199 |          1,343 |        1,482 |
| R22    | KSSL MIR -> ICRAF_ISRIC (soc)      |   12000 |    3698 |     0.059 |      0.024 | False     |          – |              – |            – |
| R23    | KSSL MIR -> ICRAF_ISRIC (ph)       |   12004 |    3774 |     0.056 |      0.152 | True      |      1,477 |          1,494 |        1,500 |
| R24    | KSSL MIR -> ICRAF_ISRIC (cec)      |   12005 |    3652 |     0.042 |      0.125 | True      |      1,491 |          1,500 |        1,500 |
| R25    | KSSL MIR -> ICRAF_ISRIC (sand)     |   12002 |    3679 |     0.053 |      0.281 | True      |        913 |          1,115 |        1,421 |
| R26    | KSSL vis-NIR -> LUCAS (clay)       |    7945 |    6000 |     0.050 |      0.128 | True      |      1,491 |          1,498 |        1,500 |
| R27    | KSSL vis-NIR -> LUCAS (n)          |   10077 |    6000 |     0.055 |      0.291 | True      |        905 |          1,098 |        1,412 |
| R28    | KSSL vis-NIR -> LUCAS (cec)        |    9803 |    6000 |     0.048 |      0.693 | True      |        233 |            327 |          476 |
| R29    | KSSL vis-NIR -> LUCAS (sand)       |    8127 |    6000 |     0.068 |      0.353 | True      |        631 |            829 |        1,206 |
| R30    | KSSL MIR -> LUCAS (soc)            |   12000 |     589 |     0.059 |      0.149 | True      |      1,465 |          1,492 |        1,500 |
| R31    | KSSL MIR -> LUCAS (clay)           |   12006 |     589 |     0.056 |      0.294 | True      |        851 |          1,058 |        1,400 |
| R32    | KSSL MIR -> LUCAS (ph)             |   12004 |     589 |     0.056 |      0.115 | True      |      1,496 |          1,500 |        1,500 |
| R33    | KSSL MIR -> LUCAS (n)              |   12007 |     589 |     0.053 |      0.217 | True      |      1,275 |          1,400 |        1,492 |
| R34    | KSSL MIR -> LUCAS (cec)            |   12005 |     589 |     0.042 |      0.289 | True      |        894 |          1,109 |        1,439 |
| R35    | KSSL MIR -> LUCAS (sand)           |   12002 |     589 |     0.053 |      0.239 | True      |      1,137 |          1,289 |        1,475 |
| R36    | KSSL MIR -> NEON (clay)            |   12006 |     615 |     0.056 |      0.180 | True      |      1,435 |          1,477 |        1,500 |
| R37    | KSSL MIR -> NEON (ph)              |   12004 |     635 |     0.056 |      0.140 | True      |      1,498 |          1,500 |        1,500 |
| R38    | KSSL MIR -> NEON (n)               |   12007 |     588 |     0.053 |      0.105 | True      |      1,498 |          1,499 |        1,500 |
| R39    | KSSL MIR -> NEON (cec)             |   12005 |     637 |     0.042 |      0.099 | False     |          – |              – |            – |
| R40    | KSSL MIR -> NEON (sand)            |   12002 |     615 |     0.053 |      0.109 | True      |      1,500 |          1,500 |        1,500 |


**Table S2.** Study 3 units (pre-registered): part, source and target, sizes and exceedance rates. harmful: target exceedance rate > p0.

| unit   | part   | label                                                 |   n_cal |   n_tgt |   rate_in |   rate_tgt | harmful   |
|:-------|:-------|:------------------------------------------------------|--------:|--------:|----------:|-----------:|:----------|
| T01    | soil   | LUCAS -> BESB (soc)                                   |   12000 |    6000 |     0.052 |      0.111 | True      |
| T02    | soil   | LUCAS -> Geocradle (soc)                              |   12000 |    1621 |     0.052 |      0.002 | False     |
| T03    | soil   | LUCAS -> HSDOS (soc)                                  |   12000 |    5488 |     0.052 |      0.004 | False     |
| T04    | soil   | LUCAS -> ICRAF_ISRIC (soc)                            |   12000 |    3699 |     0.052 |      0.078 | False     |
| T05    | soil   | LUCAS -> KSSL (soc)                                   |   12000 |    6000 |     0.052 |      0.189 | True      |
| T06    | soil   | LUCAS -> BESB (clay)                                  |   12000 |    6000 |     0.051 |      0.532 | True      |
| T07    | soil   | LUCAS -> Geocradle (clay)                             |   12000 |    1676 |     0.051 |      0.300 | True      |
| T08    | soil   | LUCAS -> ICRAF_ISRIC (clay)                           |   12000 |    3739 |     0.051 |      0.690 | True      |
| T09    | soil   | LUCAS -> KSSL (clay)                                  |   12000 |    6000 |     0.051 |      0.267 | True      |
| T10    | soil   | LUCAS -> BESB (ph)                                    |   12000 |    3483 |     0.055 |      0.850 | True      |
| T11    | soil   | LUCAS -> Geocradle (ph)                               |   12000 |     612 |     0.055 |      0.678 | True      |
| T12    | soil   | LUCAS -> ICRAF_ISRIC (ph)                             |   12000 |    3775 |     0.055 |      0.844 | True      |
| T13    | soil   | LUCAS -> KSSL (ph)                                    |   12000 |    6000 |     0.055 |      0.631 | True      |
| T14    | soil   | LUCAS -> HSDOS (n)                                    |   12000 |    5488 |     0.054 |      0.707 | True      |
| T15    | soil   | LUCAS -> KSSL (n)                                     |   12000 |    6000 |     0.054 |      0.844 | True      |
| T16    | soil   | LUCAS -> BESB (cec)                                   |   11419 |    6000 |     0.052 |      0.783 | True      |
| T17    | soil   | LUCAS -> ICRAF_ISRIC (cec)                            |   11419 |    3653 |     0.052 |      0.796 | True      |
| T18    | soil   | LUCAS -> KSSL (cec)                                   |   11419 |    6000 |     0.052 |      0.863 | True      |
| T19    | soil   | LUCAS -> BESB (sand)                                  |   12000 |    6000 |     0.056 |      0.476 | True      |
| T20    | soil   | LUCAS -> Geocradle (sand)                             |   12000 |    1489 |     0.056 |      0.800 | True      |
| T21    | soil   | LUCAS -> ICRAF_ISRIC (sand)                           |   12000 |    3680 |     0.056 |      0.859 | True      |
| T22    | soil   | LUCAS -> KSSL (sand)                                  |   12000 |    6000 |     0.056 |      0.509 | True      |
| T23    | soil   | ICRAF_ISRIC -> AFSIS1 (soc)                           |    2245 |    1902 |     0.041 |      0.049 | False     |
| T24    | soil   | ICRAF_ISRIC -> GEMAS (soc)                            |    2245 |    4131 |     0.041 |      0.307 | True      |
| T25    | soil   | ICRAF_ISRIC -> KSSL (soc)                             |    2245 |    6000 |     0.041 |      0.174 | True      |
| T26    | soil   | ICRAF_ISRIC -> LUCAS (soc)                            |    2245 |     589 |     0.041 |      0.228 | True      |
| T27    | soil   | ICRAF_ISRIC -> NEON (soc)                             |    2245 |     637 |     0.041 |      0.154 | True      |
| T28    | soil   | ICRAF_ISRIC -> AFSIS1 (clay)                          |    2205 |    1896 |     0.051 |      0.267 | True      |
| T29    | soil   | ICRAF_ISRIC -> CAF (clay)                             |    2205 |     511 |     0.051 |      0.112 | True      |
| T30    | soil   | ICRAF_ISRIC -> KSSL (clay)                            |    2205 |    6000 |     0.051 |      0.028 | False     |
| T31    | soil   | ICRAF_ISRIC -> LUCAS (clay)                           |    2205 |     589 |     0.051 |      0.083 | False     |
| T32    | soil   | ICRAF_ISRIC -> NEON (clay)                            |    2205 |     615 |     0.051 |      0.013 | False     |
| T33    | soil   | ICRAF_ISRIC -> AFSIS1 (ph)                            |    2222 |    1904 |     0.068 |      0.027 | False     |
| T34    | soil   | ICRAF_ISRIC -> CAF (ph)                               |    2222 |     483 |     0.068 |      0.060 | False     |
| T35    | soil   | ICRAF_ISRIC -> KSSL (ph)                              |    2222 |    6000 |     0.068 |      0.104 | True      |
| T36    | soil   | ICRAF_ISRIC -> LUCAS (ph)                             |    2222 |     589 |     0.068 |      0.216 | True      |
| T37    | soil   | ICRAF_ISRIC -> NEON (ph)                              |    2222 |     635 |     0.068 |      0.118 | True      |
| T38    | soil   | ICRAF_ISRIC -> GEMAS (cec)                            |    2229 |    4131 |     0.021 |      0.048 | False     |
| T39    | soil   | ICRAF_ISRIC -> KSSL (cec)                             |    2229 |    6000 |     0.021 |      0.062 | False     |
| T40    | soil   | ICRAF_ISRIC -> LUCAS (cec)                            |    2229 |     589 |     0.021 |      0.098 | False     |
| T41    | soil   | ICRAF_ISRIC -> NEON (cec)                             |    2229 |     637 |     0.021 |      0.050 | False     |
| T42    | soil   | ICRAF_ISRIC -> AFSIS1 (sand)                          |    2275 |    1891 |     0.040 |      0.105 | True      |
| T43    | soil   | ICRAF_ISRIC -> CAF (sand)                             |    2275 |     464 |     0.040 |      0.183 | True      |
| T44    | soil   | ICRAF_ISRIC -> KSSL (sand)                            |    2275 |    6000 |     0.040 |      0.151 | True      |
| T45    | soil   | ICRAF_ISRIC -> LUCAS (sand)                           |    2275 |     589 |     0.040 |      0.248 | True      |
| T46    | soil   | ICRAF_ISRIC -> NEON (sand)                            |    2275 |     615 |     0.040 |      0.220 | True      |
| T47    | mango  | Mango 2015-2017 -> season 2018, instrument 15006 (dm) |   12454 |    3152 |     0.099 |      0.101 | True      |
| T48    | mango  | Mango 2015-2017 -> season 2018, instrument 15014 (dm) |   12454 |     628 |     0.099 |      0.013 | False     |
| T49    | mango  | Mango 2015-2017 -> season 2018, instrument 15016 (dm) |   12454 |     306 |     0.099 |      0.026 | False     |
| T50    | mango  | Mango 2015-2017 -> season 2018, instrument 15023 (dm) |   12454 |     548 |     0.099 |      0.093 | False     |
| T51    | mango  | Mango 2015-2017 -> season 2018, instrument 15038 (dm) |   12454 |     302 |     0.099 |      0.020 | False     |
| T52    | mango  | Mango 2015-2017 -> season 2018, instrument 16041 (dm) |   12454 |     616 |     0.099 |      0.016 | False     |
| T53    | mango  | Mango 2015-2017 -> season 2018, instrument 16048 (dm) |   12454 |    1466 |     0.099 |      0.516 | True      |
| T54    | mango  | Mango 2015-2017 -> season 2018, instrument 17057 (dm) |   12454 |    1447 |     0.099 |      0.091 | False     |
| T55    | mango  | Mango 2015-2017 -> season 2018, instrument 18007 (dm) |   12454 |     489 |     0.099 |      0.029 | False     |
| T56    | mango  | Mango 2015-2017 -> season 2018, instrument 18029 (dm) |   12454 |    1046 |     0.099 |      0.115 | True      |
| T57    | mango  | Mango 2015-2017 -> season 2018, instrument 18030 (dm) |   12454 |     464 |     0.099 |      0.009 | False     |
| T58    | mango  | Mango 2015-2017 -> season 2019, instrument 15006 (dm) |   12454 |     624 |     0.099 |      0.053 | False     |
| T59    | mango  | Mango 2015-2017 -> season 2019, instrument 15013 (dm) |   12454 |     320 |     0.099 |      0.147 | True      |
| T60    | mango  | Mango 2015-2017 -> season 2019, instrument 15014 (dm) |   12454 |     794 |     0.099 |      0.117 | True      |
| T61    | mango  | Mango 2015-2017 -> season 2019, instrument 15025 (dm) |   12454 |     320 |     0.099 |      0.119 | True      |
| T62    | mango  | Mango 2015-2017 -> season 2019, instrument 16032 (dm) |   12454 |     320 |     0.099 |      0.931 | True      |
| T63    | mango  | Mango 2015-2017 -> season 2019, instrument 16041 (dm) |   12454 |     633 |     0.099 |      0.106 | True      |
| T64    | mango  | Mango 2015-2017 -> season 2019, instrument 17033 (dm) |   12454 |     320 |     0.099 |      0.119 | True      |
| T65    | mango  | Mango 2015-2017 -> season 2019, instrument 18007 (dm) |   12454 |     512 |     0.099 |      0.154 | True      |
| T66    | mango  | Mango 2015-2017 -> season 2019, instrument 18044 (dm) |   12454 |     522 |     0.099 |      0.077 | False     |
| T67    | mango  | Mango 2015-2017 -> season 2020, instrument 15014 (dm) |   12454 |    1143 |     0.099 |      0.290 | True      |
| T68    | mango  | Mango 2015-2017 -> season 2020, instrument 15038 (dm) |   12454 |     619 |     0.099 |      0.286 | True      |
| T69    | mango  | Mango 2015-2017 -> season 2020, instrument 16041 (dm) |   12454 |     316 |     0.099 |      0.120 | True      |
| T70    | mango  | Mango 2015-2017 -> season 2020, instrument 18007 (dm) |   12454 |     696 |     0.099 |      0.099 | False     |


**Table S3.** False-alarm rates at the boundary of H0 over 2,000 samples, pooled over units (study 1, Exp-V). fa_pooled: alarms / streams; ci: Clopper–Pearson 95 % interval.

| null                   | method        |   n_streams |   alarms |   fa_pooled |   ci_lo |   ci_hi |
|:-----------------------|:--------------|------------:|---------:|------------:|--------:|--------:|
| iid_boundary           | AV-A          |       21000 |       54 |      0.0026 |  0.0019 |  0.0034 |
| iid_boundary           | AV-A-DR       |       21000 |        0 |      0.0000 |  0.0000 |  0.0002 |
| iid_boundary           | AV-A-g98      |       21000 |       46 |      0.0022 |  0.0016 |  0.0029 |
| iid_boundary           | AV-A-hedge    |       21000 |       67 |      0.0032 |  0.0025 |  0.0041 |
| iid_boundary           | AV-A-mix      |       21000 |      415 |      0.0198 |  0.0179 |  0.0217 |
| iid_boundary           | AV-U          |       21000 |       68 |      0.0032 |  0.0025 |  0.0041 |
| iid_boundary           | B1-binom      |       21000 |     3795 |      0.1807 |  0.1755 |  0.1860 |
| iid_boundary           | B2-binom-bonf |       21000 |      246 |      0.0117 |  0.0103 |  0.0133 |
| iid_boundary           | B3-pchart     |       21000 |      246 |      0.0117 |  0.0103 |  0.0133 |
| iid_boundary           | B4-cusum      |       21000 |     1058 |      0.0504 |  0.0475 |  0.0534 |
| iid_boundary           | B4-cusum-50k  |       21000 |       11 |      0.0005 |  0.0003 |  0.0009 |
| iid_boundary           | B5-ewma       |       21000 |     1025 |      0.0488 |  0.0459 |  0.0518 |
| nonstationary_boundary | AV-A          |       21000 |        3 |      0.0001 |  0.0000 |  0.0004 |
| nonstationary_boundary | AV-A-DR       |       21000 |        0 |      0.0000 |  0.0000 |  0.0002 |
| nonstationary_boundary | AV-A-g98      |       21000 |        3 |      0.0001 |  0.0000 |  0.0004 |
| nonstationary_boundary | AV-A-hedge    |       21000 |        4 |      0.0002 |  0.0001 |  0.0005 |
| nonstationary_boundary | AV-A-mix      |       21000 |      212 |      0.0101 |  0.0088 |  0.0115 |
| nonstationary_boundary | AV-U          |       21000 |        5 |      0.0002 |  0.0001 |  0.0006 |
| nonstationary_boundary | B1-binom      |       21000 |      739 |      0.0352 |  0.0327 |  0.0378 |
| nonstationary_boundary | B2-binom-bonf |       21000 |       36 |      0.0017 |  0.0012 |  0.0024 |
| nonstationary_boundary | B3-pchart     |       21000 |       36 |      0.0017 |  0.0012 |  0.0024 |
| nonstationary_boundary | B4-cusum      |       21000 |       97 |      0.0046 |  0.0037 |  0.0056 |
| nonstationary_boundary | B4-cusum-50k  |       21000 |        0 |      0.0000 |  0.0000 |  0.0002 |
| nonstationary_boundary | B5-ewma       |       21000 |      209 |      0.0100 |  0.0087 |  0.0114 |


**Table S4.** False-alarm rates over long in-control deployments (study 1, Exp-H), by horizon.

| null            | method       |   horizon |   n_streams |   alarms |   fa_pooled |   ci_lo |   ci_hi |
|:----------------|:-------------|----------:|------------:|---------:|------------:|--------:|--------:|
| boundary_T20000 | AV-A         |      2000 |        2600 |        8 |      0.0031 |  0.0013 |  0.0061 |
| boundary_T20000 | AV-A         |     20000 |        2600 |       83 |      0.0319 |  0.0255 |  0.0394 |
| boundary_T20000 | AV-U         |      2000 |        2600 |       17 |      0.0065 |  0.0038 |  0.0104 |
| boundary_T20000 | AV-U         |     20000 |        2600 |       91 |      0.0350 |  0.0283 |  0.0428 |
| boundary_T20000 | B1-binom     |      2000 |        2600 |      486 |      0.1869 |  0.1721 |  0.2024 |
| boundary_T20000 | B1-binom     |     20000 |        2600 |     2297 |      0.8835 |  0.8705 |  0.8956 |
| boundary_T20000 | B3-pchart    |      2000 |        2600 |       36 |      0.0138 |  0.0097 |  0.0191 |
| boundary_T20000 | B3-pchart    |     20000 |        2600 |      313 |      0.1204 |  0.1081 |  0.1335 |
| boundary_T20000 | B4-cusum     |      2000 |        2600 |        4 |      0.0015 |  0.0004 |  0.0039 |
| boundary_T20000 | B4-cusum     |     20000 |        2600 |      125 |      0.0481 |  0.0402 |  0.0570 |
| boundary_T20000 | B4-cusum-2k  |      2000 |        2600 |      133 |      0.0512 |  0.0430 |  0.0603 |
| boundary_T20000 | B4-cusum-2k  |     20000 |        2600 |     1349 |      0.5188 |  0.4994 |  0.5382 |
| boundary_T20000 | B4-cusum-50k |      2000 |        2600 |        0 |      0.0000 |  0.0000 |  0.0014 |
| boundary_T20000 | B4-cusum-50k |     20000 |        2600 |       47 |      0.0181 |  0.0133 |  0.0240 |
| boundary_T20000 | B5-ewma      |      2000 |        2600 |       17 |      0.0065 |  0.0038 |  0.0104 |
| boundary_T20000 | B5-ewma      |     20000 |        2600 |      147 |      0.0565 |  0.0480 |  0.0661 |
| boundary_T20000 | B5-ewma-2k   |      2000 |        2600 |      136 |      0.0523 |  0.0441 |  0.0616 |
| boundary_T20000 | B5-ewma-2k   |     20000 |        2600 |     1144 |      0.4400 |  0.4208 |  0.4593 |
| indomain_T20000 | B6-QT2-cusum |      2000 |        2600 |      427 |      0.1642 |  0.1502 |  0.1790 |
| indomain_T20000 | B6-QT2-cusum |     20000 |        2600 |     1057 |      0.4065 |  0.3876 |  0.4257 |
| indomain_T20000 | B7-CTM       |      2000 |        2600 |      406 |      0.1562 |  0.1424 |  0.1707 |
| indomain_T20000 | B7-CTM       |     20000 |        2600 |      735 |      0.2827 |  0.2654 |  0.3004 |


**Table S5.** Restricted mean delay (samples, capped at 1,500) per unit and monitor (study 1, Exp-M, b = 0.05). rate_tgt: exceedance rate of the target pool.

| unit         | label                                          |   rate_tgt |   AV-A |   AV-U |   B1-binom |   B3-pchart |   B4-cusum |   B4-cusum-50k |   B5-ewma |   B6-QT2-cusum |   B7-CTM |
|:-------------|:-----------------------------------------------|-----------:|-------:|-------:|-----------:|------------:|-----------:|---------------:|----------:|---------------:|---------:|
| S01          | KSSL muglight 2010-12 -> KSSL muglight 2014-15 |      0.089 |  1,500 |  1,500 |      1,462 |       1,500 |      1,499 |          1,500 |     1,492 |          1,354 |    1,470 |
| S02          | KSSL muglight -> KSSL contact probe            |      0.105 |  1,500 |  1,497 |      1,383 |       1,497 |      1,474 |          1,500 |     1,463 |             10 |       15 |
| S03          | KSSL -> LUCAS (SOC)                            |      0.106 |  1,500 |  1,499 |      1,394 |       1,494 |      1,472 |          1,500 |     1,472 |              9 |       19 |
| S04          | KSSL -> ICRAF-ISRIC (clay)                     |      0.344 |    762 |    789 |        459 |         769 |        431 |            876 |       447 |             24 |       40 |
| S05          | KSSL -> BESB (clay)                            |      0.319 |    914 |    878 |        559 |         852 |        531 |            976 |       560 |             24 |       44 |
| S06          | KSSL -> Geocradle (clay)                       |      0.201 |  1,438 |  1,392 |        946 |       1,385 |      1,091 |          1,463 |     1,143 |             37 |       41 |
| S07          | KSSL -> LUCAS (pH)                             |      0.978 |    156 |    170 |        288 |         311 |        111 |            212 |        88 |              8 |       13 |
| S08          | KSSL MIR -> NEON soils scanned at WCRC (SOC)   |      0.138 |  1,480 |  1,489 |      1,278 |       1,475 |      1,387 |          1,498 |     1,409 |             20 |       47 |
| S09          | KSSL MIR -> ICRAF-ISRIC (clay)                 |      0.228 |  1,378 |  1,275 |        735 |       1,222 |        856 |          1,361 |       960 |             23 |       33 |
| S10          | KSSL MIR -> AfSIS-1 (clay)                     |      0.586 |    329 |    321 |        310 |         363 |        209 |            381 |       175 |             52 |       60 |
| S11          | KSSL MIR -> AfSIS-1 (pH)                       |      0.062 |  1,500 |  1,500 |      1,495 |       1,500 |      1,499 |          1,500 |     1,499 |             59 |       88 |
| S12          | KSSL MIR -> CAF (clay)                         |      0.498 |    481 |    442 |        373 |         464 |        269 |            515 |       236 |             11 |       28 |
| S13          | Tablets instrument 1 -> instrument 2 (API)     |      0.122 |  1,500 |  1,495 |      1,337 |       1,496 |      1,450 |          1,500 |     1,440 |              – |       13 |
| S14-moisture | Corn m5 -> mp6 (4 properties)                  |      1.000 |    164 |    163 |        284 |         303 |        108 |            203 |        81 |             10 |       20 |
| S14-oil      | Corn m5 -> mp6 (4 properties)                  |      0.900 |    210 |    193 |        273 |         304 |        124 |            234 |        96 |             10 |       19 |
| S14-protein  | Corn m5 -> mp6 (4 properties)                  |      1.000 |    156 |    177 |        299 |         308 |        114 |            217 |        90 |             10 |       20 |
| S14-starch   | Corn m5 -> mp6 (4 properties)                  |      1.000 |    150 |    175 |        293 |         309 |        118 |            213 |        91 |             10 |       20 |
| S15-moisture | Corn m5 -> mp5 (4 properties)                  |      1.000 |    165 |    167 |        279 |         301 |        108 |            205 |        80 |             10 |       20 |
| S15-oil      | Corn m5 -> mp5 (4 properties)                  |      0.167 |  1,480 |  1,465 |      1,098 |       1,423 |      1,270 |          1,485 |     1,303 |             10 |       20 |
| S15-protein  | Corn m5 -> mp5 (4 properties)                  |      1.000 |    165 |    159 |        290 |         316 |        104 |            203 |        79 |             10 |       19 |
| S15-starch   | Corn m5 -> mp5 (4 properties)                  |      1.000 |    153 |    175 |        294 |         310 |        112 |            217 |        86 |             10 |       19 |


**Table S6.** Primary comparison (study 1, Exp-M, b = 0.05): AV-A against each baseline over the harmful units. Differences are RMD(AV-A) − RMD(comparator) in samples; HL, Hodges–Lehmann estimate with bootstrap 95 % interval; Holm-adjusted two-sided Wilcoxon signed-rank p.

| comparator    |   n_scenarios |   n_ref_better |   n_ties |   n_ref_worse |   hl_diff |   hl_ci_lo |   hl_ci_hi |   rank_biserial |   holm_p |
|:--------------|--------------:|---------------:|---------:|--------------:|----------:|-----------:|-----------:|----------------:|---------:|
| AV-U          |            19 |              7 |        0 |            12 |     4.301 |     -7.047 |     18.728 |          -0.221 |    0.675 |
| B1-binom      |            19 |              8 |        0 |            11 |    92.536 |    -17.309 |    205.215 |          -0.326 |    0.675 |
| B2-binom-bonf |            19 |             10 |        0 |             9 |   -48.724 |    -79.241 |      5.032 |           0.368 |    0.675 |
| B3-pchart     |            19 |             10 |        0 |             9 |   -48.724 |    -79.241 |      5.032 |           0.368 |    0.675 |
| B4-cusum      |            19 |              0 |        0 |            19 |   120.629 |     54.176 |    210.005 |          -1.000 |    0.000 |
| B4-cusum-50k  |            19 |             15 |        3 |             1 |   -33.170 |    -50.302 |    -20.185 |           0.971 |    0.000 |
| B5-ewma       |            19 |              0 |        0 |            19 |   122.120 |     72.374 |    200.175 |          -1.000 |    0.000 |
| B6-QT2-cusum  |            18 |              0 |        0 |            18 |   773.451 |    215.531 |    884.054 |          -1.000 |    0.000 |
| B7-CTM        |            19 |              0 |        0 |            19 |   787.912 |    294.892 |    934.144 |          -1.000 |    0.000 |


**Table S7.** Benign and near-boundary units (study 1): pre-change false-alarm rate (fa_pre), post-change alarm probability (power) and probability of any alarm (alarm_any).

| scenario   | method        |   fa_pre |   power |   alarm_any |
|:-----------|:--------------|---------:|--------:|------------:|
| S01        | AV-A          |    0.000 |   0.000 |       0.000 |
| S01        | AV-U          |    0.000 |   0.000 |       0.000 |
| S01        | B1-binom      |    0.000 |   0.075 |       0.075 |
| S01        | B2-binom-bonf |    0.000 |   0.000 |       0.000 |
| S01        | B3-pchart     |    0.000 |   0.000 |       0.000 |
| S01        | B4-cusum      |    0.000 |   0.005 |       0.005 |
| S01        | B4-cusum-50k  |    0.000 |   0.000 |       0.000 |
| S01        | B5-ewma       |    0.000 |   0.020 |       0.020 |
| S01        | B6-QT2-cusum  |    0.250 |   0.167 |       0.375 |
| S01        | B7-CTM        |    0.270 |   0.021 |       0.285 |
| S11        | AV-A          |    0.000 |   0.000 |       0.000 |
| S11        | AV-U          |    0.000 |   0.000 |       0.000 |
| S11        | B1-binom      |    0.015 |   0.015 |       0.030 |
| S11        | B2-binom-bonf |    0.000 |   0.005 |       0.005 |
| S11        | B3-pchart     |    0.000 |   0.005 |       0.005 |
| S11        | B4-cusum      |    0.000 |   0.005 |       0.005 |
| S11        | B4-cusum-50k  |    0.000 |   0.000 |       0.000 |
| S11        | B5-ewma       |    0.000 |   0.005 |       0.005 |
| S11        | B6-QT2-cusum  |    0.015 |   1.000 |       1.000 |
| S11        | B7-CTM        |    0.000 |   1.000 |       1.000 |


**Table S8.** Effect of the reference budget b (study 1, Exp-B): mean RMD and power over harmful units, maximum pre-change false-alarm rate, mean number of references per stream.

|     b | method       |   rmd_mean |   power_mean |   fa_pre_max |   refs_total |
|------:|:-------------|-----------:|-------------:|-------------:|-------------:|
| 0.020 | AV-A         |  1,006.346 |        0.522 |        0.000 |       40.167 |
| 0.020 | AV-A-hedge   |    986.550 |        0.524 |        0.000 |       40.167 |
| 0.020 | AV-U         |    955.459 |        0.561 |        0.000 |       39.954 |
| 0.020 | B1-binom     |    944.509 |        0.644 |        0.000 |       39.954 |
| 0.020 | B4-cusum     |    725.949 |        0.697 |        0.000 |       39.954 |
| 0.020 | B4-cusum-50k |    988.773 |        0.551 |        0.000 |       39.954 |
| 0.050 | AV-A         |    741.048 |        0.651 |        0.000 |      100.289 |
| 0.050 | AV-A-hedge   |    739.575 |        0.648 |        0.000 |      100.289 |
| 0.050 | AV-U         |    732.688 |        0.659 |        0.000 |       99.896 |
| 0.050 | B1-binom     |    640.639 |        0.795 |        0.010 |       99.896 |
| 0.050 | B4-cusum     |    596.839 |        0.752 |        0.000 |       99.896 |
| 0.050 | B4-cusum-50k |    776.886 |        0.652 |        0.000 |       99.896 |
| 0.100 | AV-A         |    581.827 |        0.727 |        0.000 |      200.555 |
| 0.100 | AV-A-hedge   |    588.355 |        0.724 |        0.000 |      200.555 |
| 0.100 | AV-U         |    593.211 |        0.721 |        0.000 |      199.869 |
| 0.100 | B1-binom     |    436.858 |        0.866 |        0.045 |      199.869 |
| 0.100 | B4-cusum     |    503.846 |        0.788 |        0.000 |      199.869 |
| 0.100 | B4-cusum-50k |    635.057 |        0.714 |        0.000 |      199.869 |
| 0.200 | AV-A         |    463.387 |        0.791 |        0.000 |      401.064 |
| 0.200 | AV-A-hedge   |    470.332 |        0.789 |        0.000 |      401.064 |
| 0.200 | AV-U         |    483.049 |        0.777 |        0.005 |      399.892 |
| 0.200 | B1-binom     |    287.877 |        0.935 |        0.065 |      399.892 |
| 0.200 | B4-cusum     |    423.057 |        0.818 |        0.005 |      399.892 |
| 0.200 | B4-cusum-50k |    522.638 |        0.765 |        0.000 |      399.892 |


**Table S9.** Error analysis per unit (study 1, Exp-E). bias_over_lambda and sd_over_lambda: mean and SD of target errors relative to λ; rate_after_bias_removal: exceedance rate after subtracting the mean bias; proxy_auc: AUC of the exceedance proxy on the target pool; var_ratio: variance of the adaptive relative to the uniform IPW estimator (proxy and oracle).

| unit         |   rate_tgt |   bias_over_lambda |   sd_over_lambda |   rate_after_bias_removal |   proxy_auc |   var_ratio_adaptive |   var_ratio_oracle |
|:-------------|-----------:|-------------------:|-----------------:|--------------------------:|------------:|---------------------:|-------------------:|
| S01          |      0.089 |             -0.176 |            1.397 |                     0.084 |       0.978 |                0.321 |              0.118 |
| S02          |      0.105 |              0.020 |            1.373 |                     0.105 |       0.889 |                0.598 |              0.134 |
| S03          |      0.106 |             -0.613 |            0.950 |                     0.062 |       0.940 |                0.539 |              0.134 |
| S04          |      0.344 |             -0.795 |            0.936 |                     0.247 |       0.739 |                0.913 |              0.365 |
| S05          |      0.319 |             -0.616 |            1.052 |                     0.293 |       0.697 |                0.949 |              0.341 |
| S06          |      0.201 |             -0.528 |            0.786 |                     0.165 |       0.778 |                0.872 |              0.226 |
| S07          |      0.978 |              2.478 |            0.827 |                     0.209 |       0.905 |                1.006 |              0.979 |
| S08          |      0.138 |              0.501 |            1.403 |                     0.123 |       0.979 |                0.471 |              0.165 |
| S09          |      0.228 |             -0.019 |            0.951 |                     0.229 |       0.661 |                1.115 |              0.252 |
| S10          |      0.586 |             -1.083 |            1.118 |                     0.325 |       0.625 |                1.156 |              0.600 |
| S11          |      0.062 |              0.299 |            0.458 |                     0.032 |       0.697 |                0.923 |              0.092 |
| S12          |      0.498 |              0.016 |            1.495 |                     0.506 |       0.604 |                1.058 |              0.514 |
| S13          |      0.122 |             -0.221 |            0.773 |                     0.124 |       0.765 |                0.885 |              0.149 |
| S14-moisture |      1.000 |             -4.781 |            1.021 |                     0.400 |           – |                1.000 |              1.000 |
| S14-oil      |      0.900 |              2.350 |            1.023 |                     0.367 |       0.494 |                1.012 |              0.903 |
| S14-protein  |      1.000 |             -7.671 |            0.891 |                     0.400 |           – |                1.009 |              1.000 |
| S14-starch   |      1.000 |              7.009 |            1.558 |                     0.500 |           – |                1.000 |              1.000 |
| S15-moisture |      1.000 |             -4.910 |            0.894 |                     0.267 |           – |                1.017 |              1.000 |
| S15-oil      |      0.167 |              0.289 |            0.640 |                     0.133 |       0.504 |                1.056 |              0.193 |
| S15-protein  |      1.000 |             -3.618 |            0.744 |                     0.167 |           – |                1.000 |              1.000 |
| S15-starch   |      1.000 |              9.442 |            1.261 |                     0.400 |           – |                1.005 |              1.000 |


**Table S10.** Four corn properties monitored jointly (Exp-R): family-wise false-alarm rate (fwer) at the boundary and detection after instrument transfer, with the K/α threshold.

| scenario   | setting                            | stream        |   fwer |    n |   fa_pre |   power |   delay_median |
|:-----------|:-----------------------------------|:--------------|-------:|-----:|---------:|--------:|---------------:|
| S14        | Bonferroni K/alpha (FWER)          | boundary_null |  0.003 | 1000 |        – |       – |              – |
| S14        | per-property 1/alpha (uncorrected) | boundary_null |  0.029 | 1000 |        – |       – |              – |
| S14        | Bonferroni K/alpha (FWER)          | change        |      – |  200 |    0.000 |   1.000 |         86.500 |
| S15        | Bonferroni K/alpha (FWER)          | boundary_null |  0.001 | 1000 |        – |       – |              – |
| S15        | per-property 1/alpha (uncorrected) | boundary_null |  0.026 | 1000 |        – |       – |              – |
| S15        | Bonferroni K/alpha (FWER)          | change        |      – |  200 |    0.000 |   1.000 |         80.500 |


**Table S11.** Late reference results (Exp-X6, exploratory, D19), AV-U-lab on the study-1 units: mean RMD over harmful units, maximum pre-change false-alarm rate and boundary false-alarm rate (2,000 samples) with Clopper–Pearson interval. Lags in samples; '-arrival': results used in order of arrival.

| lag            |   rmd_harmful |   fa_pre_max |   fa_boundary |     lo |     hi |   max_unit |     n |
|:---------------|--------------:|-------------:|--------------:|-------:|-------:|-----------:|------:|
| none           |           697 |       0.0000 |        0.0042 | 0.0034 | 0.0052 |     0.0080 | 21000 |
| fixed100       |           765 |       0.0000 |        0.0040 | 0.0032 | 0.0049 |     0.0080 | 21000 |
| fixed500       |         1,026 |       0.0000 |        0.0030 | 0.0023 | 0.0038 |     0.0070 | 21000 |
| exp100         |           854 |       0.0000 |        0.0037 | 0.0029 | 0.0046 |     0.0070 | 21000 |
| exp500         |         1,465 |       0.0000 |        0.0007 | 0.0004 | 0.0011 |     0.0020 | 21000 |
| exp100-arrival |           768 |       0.0000 |        0.0043 | 0.0034 | 0.0053 |     0.0070 | 21000 |
| exp500-arrival |           933 |       0.0000 |        0.0031 | 0.0024 | 0.0040 |     0.0060 | 21000 |


**Table S12.** Noisier reference laboratory (Exp-X7, exploratory, D20): reference noise SD = k × SD of validation errors; in-control exceedance rate and AV-U-lab alarm rate over 2,000 samples (mean and maximum over the 21 units); n_over_p0: units whose exceedance rate exceeded p0.

|     k |   exceed_mean |   exceed_max |   alarm_mean |   alarm_max |   n_over_p0 |
|------:|--------------:|-------------:|-------------:|------------:|------------:|
| 0.000 |         0.056 |        0.067 |        0.000 |       0.000 |           0 |
| 0.250 |         0.062 |        0.100 |        0.000 |       0.000 |           0 |
| 0.500 |         0.083 |        0.144 |        0.005 |       0.055 |           4 |
| 1.000 |         0.187 |        0.319 |        0.364 |       0.995 |          21 |


**Table S13.** Real scan-date order (Exp-X3, exploratory): alarm rates over 2,000-scan windows of the KSSL vis-NIR in-domain pools and the S01 target pool, chronological versus random order.

| order         | method        |    fa |    lo |    hi |   min_unit |   max_unit |    n |
|:--------------|:--------------|------:|------:|------:|-----------:|-----------:|-----:|
| chronological | AV-A          | 0.007 | 0.004 | 0.013 |      0.000 |      0.050 | 1600 |
| chronological | AV-U          | 0.008 | 0.004 | 0.014 |      0.000 |      0.050 | 1600 |
| chronological | AV-U-lab      | 0.010 | 0.006 | 0.016 |      0.000 |      0.075 | 1600 |
| chronological | B4-cusum      | 0.044 | 0.035 | 0.056 |      0.000 |      0.225 | 1600 |
| chronological | B4-cusum-50k  | 0.003 | 0.001 | 0.007 |      0.000 |      0.025 | 1600 |
| chronological | B6-QT2-cusum  | 1.000 | 0.998 | 1.000 |      1.000 |      1.000 | 1600 |
| chronological | B7-CTM        | 0.674 | 0.650 | 0.697 |      0.325 |      0.995 | 1600 |
| chronological | B8-bias-cusum | 0.181 | 0.162 | 0.200 |      0.060 |      0.550 | 1600 |
| chronological | B9-PR-CMEB    | 0.000 | 0.000 | 0.002 |      0.000 |      0.000 | 1600 |
| random        | AV-A          | 0.001 | 0.000 | 0.003 |      0.000 |      0.005 | 1600 |
| random        | AV-U          | 0.000 | 0.000 | 0.002 |      0.000 |      0.000 | 1600 |
| random        | AV-U-lab      | 0.001 | 0.000 | 0.003 |      0.000 |      0.005 | 1600 |
| random        | B4-cusum      | 0.003 | 0.001 | 0.007 |      0.000 |      0.020 | 1600 |
| random        | B4-cusum-50k  | 0.000 | 0.000 | 0.002 |      0.000 |      0.000 | 1600 |
| random        | B6-QT2-cusum  | 0.323 | 0.300 | 0.346 |      0.015 |      0.930 | 1600 |
| random        | B7-CTM        | 0.184 | 0.165 | 0.204 |      0.015 |      0.900 | 1600 |
| random        | B8-bias-cusum | 0.094 | 0.080 | 0.110 |      0.015 |      0.250 | 1600 |
| random        | B9-PR-CMEB    | 0.000 | 0.000 | 0.002 |      0.000 |      0.000 | 1600 |


**Table S14.** Planning (Exp-X4, exploratory): reference analyses to alarm after a change to p1, against the lower bound for any valid monitor (bound_any_test) and the IPW bound (bound_ipw); eff_any = bound / observed mean.

|    b |   p1 | method     |   power |   refs_mean |   refs_median |   bound_any_test |   bound_ipw |   eff_any |
|-----:|-----:|:-----------|--------:|------------:|--------------:|-----------------:|------------:|----------:|
| 0.02 | 0.15 | AV-U       |    0.47 |      219.89 |        220.00 |           244.85 |      276.88 |      1.11 |
| 0.02 | 0.15 | AV-U-lab   |    0.55 |      210.14 |        206.00 |           244.85 |      276.88 |      1.17 |
| 0.02 | 0.15 | B9-PR-CMEB |    0.25 |      290.05 |        298.50 |           244.85 |      276.88 |      0.84 |
| 0.02 | 0.20 | AV-U       |    0.98 |      138.43 |        123.00 |            67.47 |       77.55 |      0.49 |
| 0.02 | 0.20 | AV-U-lab   |    0.99 |      117.88 |        103.00 |            67.47 |       77.55 |      0.57 |
| 0.02 | 0.20 | B9-PR-CMEB |    0.96 |      197.73 |        191.00 |            67.47 |       77.55 |      0.34 |
| 0.02 | 0.30 | AV-U       |    1.00 |       48.17 |         42.00 |            19.50 |       23.12 |      0.40 |
| 0.02 | 0.30 | AV-U-lab   |    1.00 |       39.87 |         35.00 |            19.50 |       23.12 |      0.49 |
| 0.02 | 0.30 | B9-PR-CMEB |    1.00 |       74.06 |         68.00 |            19.50 |       23.12 |      0.26 |
| 0.02 | 0.50 | AV-U       |    1.00 |       18.45 |         17.00 |             5.86 |        7.40 |      0.32 |
| 0.02 | 0.50 | AV-U-lab   |    1.00 |       15.47 |         14.00 |             5.86 |        7.40 |      0.38 |
| 0.02 | 0.50 | B9-PR-CMEB |    1.00 |       25.85 |         25.00 |             5.86 |        7.40 |      0.23 |
| 0.02 | 0.80 | AV-U       |    1.00 |        9.57 |          9.00 |             2.20 |        3.11 |      0.23 |
| 0.02 | 0.80 | AV-U-lab   |    1.00 |        7.86 |          7.00 |             2.20 |        3.11 |      0.28 |
| 0.02 | 0.80 | B9-PR-CMEB |    1.00 |        9.79 |          8.00 |             2.20 |        3.11 |      0.22 |
| 0.05 | 0.15 | AV-U       |    0.87 |      400.97 |        358.00 |           244.85 |      276.88 |      0.61 |
| 0.05 | 0.15 | AV-U-lab   |    0.89 |      364.20 |        313.00 |           244.85 |      276.88 |      0.67 |
| 0.05 | 0.15 | B9-PR-CMEB |    0.90 |      544.87 |        533.00 |           244.85 |      276.88 |      0.45 |
| 0.05 | 0.20 | AV-U       |    1.00 |      140.47 |        119.00 |            67.47 |       77.55 |      0.48 |
| 0.05 | 0.20 | AV-U-lab   |    1.00 |      117.22 |         97.50 |            67.47 |       77.55 |      0.58 |
| 0.05 | 0.20 | B9-PR-CMEB |    1.00 |      200.21 |        190.00 |            67.47 |       77.55 |      0.34 |
| 0.05 | 0.30 | AV-U       |    1.00 |       48.52 |         43.00 |            19.50 |       23.12 |      0.40 |
| 0.05 | 0.30 | AV-U-lab   |    1.00 |       40.78 |         35.00 |            19.50 |       23.12 |      0.48 |
| 0.05 | 0.30 | B9-PR-CMEB |    1.00 |       73.82 |         71.00 |            19.50 |       23.12 |      0.26 |
| 0.05 | 0.50 | AV-U       |    1.00 |       18.34 |         17.00 |             5.86 |        7.40 |      0.32 |
| 0.05 | 0.50 | AV-U-lab   |    1.00 |       15.43 |         15.00 |             5.86 |        7.40 |      0.38 |
| 0.05 | 0.50 | B9-PR-CMEB |    1.00 |       25.88 |         25.00 |             5.86 |        7.40 |      0.23 |
| 0.05 | 0.80 | AV-U       |    1.00 |        9.44 |          9.00 |             2.20 |        3.11 |      0.23 |
| 0.05 | 0.80 | AV-U-lab   |    1.00 |        7.77 |          7.00 |             2.20 |        3.11 |      0.28 |
| 0.05 | 0.80 | B9-PR-CMEB |    1.00 |        9.68 |          8.00 |             2.20 |        3.11 |      0.23 |
| 0.10 | 0.15 | AV-U       |    0.99 |      504.98 |        409.50 |           244.85 |      276.88 |      0.48 |
| 0.10 | 0.15 | AV-U-lab   |    0.99 |      444.17 |        347.00 |           244.85 |      276.88 |      0.55 |
| 0.10 | 0.15 | B9-PR-CMEB |    1.00 |      614.47 |        576.50 |           244.85 |      276.88 |      0.40 |
| 0.10 | 0.20 | AV-U       |    1.00 |      140.45 |        117.50 |            67.47 |       77.55 |      0.48 |
| 0.10 | 0.20 | AV-U-lab   |    1.00 |      120.52 |         99.00 |            67.47 |       77.55 |      0.56 |
| 0.10 | 0.20 | B9-PR-CMEB |    1.00 |      203.26 |        190.00 |            67.47 |       77.55 |      0.33 |
| 0.10 | 0.30 | AV-U       |    1.00 |       46.52 |         42.00 |            19.50 |       23.12 |      0.42 |
| 0.10 | 0.30 | AV-U-lab   |    1.00 |       38.74 |         34.00 |            19.50 |       23.12 |      0.50 |
| 0.10 | 0.30 | B9-PR-CMEB |    1.00 |       73.45 |         71.00 |            19.50 |       23.12 |      0.27 |
| 0.10 | 0.50 | AV-U       |    1.00 |       18.47 |         17.00 |             5.86 |        7.40 |      0.32 |
| 0.10 | 0.50 | AV-U-lab   |    1.00 |       15.50 |         14.00 |             5.86 |        7.40 |      0.38 |
| 0.10 | 0.50 | B9-PR-CMEB |    1.00 |       25.75 |         25.00 |             5.86 |        7.40 |      0.23 |
| 0.10 | 0.80 | AV-U       |    1.00 |        9.37 |          9.00 |             2.20 |        3.11 |      0.23 |
| 0.10 | 0.80 | AV-U-lab   |    1.00 |        7.84 |          7.00 |             2.20 |        3.11 |      0.28 |
| 0.10 | 0.80 | B9-PR-CMEB |    1.00 |        9.73 |          8.00 |             2.20 |        3.11 |      0.23 |


**Table S15.** ISO 12099-type routine checks on the study-3 streams (D21, exploratory): uncorrected (B10) and with α spending (B10-spend), against AV-U-lab. fa_long: false alarms over 20,000 in-domain samples; fa_ideal: the same under simulated normal errors; rmd_harmful: mean RMD over harmful units; alarm_benign: mean alarm probability in benign units; chrono/random: mango windows in date and random order.

|                  |   AV-U-lab |   B10-iso12099 |   B10-iso-spend |
|:-----------------|-----------:|---------------:|----------------:|
| fa_long          |      0.011 |          0.926 |           0.566 |
| fa_long_lo       |      0.009 |          0.922 |           0.557 |
| fa_long_hi       |      0.013 |          0.930 |           0.574 |
| fa_long_max_unit |      0.065 |          1.000 |           1.000 |
| n_long           |      14000 |          14000 |           14000 |
| fa_ideal         |          – |          0.988 |           0.031 |
| rmd_harmful      |        922 |            383 |             538 |
| alarm_benign     |      0.000 |          0.686 |           0.332 |
| fa_pre_max       |      0.005 |          0.440 |           0.275 |
| chrono           |      0.285 |          0.955 |           0.655 |
| random           |      0.000 |          0.925 |           0.545 |


**Table S16.** Study-3 in-domain pools (one per calibration; D21): mean error in units of SEP_val/√20 (bias_z20), SD ratio to validation (sep_ratio), exceedance rate, excess kurtosis, and false-alarm rates over 20,000 samples of B10-spend and of its bias and SEP tests alone.

|   bias_z20 |   sep_ratio |   exceed_in |   kurtosis |   fa_spend |   fa_bias |   fa_sep |
|-----------:|------------:|------------:|-----------:|-----------:|----------:|---------:|
|     -1.303 |       1.183 |       0.099 |      0.784 |      0.728 |     0.258 |    0.652 |
|     -0.302 |       1.124 |       0.052 |     74.281 |      0.998 |     0.129 |    0.998 |
|     -0.266 |       0.683 |       0.021 |     20.053 |      0.194 |     0.007 |    0.193 |
|     -0.258 |       1.065 |       0.068 |      3.241 |      0.706 |     0.013 |    0.705 |
|     -0.214 |       1.020 |       0.054 |     17.235 |      0.953 |     0.050 |    0.953 |
|     -0.159 |       0.395 |       0.041 |     40.686 |      0.000 |     0.000 |    0.000 |
|     -0.112 |       1.011 |       0.051 |      4.843 |      0.554 |     0.019 |    0.549 |
|     -0.054 |       1.037 |       0.055 |      1.993 |      0.444 |     0.013 |    0.439 |
|      0.029 |       1.012 |       0.056 |      0.022 |      0.052 |     0.004 |    0.049 |
|      0.146 |       0.952 |       0.052 |     32.998 |      0.948 |     0.022 |    0.948 |
|      0.492 |       0.994 |       0.040 |      1.050 |      0.096 |     0.021 |    0.076 |
|      0.773 |       1.066 |       0.051 |      3.448 |      0.676 |     0.080 |    0.666 |


**Table S17.** Study 3, mango in real scan order (S6; stratification exploratory, D18): alarm rates over 2,000-spectrum windows with and without a stretch of 200 consecutive spectra exceeding λ in more than 2p0 of cases.

| method        |   local_violation |   no_local_violation |
|:--------------|------------------:|---------------------:|
| AV-A          |             0.434 |                0.000 |
| AV-U-lab      |             0.504 |                0.000 |
| AV-U-lab-sys  |             0.434 |                0.000 |
| B10-iso12099  |             1.000 |                0.897 |
| B4-cusum      |             0.726 |                0.023 |
| B4-cusum-50k  |             0.381 |                0.000 |
| B6-QT2-cusum  |             0.858 |                0.264 |
| B7-CTM        |             0.912 |                0.471 |
| B8-bias-cusum |             1.000 |                0.805 |
| B9-PR-CMEB    |             0.221 |                0.000 |

