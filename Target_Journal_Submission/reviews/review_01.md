# Review: Methodology and significance

*This is an internal review written with AI assistance. It is not peer review by Talanta and does not come from the journal's reviewers.*

**Recommendation:** major revision

**Summary (≤120 words)**
The manuscript treats ongoing performance verification (OPV) as an anytime-valid test of a total-error requirement and benchmarks it on 131 transfer units. Two of the three studies were pre-registered. The theory in §2.2 is correct. The work is careful and reports negative results openly. However, three of the main significance claims are wider than the evidence:
1. The abstract and conclusions leave out the recommended monitor's 28.5 % alarm rate in real-order in-control mango data. They also leave out that the long-horizon CUSUM was more specific than AV-U-lab in real order.
2. Detector mode is presented with a guarantee that is vacuous (ARL ≥ 20 samples).
3. The recommended procedure is the standard Bernoulli betting test on a random subsample. The distinctive component, diagnostic-guided allocation, did not deliver at the pre-registered settings.

The contribution should be reframed accordingly.

**Comparison with accepted Talanta papers**
- **Paper 0**: Andries & Vander Heyden, OPCS, https://doi.org/10.1016/j.talanta.2023.124943. One new algorithm on 3 real sets against 2–3 established alternatives, with Wilcoxon tests. Its advantage holds for the method as proposed. Here, the pre-registered method (AV-A) beat the long-horizon chart only with a discount chosen after registration (Table 3: γ 0.98, 6/3/10, p 0.233). The monitor finally recommended (AV-U-lab) is a standard construction identified post hoc. On "advantage of the proposed method", the manuscript is weaker than paper 0. On amount of evidence, it is far stronger.
- **Paper 17**: same author group, group-conformal NIR intervals, https://doi.org/10.1016/j.talanta.2026.130941. One method, 12 shift scenarios, with non-significant results reported. The manuscript follows this standard of honesty for study 1, but not consistently in its abstract (Issues 1, 2).
- **Papers 4 and 20**: critical comparisons, https://doi.org/10.1016/j.talanta.2024.126444 and https://doi.org/10.1016/j.talanta.2026.131139. Talanta accepts careful comparisons without a new algorithm. The manuscript's real, defensible contribution fits this pattern: a formulation, a benchmark of the tools labs actually use, and a recommended standard procedure (Issue 4).
- **Papers 13 and 15**: process-monitoring papers, https://doi.org/10.1016/j.talanta.2026.130201 and https://doi.org/10.1016/j.talanta.2026.130648. Both state figures of merit against analytically motivated requirements. Here, λ is a statistical surrogate (Issue 5).

## Issues

### 1. The tested null is stricter than the stated requirement, and the real-order false-alarm result for mango is missing from the abstract and conclusions
- Severity: major
- Location:
  - Abstract: "at most a fraction $p_0$ of predictions may deviate…" and "In real scan-date order, label-free monitors alarmed in 67.4–100.0 % of in-control windows and the e-process in 0.8 %".
  - §1, contribution 1: "any non-stationary in-control behaviour".
  - §2.1 (H₀).
  - §4.8, paragraph 4.
  - §4.9, step 6.
  - §5: "The false-alarm guarantee does not depend on … non-stationary in-control behaviour".
  - `results/rep3_chrono_summary.csv`.
- Evidence:
  - H₀ requires $\Pr(E_t=1\mid\mathcal F_{t-1})\le p_0$ *for every t*. The abstract states the requirement as a fraction of predictions.
  - In mango real scan order, the in-domain pool (in control on average) gave these window alarm rates: AV-U-lab 0.285 (CI 0.224–0.353), AV-A 0.245, B9 0.125. In random order all were 0.000–0.005 (`rep3_chrono_summary.csv`).
  - The abstract reports only the KSSL figure (0.8 %). §5 does not mention the mango result at all.
  - §4.6 itself says lot-clustered episodes "violate $H_0$ locally, although an analyst would call them in-control operation".
  - The stratification that recasts the mango alarms as "the calibration really failed" (§4.9, step 6) was added after S6 was seen (D18). It uses an arbitrary rule: more than 2p₀ in any 200 consecutive spectra.
- Problem: The validity guarantee holds only for a per-sample conditional null. Real laboratory streams with lot, site or day structure break that null even when the long-run requirement holds. The paper's own pre-registered real-order test (S6) shows this costs about 25–29 % alarms per 2,000 samples. The claim of validity under "any non-stationary in-control behaviour" is therefore misleading for exactly the deployments OPV targets. The abstract and conclusions present only the favourable real-order result.
- Exact fix:
  - State in the abstract, in §2.1 and in §5 that the tested null is per-sample conditional.
  - Say that lot-clustered exceedances at an acceptable average rate violate it.
  - Add the mango real-order result to the abstract and §5. For example: "In real scan order, AV-U-lab alarmed in 1.0 % of KSSL windows and in 28.5 % of mango windows, where exceedances clustered by harvest lot."
  - Replace "any non-stationary in-control behaviour" with "any in-control behaviour in which every sample's conditional exceedance probability stays ≤ p₀".
  - Reword §4.9, step 6 so that the post hoc stratification is presented as exploratory, not as proof that the calibration "really failed".
  - In §4.10, discuss mitigations: choosing (λ, p₀) at lot level, or randomising reference selection across lots.

### 2. The long-horizon CUSUM was more specific than AV-U-lab in real scan order, and the text does not report this
- Severity: major
- Location:
  - Abstract: "detected faster … in 70 of 75 harmful units, and was never slower".
  - §4.6 "Real chronological order".
  - §4.8, paragraph 4.
  - Table S13; Table S17; `results/rep3_chrono_summary.csv`; `results/exp_x_temporal_summary.csv`.
- Evidence:
  - KSSL chronological windows, pooled from `exp_x_temporal_summary.csv`: B4-50k 0.3 %, AV-U-lab 1.0 %, AV-A 0.75 %.
  - Mango chronological windows: B4-50k 21.5 % versus AV-U-lab 28.5 % (`rep3_chrono_summary.csv`).
  - Windows with a local violation (Table S17): B4-50k 0.381 versus AV-U-lab 0.504.
  - The §4.6 text lists AV-A, AV-U-lab, B9 and B4 (oracle), but not B4-50k. The §4.8 text gives B4-50k only in the stratum where every monitor is 0.0 %.
- Problem: The central comparative claim is that AV-U-lab dominates the 50,000-sample CUSUM. It rests on delay under i.i.d. resampling. The only real-order evidence shows the opposite ordering for specificity, which is a speed–specificity trade-off. Leaving out B4-50k's real-order rates makes the dominance claim look stronger than the evidence supports.
- Exact fix:
  - Report B4-50k's real-order alarm rates in §4.6, §4.8, Table S13, Table S15 and Fig. 9b.
  - Qualify the abstract and §5. For example: "faster under resampled streams; in real scan order it alarmed somewhat more often than the long-horizon CUSUM (1.0 vs 0.3 % for KSSL, 28.5 vs 21.5 % for mango)".

### 3. Detector mode has a vacuous guarantee and was never tested at the null boundary, yet it is reported as beating B4-50k
- Severity: major
- Location:
  - §2.4: "guarantees an average run length to false alarm of at least $1/\alpha$".
  - §4.5: "detector mode shortened the AV-A delay in 10 of 11 … It also beat B4-50k in 10 of 11 … so it suits continuous process monitoring".
  - `code/src/avopv/monitoring/eprocess.py`, lines 70–71 (e-CUSUM with threshold $\log(1/\alpha)$).
  - `code/experiments/experiments.py`, lines 197–200.
  - `results/exp_robustness_longpre.csv`.
- Evidence:
  - With α = 0.05 and one step per routine sample, the guarantee is ARL₀ ≥ 20 samples, which means nothing in practice.
  - The only real-data detector run is the 5,000-sample in-domain pre-period, at exceedance rates of 0.035–0.061, well inside H₀. There, every monitor has fa_pre = 0 (`exp_robustness_longpre.csv`).
  - The synthetic design study also used an in-control rate of 0.05, not p₀ (`exp_design_synthetic.py`, docstring).
  - No result file contains AV-A-det or AV-U-det at the boundary p = p₀.
  - B4-50k, by contrast, is calibrated to P(FA) ≤ α over 50,000 samples at the boundary.
- Problem: Detector mode has an extra restart and only an ARL-type guarantee. It is compared for speed against a chart with much stricter, verified error control, with no evidence that its false-alarm behaviour is comparable. A user who follows §2.4 and §4.5 with α = 0.05 would deploy a monitor whose stated guarantee is about 20 samples.
- Exact fix: Choose one of the following.
  - (a) Set the detector threshold to give a meaningful ARL₀, e.g. threshold A with ARL₀ ≥ A = 50,000 samples. Evaluate the boundary false-alarm rate over 20,000 or 50,000 samples, as in Exp-H. Then repeat the B4-50k comparison.
  - (b) Remove the detector-versus-B4-50k claim and the "suits continuous process monitoring" recommendation, and state the ARL₀ ≥ 1/α = 20-sample guarantee explicitly as a limitation.

### 4. The headline method is a standard construction, the distinctive component did not deliver, and the paper should be repositioned
- Severity: moderate
- Location: Title; §1 contributions 1 and 3; §2.2–2.3; §4.4; Table 5 (S2); Table 2; §5.
- Evidence:
  - AV-U-lab bets with discounted aGRAPA on the Bernoulli outcomes of a uniformly random subsample. This is the betting test of Waudby-Smith & Ramdas [19] (https://doi.org/10.1093/jrsssb/qkad009) applied to the referenced samples.
  - The distinctive elements, IPW over all samples and diagnostic-guided allocation, gave these results:
    - H2 was not supported at the pre-registered budget (7/0/12, Holm p 0.675).
    - AV-A-lab was not better than AV-U-lab in study 2 (9/1/19, p 0.081) or in Exp-X5 (p 0.953).
    - The pre-registered AV-A beat B4-50k only with the post-registration discount (Table 3, γ 0.98: p 0.233).
  - §4.9 recommends uniform sampling by default.
  - About half of the Theory and Results text (§2.2 IPW, §2.3, §4.4, §4.5 ablation, Figs 5–6, Table 4) is devoted to components the authors do not recommend.
- Problem: For Talanta's criterion of "substantial improvement or advantage over existing analytical techniques or methods" (profile §2), the defensible contribution is three things: the OPV formulation; a rigorous critical comparison showing that routine practice fails in long deployments (B1, B4 at 2,000 samples, B10, Q/T²); and a recommended standard anytime-valid test with a planning rule. A new allocation method is not part of it. Presenting AV-U-lab as a variant "found during review" and diagnostic allocation as a core contribution overstates novelty and dilutes the message. This is the pattern of papers 4 and 20, not of paper 0.
- Exact fix:
  - Rewrite contributions 1–3 and the abstract so that the recommended procedure is described as the standard betting test of [19] applied to a uniform random reference subsample, with the novelty placed in the OPV formulation, the benchmark and the planning rule.
  - Move IPW, allocation, the ablation and the error analysis (§2.3, §4.4, most of §4.5, Figs 5–6, Table 4) into one shorter section: "When does diagnostic-guided allocation help?".
  - Shorten the main text towards the 9–15-page norm (profile §4).

### 5. λ comes from validation errors, so the contrast between "fit for purpose" and "unchanged since validation" is overstated
- Severity: moderate
- Location: §3.2: "The acceptance limit λ was the 95th percentile of absolute validation errors, so that $p_0=0.10$ allows twice the validation exceedance rate"; §4.3; §4.8, paragraph 3; abstract (B10 sentence); Table 1; Table S16.
- Evidence:
  - Every λ in the benchmark is a validation quantile, for example 20.4 % clay (S04) and 1.19 pH units (S11). No λ comes from an analytical target profile.
  - As a result, H₀ tests "the exceedance rate has not more than doubled relative to validation". That is a relative-degradation null, of the same kind as the "errors unchanged since validation" null the paper attributes to B10.
  - Table S16 shows that some in-domain pools called "in control" differ from validation: bias_z20 = −1.30 with sep_ratio 1.18 (exceedance rate 0.099, on the boundary). There, B10's own null is false, so its alarms are not false alarms under its own criterion.
  - The abstract headline uses uncorrected B10 (92.6 %) and does not give the α-spending version (56.5 %, Table S15).
- Problem: The labels benign/harmful and in-control, and the claim that B10 "does not distinguish a failing calibration from a working one", all depend on this statistically chosen (λ, p₀). They are not analytical fitness-for-purpose requirements. This is the main Talanta-relevance risk (profile §5, item 1).
- Exact fix:
  - In §3.2 and §4.8, state that λ is a statistical surrogate for an ATP limit, and that "benign" means benign under this surrogate.
  - Soften §4.8: "B10 tests whether bias and SEP are unchanged; AV-OPV tests whether the exceedance rate of the stated limit is acceptable."
  - In the abstract, report B10-spend (56.5 %) next to B10 (92.6 %).
  - For at least one data set with a recognised analytical requirement (e.g. tablet API assay ±5 % of label claim, or a stated mango DM tolerance), add one sentence or a row showing whether the conclusions hold.

### 6. "Faster in 70 of 75 harmful units" counts differences of less than one reference analysis, and power is low in many units
- Severity: moderate
- Location: Abstract; §4.8: "Over studies 2 and 3 together, AV-U-lab was faster than both comparators in 70 of 75 harmful units and never slower"; §5.
- Evidence: Computed from `rep_main_summary.csv` and `rep3_main_summary.csv` (harmful units from `rep_units.csv` and `rep3_units.csv`):
  - The AV-U-lab − B4-50k RMD difference lies between −10 and 0 samples in 7 of 29 units in study 2 and in 10 of 46 in study 3. That is 17 of the 70 "faster" units, and 10 samples is less than one reference analysis at b = 0.05.
  - AV-U-lab power within 1,500 samples was below 0.2 in 12/29 and 18/46 harmful units (30 of 75).
  - Mean power: 0.540 for AV-U-lab versus 0.504 for B4-50k (study 3).
  - Study 1 reported per-unit paired-bootstrap significance; studies 2 and 3 report only direction counts.
- Problem: Direction counts under common random numbers make negligible differences look like consistent wins. The practical gain is a few reference analyses (HL −74 to −97 samples, about 4–5 references). Most moderate failures go undetected within 1,500 samples by either monitor.
- Exact fix:
  - Replace or supplement the "70 of 75" count with per-unit paired-bootstrap significance, as in study 1.
  - Or count only differences of at least one reference interval (≥ 1/b = 20 samples).
  - Report the median gain in reference analyses and the number of units where power is below 0.2 for both monitors.
  - Carry the qualified statement into the abstract and §5.

### 7. Only abrupt changes were evaluated, although OPV is motivated by gradual drift
- Severity: moderate
- Location: §1: "instruments age or are replaced, sample populations drift"; §3.3: "500 in-domain samples followed by 1,500 target samples"; §4.10.
- Evidence: Every change experiment (Exp-M, Exp-R long-pre, studies 2 and 3, Exp-X4) switches abruptly to the full target population. A search of the manuscript finds no gradual or ramped change scenario.
- Problem: Gradual drift is where horizon-free monitoring, discounting and detector versus test mode matter most. The delay rankings, the planning rule and the dominance claims may not carry over to slow drift. Readers of process-monitoring papers in Talanta (13, 15) would expect that case.
- Exact fix: Choose one of the following.
  - Add a limitation in §4.10 stating that all changes were abrupt, and restrict the delay claims in the abstract and §5 to abrupt changes.
  - Or run one exploratory ramp scenario with the existing pools: a target mixing fraction rising linearly from 0 to 1 over 2,000 samples, for the units of Table 5. This needs no new data.

### 8. The study-1 unit counts are dominated by eight corn units built from 30 target samples
- Severity: moderate
- Location: §3.1; Table 1 (S14-*, S15-*); Table 2; §4.2: "15 units … slower in 1"; §4.10 "Small pools".
- Evidence:
  - 8 of the 19 harmful study-1 units come from the same 30 corn samples on two instrument pairs, resampled with replacement to 1,500.
  - Six of them have p₁ = 1.0 and are detected by every label-based monitor.
  - Their in-domain pool is the validation set used to set λ (D8).
  - Study 1 has no clustered analysis by data set or calibration. Studies 2 and 3 do (§4.7, §4.8).
- Problem: The Wilcoxon tests and better/tie/worse counts in Table 2, Table 3 and Table 4 treat these eight units as independent evidence. This inflates the apparent consistency of the study-1 results quoted in §4.2 and §4.5.
- Exact fix:
  - Add a study-1 sensitivity analysis that collapses the 8 corn units to two clusters (S14, S15), or one, and repeat the primary AV-A and AV-U-lab versus B4-50k comparisons.
  - Report the result next to Table 2 and Table 3.

### 9. The planning rule was validated only on synthetic Bernoulli streams, although a real-data check is available and exceeds the stated range
- Severity: minor
- Location: §4.6 "Planning": "expect about two to four times $\ln(1/\alpha)/\mathrm{KL}(p_1\Vert p_0)$"; §5: "an information bound tells the analyst how many reference analyses a failure will cost"; Table S14.
- Evidence:
  - For harmful study-2 and study-3 units with AV-U-lab power ≥ 0.8, I compared the median references to detection (`refs_to_detect_median`) with the bound at p₁ = the target rate.
  - Ratios ranged from 1.7 to 5.1.
  - For p₁ between 0.7 and 0.8, inside the rule's stated range, ratios were 3.9–4.5: T14 3.87, T16 3.92, T20 4.09, T17 4.50.
  - These are medians among detected streams, so they are biased low for less powerful units.
- Problem: The rule is presented as practical guidance but was not checked on the real units. On those units it underestimates the cost at high p₁.
- Exact fix:
  - Add a real-data column to Table S14 (or a supplementary table) giving observed references to detection divided by the bound, for real units with high power.
  - State the rule as "about two to five times", or restrict it to the p₁ range where it holds.

### 10. "Found during review" in the abstract and Theory is misleading
- Severity: minor
- Location: Abstract: "A variant betting only on referenced samples, found during review"; §2.2: "added during internal review"; §1, contribution 2; §5.
- Evidence: The phrases quoted above.
- Problem: A journal reader will take "review" to mean the journal's peer review. The scientifically relevant fact is that the variant was specified after the study-1 results were known.
- Exact fix: Replace with "specified post hoc, after the study-1 results were known" throughout.

## What I checked and found no problem with (one line each)
- §2.2: the IPW wealth is a test supermartingale. It is non-negative for κ ≤ 1/p₀, and E[1+κ(Z−p₀)|F] ≤ 1 holds when κ is predictable and π depends on (F, x_t).
- AV-U-lab validity under uniform sampling: S_t is independent of (x_t, y_t) given the past, so the referenced subsequence keeps the conditional rate.
- AV-A-lab bound: κ ≤ cπ_min/p₀ keeps the factors ≥ 1 − c.
- §2.3: π ∝ √g minimises E[g/π] subject to E[π] = b. This is correct.
- §2.5 bounds: KL(0.3‖0.1) = 0.154 gives 19.5 references; the IPW rate 0.130 gives 23.1 references.
- §4.2: n ≈ 1,471 references to separate 0.12 from 0.10 (one-sided 5 %, 80 % power). This is correct.
- "70 of 75" arithmetic: 28/1/0 + 42/4/0 = 70 of 75. Consistent with Tables 5 and 6.
- Mango real-order rates in §4.8 (28.5 %, 24.5 %, 12.5 %; random 0.0 %) match `rep3_chrono_summary.csv`.
- The D4 tuning disclosure and the γ 0.98 sensitivity are reported honestly (Table 3, §4.10).
- §4.9 already asks the authors to include reference-method uncertainty in λ and to keep the reference lab under its own QC. This is appropriate.
