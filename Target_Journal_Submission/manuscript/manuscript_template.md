---
title: "Anytime-valid ongoing performance verification of multivariate spectroscopic calibrations with a reference-analysis budget"
---

**Authors:** [Author names, affiliations and ORCID iDs to be completed by the authors]

**Corresponding author:** [name, postal address, e-mail]

# Abstract

Ongoing performance verification (OPV) checks, with occasional reference analyses, whether a multivariate calibration remains fit for purpose. Periodic tests and control charts lose their false-alarm guarantee when a deployment outlasts their design horizon, and spectral Q/T² monitors react to harmless spectral change. We formulate OPV as a sequential test of a total-error requirement: at most a fraction $p_0$ of predictions may deviate from the reference by more than an acceptance limit $\lambda$. The test is a betting e-process fed by reference analyses taken with known probabilities. Its false-alarm probability stays below $\alpha$ for any deployment length, and an information bound gives the number of reference analyses needed to detect a given failure. In a pre-registered benchmark of {{n_units}} calibration-transfer units (soil, tablet and corn spectra; {{budget_pct}} % of samples referenced), the false-alarm rate over 20,000 in-control samples was {{lh_AV_A_20000}} % ($\alpha$ = 5 %), against {{lh_B4_cusum_2k_20000}} % for a CUSUM designed for 2,000 samples. In real scan-date order, label-free monitors alarmed in {{xt_chronological_B7_CTM}}–{{xt_chronological_B6_QT2_cusum}} % of in-control windows, an ISO 12099-type bias chart in {{xt_chronological_B8_bias_cusum}} % and the e-process in {{xt_chronological_AV_A}} %. Detection was slower than with charts calibrated to a known horizon. Against a CUSUM designed for 50,000 samples, the e-process was faster in {{t_B4_cusum_50k_better}} of {{n_harm}} harmful units, but not with the originally registered discount. Betting only on referenced samples was faster in {{xl_B4_cusum_50k_better}} of {{n_harm}}, and faster than confidence-sequence risk tracking in {{xl_B9_PR_CMEB_better}} of {{n_harm}}. Diagnostic-guided sampling helped under strict limits, not when failures were bias-driven.

**Keywords:** ongoing performance verification; calibration transfer; near-infrared spectroscopy; partial least squares; sequential testing; e-values

# 1. Introduction

Multivariate calibrations of near-infrared (NIR), mid-infrared (MIR) and related spectra are used to predict concentrations, soil properties or product attributes in laboratories and in process analytical technology. After validation, a calibration operates for months or years. During that time instruments age or are replaced, sample populations drift and reference laboratories change procedures. The analytical procedure life-cycle framework therefore requires a third stage after design and qualification: ongoing performance verification (OPV). In OPV the user shows continuously that the procedure still meets its analytical target profile [@usp1220; @ichq14; @ichq2r2]. Calibration-maintenance practice implements OPV with two kinds of evidence [@wise2015maintenance; @feudale2002transfer; @workman2018transfer]. One is spectral diagnostics such as Hotelling's T² and the residual Q statistic, which flag samples unlike the calibration set [@jackson1979q; @kourti1995; @nomikos1995]. The other is periodic comparison of predictions with reference analyses, assessed with bias and slope checks, a significance test or a control chart of reference-minus-prediction differences [@iso12099; @page1954; @roberts1959; @reynolds1999].

Both kinds of evidence have a statistical weakness that becomes acute in long deployments. Periodic tests and Shewhart, CUSUM or EWMA charts control false alarms only for the number of looks, or the horizon, for which they were designed. Each further batch of reference results is another opportunity for a false alarm. Over an indefinite deployment, an unadjusted chart is certain to alarm eventually. Spectral diagnostics need no reference analyses, but they answer a different question: whether the spectra have changed, not whether the predictions have become unacceptable. Many spectral changes are harmless, and some harmful ones, such as a bias in a new reference laboratory, leave the spectra untouched. A recent study of conformal prediction intervals for NIR calibrations under new seasons, instruments and regions reached a related conclusion [@pn2027talanta]. No interval method rescued uncorrected instrument transfer, and labelled samples from the new group were needed. That study did not say how many such samples are needed, or when.

Sequential testing offers tools with guarantees that hold at every time point. A non-negative supermartingale under the null hypothesis, also called a test martingale or e-process, crosses $1/\alpha$ with probability at most $\alpha$ over an unbounded horizon (Ville's inequality) [@ville1939; @ramdas2023savi; @vovk2021evalues; @grunwald2024safe]. Betting constructions turn a stream of bounded observations into such processes with good power [@waudbysmith2024betting; @howard2021cs], and e-detectors extend them to change detection [@shin2024edetectors]. In machine learning these ideas have been used for several related tasks. One is tracking the risk of a deployed model [@podkopaev2022tracking]. Another is detecting distribution shift with conformal test martingales [@vovk2021retrain; @prinster2025watch; @bates2023outliers]. A third is calibrating prediction sets under a label budget with actively chosen labels [@csillag2024active]. Label-efficient model evaluation by importance sampling [@kossen2021active; @imberg2020optimal; @onlineactivetesting2026] and prediction-powered inference [@angelopoulos2023ppi; @kilian2025ppi] reduce the number of labels needed for fixed-sample estimates.

These methods differ from OPV in important ways. Risk tracking [@podkopaev2022tracking] observes the labels of all, or a fixed fraction of, deployed samples and does not choose which samples to label. Active risk-controlling prediction sets [@csillag2024active] calibrate a set-valued predictor rather than test a fixed model against a limit. Conformal martingales [@vovk2021retrain; @prinster2025watch] test exchangeability of the inputs, not prediction quality. To our knowledge, no published method combines these elements for the chemometric OPV problem. That problem has three features: (i) a fitness-for-purpose criterion stated as a total-error limit, (ii) reference analyses that are expensive and must be rationed, and (iii) calibration diagnostics (T², Q, ensemble spread) that could direct the rationed analyses to the samples most likely to fail. No study has measured, on real calibration-transfer data, how the classical tools behave in long deployments or how specific the label-free monitors are. This paper makes three contributions.

1. We formulate OPV as an anytime-valid test of a composite total-error null hypothesis and give a monitor, AV-OPV, that uses a reference budget (Section 2). Its error guarantee holds for any deployment length, any non-stationary in-control behaviour and any diagnostic-based sampling rule. The statistical building blocks are known; the formulation and its chemometric instantiation are new. We also derive how many reference analyses a valid monitor needs to detect a given failure, a planning question left open in earlier work [@pn2027talanta].
2. We pre-registered and ran a benchmark on {{n_units}} calibration-transfer units from public soil, pharmaceutical and agricultural data sets. It compares AV-OPV with periodic tests, Shewhart, CUSUM and EWMA charts, a label-free Q/T² chart and a conformal test martingale (Sections 3–4). Review-stage analyses add an ISO 12099-type bias chart, confidence-sequence risk tracking [@podkopaev2022tracking], the originally registered tuning and deployments in real scan-date order.
3. We report, including negative results, when diagnostic-guided allocation of reference analyses shortens detection and when it does not. We explain the difference with an error analysis that separates bias-driven from dispersion-driven failures.

# 2. Theory

## 2.1 OPV as a sequential hypothesis

Let $f$ be a validated calibration, $x_t$ the spectrum of the $t$-th routine sample, $y_t$ its (usually unobserved) reference value and $E_t = 1\{|f(x_t)-y_t|>\lambda\}$ the indicator that the prediction error exceeds the acceptance limit $\lambda$. In the total-error (accuracy-profile) view of method validation, a procedure is fit for purpose if at most a small proportion of results fall outside $\pm\lambda$ [@hubert2004sfstp]. We therefore define the in-control (null) hypothesis as

$$H_0:\quad \Pr(E_t = 1 \mid \mathcal F_{t-1}) \le p_0 \quad \text{for every } t,$$

where $\mathcal F_{t-1}$ contains everything observed before sample $t$: spectra, sampling decisions and the reference values actually measured. $H_0$ is composite and allows non-stationarity: the exceedance probability may vary from sample to sample, for example with seasons or sample types, provided it never exceeds $p_0$. An alarm means that the evidence against $H_0$ has become strong. The guarantee required is that $\Pr_{H_0}(\text{alarm at any time}) \le \alpha$, without a fixed horizon.

## 2.2 Betting e-process with sampled reference analyses

A reference analysis of sample $t$ is taken with probability $\pi_t\in[\pi_{\min},1]$, chosen before the sampling decision and allowed to depend on $x_t$ and on the past. Let $S_t\sim\text{Bernoulli}(\pi_t)$ be the sampling decision, drawn independently of $y_t$. The inverse-probability-weighted (IPW) [@horvitz1952] increment

$$Z_t = \frac{S_t E_t}{\pi_t}$$

is computable (it needs $E_t$ only when $S_t=1$) and is non-negative. It satisfies $\mathrm E[Z_t\mid\mathcal F_{t-1},x_t,y_t]=E_t$, so $\mathrm E[Z_t\mid\mathcal F_{t-1}] = \Pr(E_t=1\mid\mathcal F_{t-1}) \le p_0$ under $H_0$. For a predictable betting fraction $\kappa_t\in[0,1/p_0]$ (computed from data before $t$), the wealth process

$$W_t = \prod_{s=1}^{t}\{1+\kappa_s (Z_s-p_0)\}, \qquad W_0=1,$$

is non-negative, because $Z_s\ge 0$ and $\kappa_s p_0\le 1$. It satisfies $\mathrm E[W_t\mid\mathcal F_{t-1}]\le W_{t-1}$ under $H_0$. By Ville's inequality [@ville1939; @ramdas2023savi], the rule "alarm as soon as $W_t\ge 1/\alpha$" has false-alarm probability at most $\alpha$ over an unlimited horizon. This holds whatever the sampling probabilities, the betting fractions and the deployment length, provided that two conditions are met: $\pi_t$ and $\kappa_t$ are fixed before $y_t$ is measured, and the sampling decision is randomised independently of $y_t$. The quality of the diagnostics affects only power, never validity. At any time, $p_t = 1/\max_{s\le t}W_s$ is an anytime-valid p-value for $H_0$ [@ramdas2023savi].

**Intuition.** $W_t$ is the wealth of a gambler who starts with one unit and, at each sample, bets a fraction of it that exceedances are more frequent than $p_0$. A referenced exceedance pays $1/\pi_t$; every sample costs $p_0$. If the calibration is fit for purpose, the bet loses money on average and the wealth cannot grow large except by luck, and Ville's inequality bounds that luck at $\alpha$. If exceedances become more frequent than $p_0$, the wealth grows exponentially, at a rate set by the excess rate and the number of references, and crosses $1/\alpha$.

**Betting fraction.** We use the approximate growth-rate-adaptive rule aGRAPA [@waudbysmith2024betting]: $\kappa_t=\mathrm{clip}\{(\hat\mu_{t-1}-p_0)/(\hat\sigma^2_{t-1}+(\hat\mu_{t-1}-p_0)^2),\,0,\,c/p_0\}$. Here $\hat\mu$ and $\hat\sigma^2$ are exponentially discounted means and variances of past $Z$ (per-sample discount $\gamma^{b}$, i.e. a memory of about $1/(1-\gamma)$ reference analyses), and $c=0.5$ keeps wealth away from zero. Discounting lets the bet react to a change that occurs after a long in-control period. The discounted moments use only past data, so they remain predictable and validity is unaffected. The discount $\gamma={{gamma}}$ was selected in a synthetic design study (Section 3.6).

**Betting on referenced samples only.** With uniform sampling ($\pi_t=b$) the referenced samples are a random subsequence of the stream, so a referenced sample exceeds the limit with the same conditional probability as any sample. The bet can then be placed only when a reference is taken: $W_t=\prod_{s\le t:\,S_s=1}\{1+\kappa_s(E_s-p_0)\}$ with predictable $\kappa_s\in[0,1/p_0]$. This is again a test supermartingale, and the same discounted aGRAPA rule (discount $\gamma$ per reference) sets $\kappa_s$. It is not valid for diagnostic-guided sampling, because the referenced samples are then deliberately atypical. This variant (AV-U-lab) was added during internal review, motivated by Section 2.5, and is reported as exploratory.

**Doubly robust variant.** Replacing $Z_t$ with $g_t+S_t(E_t-g_t)/\pi_t$, where $g_t$ is a predicted exceedance probability [@robins1994], keeps the conditional mean, as in prediction-powered inference [@angelopoulos2023ppi]. The increment can now be negative, down to $-(1/\pi_{\min}-1)$, so the admissible bet shrinks to $\kappa\le 1/(1/\pi_{\min}-1+p_0)$. We pre-registered the prediction that this restriction outweighs the variance reduction (H4).

## 2.3 Allocation of reference analyses with PLS diagnostics

For a fixed budget $b$ (expected fraction of samples referenced), the variance of the IPW increment, $\mathrm E[E_t/\pi_t]-p_t^2$, is minimised by $\pi_t\propto\sqrt{\Pr(E_t=1\mid x_t)}$ (a Neyman-type allocation). We estimate $\Pr(E_t=1\mid x_t)$ with an exceedance proxy $g_t$. The proxy is a logistic regression of out-of-group calibration exceedances on $\log T^2$, $\log Q$, the log standard deviation of predictions across 10 group-bootstrap PLS models ("bagged spread", a sample-specific uncertainty in the spirit of [@faber2003sep]), and $\hat y$. It is fitted only on calibration-domain data. The sampling probability is $\pi_t=\mathrm{clip}(b\,c_t\sqrt{g_t}/m_t,\ \pi_{\min},\ 1)$. Here $m_t$ is the running mean of $\sqrt{g}$, $\pi_{\min}=b/4$, and $c_t=\mathrm{clip}\{(bt-n_t+bw)/(bw),0,2\}$ is a spend controller that keeps the number of references $n_t$ close to $bt$ ($w=50$). Uniform sampling ($\pi_t=b$) is the special case without diagnostics. Fig. 1 summarises the workflow.

## 2.4 Detector mode and several properties

When a change is expected only after a long in-control period, the test process can accumulate a deficit. The e-CUSUM recursion $M_t=\{1+\kappa_t(Z_t-p_0)\}\max(M_{t-1},1)$, with alarm at $M_t\ge 1/\alpha$, restarts implicitly and guarantees an average run length to false alarm of at least $1/\alpha$ [@shin2024edetectors; @lorden1971]. It does not bound the probability of ever alarming. For $K$ properties predicted from the same spectrum (e.g. moisture, oil, protein and starch), one e-process per property with alarm at $K/\alpha$ controls the family-wise false-alarm probability. A shared sampling rule driven by $\max_k g_{k,t}$ provides one reference analysis for all properties.

## 2.5 How many reference analyses are needed?

Suppose that after a change the exceedance probability is $p_1>p_0$. Each reference analysis then carries on average $\mathrm{KL}(p_1\Vert p_0)=p_1\ln(p_1/p_0)+(1-p_1)\ln[(1-p_1)/(1-p_0)]$ nats of evidence against $H_0$. By Wald's argument, no monitor with false-alarm probability at most $\alpha$ can alarm, on average, after fewer than about $\ln(1/\alpha)/\mathrm{KL}(p_1\Vert p_0)$ reference analyses [@lorden1971]. The IPW increment of Section 2.2 uses only $S_tE_t$ and does not distinguish "not referenced" from "referenced and within the limit". For a small budget its best possible growth rate per reference is $p_1\ln(p_1/p_0)-p_1+p_0$, which is smaller (derivation in the Supplementary material). For $p_0$ = 0.10, $\alpha$ = 0.05 and $p_1$ = 0.30 the two bounds are {{plb_any_30}} and {{plb_ipw_30}} reference analyses. Dividing by $b$ gives the number of samples. The bounds are first-order approximations. Section 4.6 measures how far practical monitors are from them, which gives a planning rule.

# 3. Materials and methods

## 3.1 Data sets

All data are public (Table 1; full details and checksums in the Supplementary material). Soil spectra came from the Open Soil Spectral Library (OSSL) v1.3 [@safanelli2025ossl], which harmonises the USDA NRCS Kellogg Soil Survey Laboratory (KSSL) library with other libraries [@viscarra2016global; @orgiazzi2018lucas; @safanelli2023interlab]. We modelled soil organic carbon (SOC), clay and pH from vis-NIR (400–2,496 nm) or MIR (600–4,000 cm⁻¹) spectra. Calibrations were built on KSSL and transferred to later KSSL years (S01), KSSL contact-probe scans (S02), LUCAS (S03, S07), ICRAF-ISRIC (S04, S09), BESB (S05), Geocradle (S06), NEON soils scanned at a different laboratory (S08), AfSIS-1 (S10, S11) and CAF (S12). Pharmaceutical tablets from the IDRC 2002 shootout [@idrc2002shootout] provided an instrument-transfer unit for the active-ingredient assay (S13; instrument 1 to 2). The corn data set [@corn_cargill] provided two instrument-transfer scenarios (m5 to mp6, S14; m5 to mp5, S15) for four properties each. This gives {{n_units}} monitoring units in total. A mango dry-matter data set was planned but its repository blocked automated download, and it was excluded.

## 3.2 Calibration models, acceptance limits and leakage control

Spectra were resampled to a common grid, quality-controlled, SNV-transformed [@barnes1989snv] and differentiated with a Savitzky–Golay first derivative (window 11, order 2) [@savitzky1964; @rinnan2009preproc]. PLS regression [@wold2001pls] with {{nlv_min}}–{{nlv_max}} latent variables was fitted, with the number chosen by grouped five-fold cross-validation and the one-standard-error rule [@stone1974cv]. SOC was modelled on the log(1+y) scale. KSSL data were split by site into calibration, validation and in-domain pools (60/15/25 % of sites; {{ncal_ossl_min}}–{{ncal_ossl_max}} calibration spectra). The acceptance limit $\lambda$ was the 95th percentile of absolute validation errors, so that $p_0=0.10$ allows twice the validation exceedance rate. The exceedance proxy was fitted on out-of-group calibration predictions. No target-domain data entered the model, $\lambda$ or the proxy. A leakage audit confirmed four things. The splits reproduce the stored pools exactly. No site is shared between pools ({{leak_overlap_total}} overlaps). No target spectrum is a near-duplicate of a calibration spectrum with the same reference value ({{leak_neardup_total}} cases). And the tablet and corn targets are the same physical samples measured on another instrument, which is the intended transfer design. In-domain exceedance rates were {{rate_in_min}}–{{rate_in_max}}. Target rates ranged from {{rate_S11}} to 1.000 (Table 1). Units with a target rate $\le p_0$ (S01, S11) are benign: the calibration remains fit for purpose although the spectra have changed.

## 3.3 Deployment streams

Each stream contained 500 in-domain samples followed by 1,500 target samples, drawn without replacement where the pool allowed. The budget was $b=0.05$, about 100 reference analyses per stream. All monitors saw the same samples and the same sampling uniforms (common random numbers), with $R$ = {{R_main}} streams per unit for change experiments and {{R_val}} for validity experiments.

## 3.4 Compared monitors

All label-based monitors used the same reference indicators $E_t$ at the same budget, with uniform sampling.

- **B1** is a periodic exact binomial test of each batch of 20 references at level $\alpha$, without multiplicity correction.
- **B2** is B1 with a Bonferroni correction for the five looks expected in 2,000 samples.
- **B3** is a Shewhart p-chart (3σ) on the same batches. With 20 references per batch, B2 and B3 have the same critical count (7) and therefore identical results.
- **B4** is a Bernoulli CUSUM [@reynolds1999] designed for an increase from $p_0$ to $2p_0$. Its threshold was calibrated by Monte-Carlo simulation (20,000 runs) for a false-alarm probability $\alpha$ at $p=p_0$ over the known stream length (an oracle horizon).
- **B4-50k** is the same chart calibrated for 50,000 samples. Its horizon matches the length over which the e-process is checked in the long-horizon experiment, without the e-process's horizon-free guarantee.
- **B5** is an EWMA chart ($\lambda_{\mathrm{EWMA}}=0.1$) [@roberts1959] calibrated like B4.
- **B6** is a label-free Bernoulli CUSUM on the flag "Q or T² above its validation 95th percentile" for every sample.
- **B7** is a label-free conformal test martingale on Q [@vovk2021retrain; @vovk2022alrw].

The proposed monitors were AV-A (adaptive sampling) and AV-U (uniform sampling), both in test mode at $\alpha=0.05$. Three monitors were added at the review stage (deviations D10–D11):

- **B8** is an ISO 12099-type bias chart [@iso12099]: a two-sided tabular CUSUM ($k$ = 0.5) on reference-minus-prediction differences, standardised with the validation mean and standard deviation. Its threshold was calibrated by bootstrap resampling of validation differences for the known stream length, like B4. It tests for a change in mean error, not for the total-error requirement.
- **B9** is risk tracking after Podkopaev and Ramdas [@podkopaev2022tracking]. It computes a time-uniform conjugate-mixture empirical-Bernstein lower confidence sequence [@howard2021cs] for the exceedance rate from the referenced samples. It alarms when the running maximum of the lower bound exceeds $p_0$. The source-risk bound plus tolerance of the original method is replaced by the fixed limit $p_0$, so the whole $\alpha$ goes to the target bound.
- **AV-U-lab** is the referenced-subsequence e-process of Section 2.2.

## 3.5 Experiments, metrics and statistics

The pre-registered experiments are listed below.

- **Exp-M (main comparison).** All units, $b=0.05$.
- **Exp-V (validity).** In-domain streams of 2,000 samples at the exact boundary $p=p_0$, with $\lambda$ reset to the in-domain $(1-p_0)$ quantile. A non-stationary variant cycles blocks of 250 samples drawn from proxy terciles, each with a rate $\le p_0$.
- **Exp-H (long horizon).** 20,000-sample boundary streams for {{lh_units}} units.
- **Exp-B (budget).** $b\in\{0.02,0.05,0.10,0.20\}$.
- **Exp-A (ablation).** Fifteen variants at $b=0.10$ on the units used for proxy development.
- **Exp-R (robustness).** $\alpha\in\{0.01,0.05,0.10\}$; acceptance limits at the 90th, 95th and 99th percentiles with $p_0=0.20$, 0.10 and 0.02; a gradient-boosting calibration instead of PLS; four-property monitoring; and a 5,000-sample in-control period for detector mode.
- **Exp-C (compute)** and **Exp-E (error analysis).**

Four review-stage experiments were added after all pre-registered results had been seen. They are exploratory and use the same streams and sampling draws as the corresponding pre-registered experiments.

- **Exp-X1.** The main design with the pre-registered discount (γ = 0.98), AV-U-lab, B8 and B9.
- **Exp-X2.** Validity of AV-U-lab and B9 at the boundary over 2,000 and 20,000 samples, and B8 (designed for 2,000 samples) over 20,000 in-domain samples.
- **Exp-X3.** Real chronological order. For the {{xt_units}} KSSL vis-NIR in-domain pools (scans {{xt_first}} to {{xt_last}}) and the S01 target pool, each of 200 streams was a window of 2,000 consecutive scans in scan-date order, with a random start and random order within a day. The comparison was random order of the same pool. The pre-registered $\lambda$ was used, so the streams are in control on average.
- **Exp-X4.** Planning: Bernoulli streams with $p_1\in\{0.15,0.2,0.3,0.5,0.8\}$ and $b\in\{0.02,0.05,0.10\}$ (1,000 streams each), compared with the bounds of Section 2.5.

Metrics were the following:

- the false-alarm rate (before the change, or at any time under a null), with a Clopper–Pearson 95 % interval [@clopper1934];
- the power to alarm within 1,500 post-change samples;
- the restricted mean delay (RMD), capped at 1,500 and computed on streams without a pre-change false alarm;
- the number of reference analyses after the change until the alarm.

The primary comparison set AV-A against each baseline. The unit of analysis was the harmful unit. The statistic was the per-unit RMD, tested with a two-sided Wilcoxon signed-rank test [@wilcoxon1945] with Holm correction across baselines [@holm1979]. Effect sizes were the matched-pairs rank-biserial correlation [@kerby2014] and the Hodges–Lehmann median difference [@hodges1963] with a bootstrap 95 % interval [@efron1979bootstrap; @demsar2006]. Within units we used paired bootstrap intervals (10,000 resamples) of RMD differences. Zero differences were dropped from the Wilcoxon test (Wilcoxon's convention). Holm correction was applied within each family of comparisons: the primary family (AV-A against nine monitors at $b$ = 0.05) and, separately, each secondary family (budget level, limit quantile, ablation, detector mode). Secondary analyses are reported as supporting evidence. Review-stage analyses formed their own Holm families. Two sensitivity analyses repeated the primary comparison: one without the near-boundary units ($p_1 < 0.15$), and one restricted to units whose target pool did not need resampling with replacement (≥ 1,500 samples).

## 3.6 Pre-registration, deviations and software

The design, hypotheses (H1–H4) and analysis plan were committed to a version-controlled repository before any monitoring result was computed. All seeds derive from a single master seed fixed in advance, and no seed was selected after seeing results. Fourteen deviations are documented with their timing; the main ones are listed here.

- (D1) A symmetric spend controller replaced an asymmetric one that under-spent the budget in a synthetic check.
- (D4) The discount was changed from the pre-registered 0.98 to 0.90 after a synthetic design study on Bernoulli streams. Mean RMD over five post-change rates: test-mode aGRAPA {{ds_test_agrapa_disc_0.9}} for γ = 0.90 versus {{ds_test_agrapa_disc_0.98}} for 0.98, {{ds_test_mixture}} for a mixture bet and {{ds_test_agrapa_cum}} for an undiscounted bet, all with null false-alarm rates ≤ {{ds_null_fa_max}}. This change was made after a smoke test on one real unit had been seen, so γ = 0.98 is reported as an ablation.
- (D5, D9) Horizon-specific CUSUM/EWMA variants were added.
- (D7) The proxy fallback was smoothed after a degenerate case.
- (D10–D14) Review-stage baselines, the AV-U-lab variant, the pre-registered discount on all units, real chronological order and a pool-size sensitivity analysis were added after all pre-registered results had been seen. They are labelled as exploratory throughout.

All code (Python 3.13; NumPy, SciPy, scikit-learn, pandas, Matplotlib) runs on a CPU and reproduces every table and figure with one command. The monitoring experiments took about {{runtime_min}} min on four CPU cores, excluding model fitting. Every number in this paper is read from machine-generated result files.

# 4. Results and discussion

## 4.1 False-alarm control over unbounded deployments (H1)

At the exact boundary of $H_0$ (Fig. 2a), the pooled false-alarm rate over 2,000 samples ({{v_streams}} streams) was {{v_AV_A}} % for AV-A (95 % CI {{v_AV_A_ci}} %) and {{v_AV_U}} % for AV-U. The maximum over units was {{vmax_AV_A}} %. In the non-stationary null it was {{vns_AV_A}} %. The uncorrected periodic test B1 alarmed in {{v_B1_binom}} % of in-control streams (maximum {{vmax_B1_binom}} %), which confirms H1 for B1. The oracle-horizon charts B4 and B5 were calibrated to exactly $\alpha$ and reached {{v_B4_cusum}} % and {{v_B5_ewma}} % (unit maxima {{vmax_B4_cusum}} % and {{vmax_B5_ewma}} %, Monte-Carlo and pool variation). B2/B3 reached {{v_B3_pchart}} %. Before the change point in Exp-M, no AV monitor alarmed in any unit (maximum rate {{fa_pre_AV_max}}). This is expected, because the in-domain exceedance rates ({{rate_in_min}}–{{rate_in_max}}) lie well inside $H_0$; the validity experiments therefore use the boundary $p = p_0$.

The decisive difference appears in long deployments (Fig. 2b). After 20,000 in-control samples, AV-A had alarmed in {{lh_AV_A_20000}} % of streams (CI {{lh_AV_A_20000_ci}} %, {{lh_streams}} streams, {{lh_units}} units) and AV-U in {{lh_AV_U_20000}} %. A Bernoulli CUSUM designed for 2,000 samples, the study horizon, reached {{lh_B4_cusum_2k_20000}} % (CI {{lh_B4_cusum_2k_20000_ci}} %). The corresponding EWMA reached {{lh_B5_ewma_2k_20000}} %, the p-chart {{lh_B3_pchart_20000}} % and the periodic test {{lh_B1_binom_20000}} %. In a synthetic study the same pattern continued to 50,000 samples. The 2,000-design CUSUM reached {{hs_CUSUMT_design2000_50000.0}} % and the 10,000-design CUSUM {{hs_CUSUMT_design10000_50000.0}} %, against {{hs_AV_U_test_horizon_free_50000.0}} % for AV-U. Charts can be recalibrated for a longer horizon, as B4-50k shows ({{lh_B4_cusum_50k_20000}} % at 20,000). That requires knowing the deployment length in advance and, as shown next, costs detection speed comparable to that of the e-process. At 20,000 samples, {{lh_AV_A_units_above}} of {{lh_units}} units had a point estimate above α for AV-A ({{lh_AV_A_unitmax}} %, {{lh_AV_A_unitmax_k}} of 200 streams), and {{lh_AV_U_units_above}} for AV-U ({{lh_AV_U_unitmax}} %). This is compatible with sampling variation around a guarantee that holds exactly, and the pooled rate was well below α.

The label-free monitors behaved differently. Under in-domain conditions, with no change at all, B6 alarmed within 2,000 samples in {{lh_B6_QT2_cusum_2000}} % and B7 in {{lh_B7_CTM_2000}} % of streams, and in {{lh_B6_QT2_cusum_20000}} % and {{lh_B7_CTM_20000}} % within 20,000. These alarms concentrated in particular units. For the tablets (S13), the test tablets on the calibration instrument already exceeded the validation Q/T² limits, and B6 alarmed before the change in every stream (rate {{fa_pre_B6_S13}}). The cause is that spectral monitors calibrated on a validation set detect any departure from it, including the ordinary heterogeneity of a later batch.

## 4.2 Detection of harmful transfer

Fig. 3 and Table 2 show the delays for the {{n_harm}} harmful units. For large failures (target exceedance rate ≥ 0.5), AV-A had an RMD of {{large_rmd_min}}–{{large_rmd_max}} samples, a median of {{large_refs_min}}–{{large_refs_max}} reference analyses after the change. For moderate failures (rates {{mod_rate_min}}–{{mod_rate_max}}), its power ranged from {{mod_pw_min}} to {{mod_pw_max}}. Failures within a few percentage points of $p_0$ ({{nb_units}}, rates {{rate_S02}}–{{rate_S13}}) were essentially undetectable within 1,500 samples at $b$ = 0.05 by every valid label-based monitor (AV-A power ≤ {{nb_pw_max}}). This limit is inherent: a fixed-sample test needs about {{n_fixed_012}} reference analyses to distinguish a rate of 0.12 from 0.10 with 80 % power.

In the pre-registered comparison (Table 2), AV-A had a shorter RMD than the 50,000-design CUSUM in {{t_B4_cusum_50k_better}} units, a longer one in {{t_B4_cusum_50k_worse}}, and tied in {{t_B4_cusum_50k_ties}}. The Hodges–Lehmann difference was {{t_B4_cusum_50k_hl}} samples (95 % CI {{t_B4_cusum_50k_ci}}; Holm-adjusted p {{t_B4_cusum_50k_p}}; rank-biserial {{t_B4_cusum_50k_rb}}). Within units, the paired bootstrap showed AV-A significantly faster in {{ws_B4_cusum_50k_faster}} and slower in none. Excluding the near-boundary units, where every valid monitor saturates, gave the same conclusion ({{sens_B4_cusum_50k_better}} of {{sens_B4_cusum_50k_n}} units faster; HL {{sens_B4_cusum_50k_hl}} samples, CI {{sens_B4_cusum_50k_ci}}; Holm p {{sens_B4_cusum_50k_p}}). This advantage depends on the discount. With the originally registered γ = 0.98 (AV-A-g98, Exp-X1), AV-A was faster than B4-50k in {{g98_B4_cusum_50k_better}} units and slower in {{g98_B4_cusum_50k_worse}} (HL {{g98_B4_cusum_50k_hl}} samples, CI {{g98_B4_cusum_50k_ci}}; Holm p {{g98_B4_cusum_50k_p}}; Table 4). The value 0.90 was chosen on synthetic data before the real-data runs, but after the pre-registration (D4). We therefore regard the advantage of AV-A over long-horizon charts as dependent on tuning. Validity does not depend on the discount. Restricting the analysis to the {{big_n}} harmful units whose target pools were large enough to avoid resampling gave the same direction ({{big_B4_cusum_50k_better}} faster, {{big_B4_cusum_50k_worse}} slower) without significance (Holm p {{big_B4_cusum_50k_p}}). Charts calibrated to the known 2,000-sample horizon were faster in every unit: the difference was {{t_B4_cusum_hl}} samples for B4 (CI {{t_B4_cusum_ci}}) and {{t_B5_ewma_hl}} for B5 (CI {{t_B5_ewma_ci}}). Their mean RMD was {{rmd_B4_cusum}} and {{rmd_B5_ewma}} samples, against {{rmd_AV_A}} for AV-A. This is the price of validity at every horizon. The synthetic study gives the same picture. For a post-change rate of 0.3, the mean delays were {{hsd_CUSUMT_design2000_0.3}} (CUSUM, 2,000 design), {{hsd_CUSUMT_design10000_0.3}} (10,000), {{hsd_CUSUMT_design50000_0.3}} (50,000) and {{hsd_AV_U_test_gamma0.9_0.3}} samples (AV-U). The e-process therefore behaves like a CUSUM tuned for a horizon between 10,000 and 50,000 samples, without needing to know that horizon. The differences from B1 ({{t_B1_binom_hl}} samples, Holm p {{t_B1_binom_p}}) and B2/B3 ({{t_B3_pchart_hl}}, p {{t_B3_pchart_p}}) were not significant. B1 is not a valid comparator in any case, because of its false alarms. The label-free monitors were fastest in harmful units (median RMD {{rmd_B6_harm_median}} and {{rmd_B7_harm_median}} samples) because most transfer scenarios also change the spectra. Their speed came with the non-specificity shown next.

## 4.3 Specificity: benign shifts (H3)

In S11 (KSSL-MIR to AfSIS-1, pH) the spectra changed but the exceedance rate fell to {{rate_S11}}, so the calibration remained fit for purpose. Both label-free monitors alarmed in every stream ({{sp_S11_B6_QT2_cusum}} and {{sp_S11_B7_CTM}}), whereas AV-A and AV-U never alarmed (Fig. 4). In S01 (later KSSL years, rate {{rate_S01}}), B6 and B7 alarmed in {{sp_S01_B6_QT2_cusum}} and {{sp_S01_B7_CTM}} of streams, most of them before the change point. The two near-boundary units S02 and S03 behaved the same way: they were flagged in every stream by B6 and B7 and in {{pw_S02_B4_cusum}}–{{pw_S03_B4_cusum}} of streams by the oracle CUSUM. These results support H3. They also show why spectral monitors and the reference-based test answer different questions. A spectral alarm says "this population is new". An AV-OPV alarm says "the total-error requirement is violated" with a stated error probability. A practical OPV scheme can use both: spectral alarms trigger investigation, while decisions about the fitness of the calibration (recalibration, transfer correction [@wang1991pds; @nikzad2018dipls], or release) rest on the e-process.

## 4.4 When does diagnostic-guided sampling help? (H2)

H2 predicted that AV-A would be faster than AV-U where the diagnostics respond to the shift. At the pre-registered budget of 5 % this was not supported. AV-A was faster in {{t_AV_U_better}} units and slower in {{t_AV_U_worse}} (HL {{t_AV_U_hl}} samples, CI {{t_AV_U_ci}}, Holm p {{t_AV_U_p}}). Within units, it was significantly faster in {{ws_AV_U_faster}} and slower in {{ws_AV_U_slower}}. The effect depended on budget and limit (Fig. 5). At $b$ = 0.10 and 0.20 AV-A was faster in {{bt10_AV_U_better}}/{{bt10_AV_U_n}} units (Holm p {{bt10_AV_U_p}} and {{bt20_AV_U_p}}). At $b$ = 0.02 it was slower in {{bt2_AV_U_worse}} units (p {{bt2_AV_U_p}}), because with $\pi_{\min}$ = 0.005 the IPW increments become large and the clipped bet grows slowly. With stricter limits the gain grew. The median delay ratio AV-A/AV-U was {{lq90_ratio_med}}, {{lq95_ratio_med}} and {{lq99_ratio_med}} for limits at the 90th, 95th and 99th percentiles. At the 99th percentile ($p_0$ = 0.02) AV-A was faster in all {{lq99_AV_U_n}} harmful units (HL {{lq99_AV_U_hl}} samples, CI {{lq99_AV_U_ci}}, p {{lq99_AV_U_p}}).

The error analysis (Fig. 6, Exp-E) explains these patterns. The value of the allocation is set by how well the proxy separates exceeding from non-exceeding target samples. Proxy AUCs on the target domains ranged from {{auc_min}} to {{auc_max}}. Offline variance ratios of the adaptive to the uniform IPW estimator ranged from {{vr_min}} to {{vr_max}}, far above the ratios {{vro_min}}–{{vro_max}} that an oracle proxy would reach. In clay transfers between soil libraries (S04, S05, S09, S10, S12), a large part of the failure was a systematic bias. Mean errors reached {{bias_S04}}λ (S04) and {{bias_S10}}λ (S10), and removing the mean bias removed {{biasshare_S04}} % and {{biasshare_S10}} % of the exceedances. A different reference laboratory or a different clay method shifts all predictions without making the affected spectra atypical, so T², Q and ensemble spread cannot locate the failing samples (AUC {{auc_clay_min}}–{{auc_clay_max}}). In contrast, when failures concentrate in unusual samples (SOC transfers, S01–S03 and S08, AUC {{auc_soc_min}}–{{auc_soc_max}}), the proxy is informative. Strict limits also make exceedances tail events that the diagnostics flag. The per-unit variance ratio did not predict the observed gain at $b$ = 0.05 (Spearman ρ = {{rho_vr}}, p {{rho_vr_p}}, n = {{rho_vr_n}}). In the most informative case, S08 (VR {{vr_S08}}), the shift was too small for any method: the predicted delay was {{pdu_S08}} samples with uniform and {{pda_S08}} with adaptive sampling, against a window of 1,500. Diagnostic-guided sampling is therefore a cheap, validity-preserving option. It pays off when failures are tail events concentrated in atypical samples, and it should not be expected to accelerate detection of laboratory bias.

## 4.5 Ablation and robustness

Across the {{ab_n_units}} ablation units at $b$ = 0.10 (Table 3), the full AV-A had a mean RMD of {{ab_AV_A}} samples, against {{ab_AV_U}} for uniform sampling and {{ab_AV_A_gRandom}} for a random proxy. The random proxy removes the gain, so the gain comes from proxy information rather than from the sampling mechanics. Single-diagnostic proxies (T², Q or spread) gave {{ab_AV_A_gT2}}, {{ab_AV_A_gQ}} and {{ab_AV_A_gSpread}}. The doubly robust estimator was much slower ({{ab_AV_A_DR}}), as predicted (H4): the negative increments force small bets. An undiscounted bet ({{ab_AV_A_cum}}), a mixture bet ({{ab_AV_A_mix}}) and the slower discount 0.98 ({{ab_AV_A_g98}}) were also slower. A hedge over five discounts ({{ab_AV_A_hedge}}) and the $\pi_{\min}$ settings ({{ab_AV_A_pimin8}}–{{ab_AV_A_pimin2}}) had little effect. With only {{ab_n_units}} units none of these differences survived Holm correction (smallest unadjusted p {{abt_AV_U_praw}}, AV-A faster in {{abt_AV_U_better}} of {{ab_n_units}} units against AV-U and DR). They are therefore reported as directional.

Smaller $\alpha$ lengthened all delays in a similar proportion: AV-A mean RMD {{al1_AV_A}}, {{al5_AV_A}} and {{al10_AV_A}} for α = 0.01, 0.05 and 0.10, against {{al1_B4_cusum_50k}}, {{al5_B4_cusum_50k}} and {{al10_B4_cusum_50k}} for B4-50k. With a gradient-boosting calibration, the ordering of methods was unchanged (S04: AV-A {{hgb_S04_AV_A}}, AV-U {{hgb_S04_AV_U}}, B4 {{hgb_S04_B4_cusum}}, B4-50k {{hgb_S04_B4_cusum_50k}}), with no pre-change false alarms. For the four corn properties monitored jointly, the family-wise false-alarm rate at the boundary was {{mp_S14_fwer}} % and {{mp_S15_fwer}} % with the $K/\alpha$ threshold. All instrument transfers were detected (median delay {{mp_S14_delay}} and {{mp_S15_delay}} samples). After a 5,000-sample in-control period, detector mode shortened the AV-A delay in {{lpt_AV_A_better}} of {{lpt_AV_A_n}} harmful units (HL {{lpt_AV_A_hl}} samples, Holm p {{lpt_AV_A_p}}). It also beat B4-50k in {{lpt_B4_cusum_50k_better}} of {{lpt_B4_cusum_50k_n}}. Detector mode guarantees an average run length rather than a probability of ever alarming, so it suits continuous process monitoring. Test mode suits verification statements.

The monitor is computationally trivial. It required {{us_AVA}} µs per sample and stores {{state_AVA}} numbers, compared with {{us_pls}} µs for the PLS prediction, diagnostics and bagged spread.

## 4.6 Review-stage analyses: bias charts, risk tracking, real time order and planning

**Referenced-subsequence bet.** AV-U-lab was faster than AV-U in {{xl_AV_U_better}} of {{n_harm}} harmful units and slower in none (HL {{xl_AV_U_hl}} samples, CI {{xl_AV_U_ci}}). It was faster than B4-50k in {{xl_B4_cusum_50k_better}} of {{n_harm}} (HL {{xl_B4_cusum_50k_hl}}, CI {{xl_B4_cusum_50k_ci}}; Holm p {{xl_B4_cusum_50k_p}}; Table 4). With the pre-registered discount 0.98 it was still faster than B4-50k in {{xlg_B4_cusum_50k_better}} units and slower in none (HL {{xlg_B4_cusum_50k_hl}}, CI {{xlg_B4_cusum_50k_ci}}). It remained slower than the oracle-horizon CUSUM (HL {{xl_B4_cusum_hl}} samples). Its boundary false-alarm rate was {{xv_iid_boundary_AV_U_lab_2000}} % over 2,000 samples and {{xv_boundary_T20000_AV_U_lab_20000}} % over 20,000 samples (largest unit {{xv_boundary_T20000_AV_U_lab_20000_max}} %).

**Risk tracking (B9).** The confidence-sequence monitor was valid (boundary false-alarm rate {{xv_iid_boundary_B9_PR_CMEB_2000}} %; {{xv_boundary_T20000_B9_PR_CMEB_20000}} % over 20,000 samples) but conservative. AV-A was faster in {{xa_B9_PR_CMEB_better}} units and slower in none (HL {{xa_B9_PR_CMEB_hl}} samples, CI {{xa_B9_PR_CMEB_ci}}), and AV-U-lab in {{xl_B9_PR_CMEB_better}} of {{n_harm}}. A confidence sequence must bound the rate at every level, whereas the betting test only has to reject one value, $p_0$.

**Bias chart (B8).** The bias CUSUM was the fastest label-based monitor in harmful units (mean RMD {{xrmd_B8_bias_cusum}} samples, faster than AV-A in all {{n_harm}}). This agrees with the error analysis: most failures in this benchmark were bias-driven, and a chart of continuous differences uses more information than exceedance indicators. But it answers a different question. Its alarm probability was {{xsp_S11_B8_bias_cusum}} in the benign unit S11 and {{xsp_S01_B8_bias_cusum}} in S01, where the calibration remained fit for purpose. A small bias inside a generous limit is not a failure of the total-error requirement. Designed for 2,000 samples, it alarmed in {{xv_indomain_T20000_B8_bias_cusum_2k_20000}} % of 20,000-sample in-domain streams, and already in {{xv_indomain_T20000_B8_bias_cusum_2k_2000}} % within 2,000 samples. The latter exceeds α because the in-domain error distribution differs slightly from the validation distribution used to calibrate the chart. The total-error test tolerates such differences.

**Real chronological order (Exp-X3, Fig. 7b).** Exceedances were clustered in time: the largest exceedance rate in any 200 consecutive in-domain scans was {{xt_roll_min}}–{{xt_roll_max}} %, against an average of {{xt_rate_min}}–{{xt_rate_max}} %. It reached {{xt_tgt_roll}} % in the S01 target pool, because samples from the same site are scanned together. Such episodes violate $H_0$ locally, so an alarm during them is not strictly a false alarm. In practice they are what an analyst would call in-control operation. AV-A alarmed in {{xt_chronological_AV_A}} % of chronological windows (largest unit {{xt_chronological_AV_A_max}} %), AV-U-lab in {{xt_chronological_AV_U_lab}} % and B9 in {{xt_chronological_B9_PR_CMEB}} %. The oracle-horizon CUSUM alarmed in {{xt_chronological_B4_cusum}} % (largest unit {{xt_chronological_B4_cusum_max}} %), against {{xt_random_B4_cusum}} % in random order. The label-free monitors were the most affected: the Q/T² CUSUM alarmed in {{xt_chronological_B6_QT2_cusum}} % of chronological windows ({{xt_random_B6_QT2_cusum}} % in random order) and the conformal martingale in {{xt_chronological_B7_CTM}} % ({{xt_random_B7_CTM}} %). Spectra drift with scanning sessions even when predictions do not, so in real time order label-free monitors are of little use as evidence of calibration failure.

**Planning (Exp-X4, Fig. 7a).** For $p_1$ between 0.2 and 0.8, AV-U-lab needed {{plinv_AV_U_lab_min}}–{{plinv_AV_U_lab_max}} times the reference analyses of the lower bound of Section 2.5, AV-U {{plinv_AV_U_min}}–{{plinv_AV_U_max}} times and B9 {{plinv_B9_PR_CMEB_min}}–{{plinv_B9_PR_CMEB_max}} times. The budget had almost no effect on the number of references, only on the number of samples. For $p_1$ = 0.3 at $b$ = 0.05, AV-U-lab needed {{pl_5_30_AV_U_lab}} references on average, AV-U {{pl_5_30_AV_U}} and B9 {{pl_5_30_B9_PR_CMEB}}. A practical planning rule is therefore: expect about two to four times $\ln(1/\alpha)/\mathrm{KL}(p_1\Vert p_0)$ reference analyses after a change to rate $p_1$, and divide by $b$ to get samples.

## 4.7 Practical recommendations

The following steps implement OPV with AV-OPV.

1. State the fitness-for-purpose requirement as $(\lambda, p_0)$. Ideally $\lambda$ comes from the analytical target profile. Otherwise use, for example, the 95th percentile of validation errors with $p_0$ = 0.10. Because $E_t$ compares the prediction with a reference result, $\lambda$ must allow for the uncertainty of the reference method as well as of the calibration. Choose $\alpha$, and choose a reference budget from the delay–budget curve (Fig. 5b).
2. Plan the budget with the rule of Section 4.6 for the smallest failure rate $p_1$ that matters. Draw reference samples with known probabilities. With uniform sampling, bet on the referenced samples only (AV-U-lab). Use sampling proportional to $\sqrt{g}$ only when failures are expected to be tail events, such as under strict limits.
3. Update the e-process with each reference result and report $W_t$. The anytime-valid p-value $1/\max_{s\le t}W_s$ can be quoted in verification reports. Record the sampling probability and the random draw for every sample, so that an auditor can verify the guarantee.
4. Treat spectral Q/T² alarms as triggers for investigation, not as evidence of failure. In real time order they occurred in most in-control windows.
5. With several properties, use the $K/\alpha$ threshold and a shared sampling rule.

The monitor can run indefinitely without recalibration of its threshold. After an alarm and corrective action (recalibration, standardisation, or a corrected reference method), a new monitoring period starts with $W_0=1$. Because the e-process is insensitive to the bias-versus-dispersion distinction, a simple chart of the mean difference between reference and prediction (bias check [@iso12099]) remains a useful complement for diagnosing *why* an alarm occurred. It is the faster detector when bias is the expected failure mode and when any bias is unacceptable. It should not decide fitness for purpose on its own, because it also flags biases that the acceptance limit tolerates.

## 4.8 Limitations

- Bias-driven failures. Moderate failures within a few percentage points of $p_0$ need many reference analyses with any valid method, and diagnostic-guided sampling does not help with bias-driven failures.
- Simulated deployments. Most deployments were simulated by resampling real pools. Real scan-date order was available only for KSSL vis-NIR (Exp-X3), and overlapping windows of one pool are not independent replicates. The long-horizon null used sampling with replacement from finite pools.
- Small pools. For corn, the in-domain pool coincides with the validation set (80 samples only). The small target pools ({{ntgt_S14_oil}} corn samples; {{ntgt_S08}} for S08; {{ntgt_S13}} tablets) were resampled with replacement, so post-change streams repeat the same samples.
- Tuning. The discount γ was tuned on synthetic data after one real smoke test (D4). With the registered value, the advantage of AV-A over the long-horizon CUSUM was not significant. AV-U-lab was designed after the pre-registered results had been seen. Although it was derived from theory and not tuned on real data, its advantage needs prospective confirmation.
- Horizon-specific baselines. Charts can be recalibrated to long horizons, and we compared against such a chart (B4-50k). Charts with more refined design (other shift sizes than $2p_0$, adaptive CUSUM or charts using diagnostic-weighted sampling) may perform better. All baselines used uniform sampling. The bias chart (B8) and risk tracking (B9) were implemented by us from the published descriptions.
- Ablation size. The ablation used seven units, too few for corrected significance.

# 5. Conclusions

Anytime-valid betting e-processes turn the ongoing performance verification of multivariate calibrations into a formal sequential test of a total-error requirement. Its false-alarm guarantee does not depend on the deployment length, on non-stationary in-control behaviour or on how reference analyses are allocated, and an information bound tells the analyst how many reference analyses a given failure will cost. On {{n_units}} calibration-transfer units, the classical charts lost their error control when run beyond their design horizon. In real scan-date order, label-free spectral monitors and a bias chart alarmed in many in-control windows, whereas the e-process rarely did. The price of horizon-free validity is speed: charts tuned to a known short horizon detected failures sooner. Against a chart designed for a comparably long horizon, the pre-registered e-process was faster only with a tuned discount. Betting on the referenced samples alone was faster in every harmful unit and needs prospective confirmation. Allocating reference analyses with PLS diagnostics never compromised validity, but it helped only under strict acceptance limits, not when the failure was a bias invisible to the diagnostics. These results give analysts a defensible, budgeted procedure for Stage 3 of the analytical procedure life cycle, with realistic expectations of its speed.

# CRediT authorship contribution statement

[To be completed by the authors: Conceptualization; Methodology; Software; Validation; Formal analysis; Data curation; Writing – original draft; Writing – review & editing; Visualization.]

# Declaration of competing interest

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

# Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the authors used an AI assistant (Claude, Anthropic) for literature screening, code development, analysis and drafting. After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the published article.

# Data availability

All data are public: OSSL v1.3 (https://storage.googleapis.com/soilspec4gg-public/; CC-BY 4.0) and the corn and IDRC 2002 tablet data sets distributed by Eigenvector Research. Code, configuration, the pre-registration, raw per-replication results and a download script with checksums are provided as Supplementary material [repository link to be added on acceptance].

# Acknowledgements

We thank the providers of the Open Soil Spectral Library, the KSSL, LUCAS, ICRAF-ISRIC, AfSIS, NEON and partner libraries, and Eigenvector Research for public data.

# Funding

[To be completed by the authors.]

# References

{{REFERENCES}}

# Tables

**Table 1.** Monitoring units. λ, acceptance limit (95th percentile of absolute validation error; units of the property). p₁, target exceedance rate. Units with p₁ ≤ p₀ = 0.10 are benign.

{{TABLE1}}

**Table 2.** Pre-registered comparison of AV-A with each monitor over the {{n_harm}} harmful units at b = 0.05. Δ = RMD(AV-A) − RMD(comparator), in samples; negative values favour AV-A. HL, Hodges–Lehmann estimate with bootstrap 95 % CI. p, two-sided Wilcoxon signed-rank, Holm-adjusted. r, matched-pairs rank-biserial correlation (positive favours AV-A).

{{TABLE2}}

**Table 3.** Ablation at b = 0.10 ({{ab_n_units}} harmful units; mean restricted delay in samples; maximum pre-change false-alarm rate).

{{TABLE3}}

**Table 4.** Review-stage comparisons over the {{n_harm}} harmful units at b = 0.05 (exploratory; not pre-registered; separate Holm families). Δ = RMD(reference) − RMD(comparator), in samples; negative values favour the reference monitor. γ, discount of the betting fraction.

{{TABLE4}}

# Figure captions

**Fig. 1.** AV-OPV workflow. Every routine spectrum is predicted and diagnosed. A reference analysis is taken with a known probability $\pi_t$, which may depend on the diagnostics. Each reference result updates a betting e-process, which alarms when its wealth reaches 1/α.

**Fig. 2.** False-alarm control. (a) False-alarm rate over 2,000 in-control samples at the boundary of H₀ (exceedance rate exactly p₀) for each of {{n_units}} units (dots; 1,000 streams each) and the mean (bar). The periodic binomial test exceeds α. (b) Cumulative false-alarm rate over 20,000 samples (mean of {{lh_units}} units). Charts calibrated for 2,000 samples (dashed) lose control. The e-process does not depend on the horizon.

**Fig. 3.** Restricted mean detection delay after the change (500 in-domain, then 1,500 target samples; b = 0.05) for the harmful units, ordered by target exceedance rate p₁. 1,500 means not detected.

**Fig. 4.** Probability of an alarm within a 2,000-sample stream in benign units (S01, S11) and in units barely above p₀ (S02, S03, S13). Label-free monitors (Q/T² CUSUM; conformal test martingale) alarm on spectral change regardless of prediction quality. In S13 the Q/T² alarms occurred before the change.

**Fig. 5.** (a) Ratio of restricted mean delays, adaptive over uniform sampling (b = 0.10), for acceptance limits at the 90th, 95th and 99th percentiles of validation errors (p₀ = 0.20, 0.10, 0.02). Grey lines: harmful units. Blue: median. (b) Mean restricted delay versus reference budget.

**Fig. 6.** Error analysis. (a) Proxy discrimination (AUC) on the target domain against the variance ratio of the adaptive to the uniform IPW estimator (below 1 means adaptive sampling is more efficient). (b) Share of exceedances removed by subtracting the mean target bias, against |bias|/λ. Bias-driven failures are invisible to spectral diagnostics.

**Fig. 7.** Review-stage analyses. (a) Mean number of reference analyses from the change to the alarm on synthetic Bernoulli streams (p₀ = 0.10, α = 0.05, b = 0.05; 1,000 streams per point), with the lower bound for any valid test and the bound for IPW increments (Section 2.5). (b) False-alarm rate over 2,000 in-control samples for KSSL vis-NIR pools in random order and in real scan-date order (eight pools, 200 windows each). Dashed line: α.
