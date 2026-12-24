# Deviations from the pre-registered design

| # | When | Deviation | Reason | Results inspected before the change? |
|---|---|---|---|---|
| D1 | During implementation (synthetic check only) | Spend controller changed from `min(1, ·)` to the symmetric `clip(·, 0, 2)` | In a synthetic boundary-null check, the asymmetric controller under-spent the budget by ≈6 % (93.8 vs 100 references per 2,000 samples). That handicaps the adaptive policy relative to uniform sampling at the "same" budget. The symmetric version can also catch up. | No real-data monitoring result had been computed. |
| D2 | During implementation | Data QC rule: VisNIR spectra with any reflectance ≤ 0 or ≥ 0.999 are removed (all domains identically). | Saturated or clipped spectra (value = 1.0) occur in KSSL. | No. |
| D3 | During implementation | Discount "γ = 0.98 per labelled sample" is implemented as a per-step factor γ^b, i.e., γ per expected labelled sample, so that it stays predictable. | Discounting on realised labels is also predictable; the per-step form is simpler and gives the same expected memory. | No. |
| D4 | After a smoke test on real scenario S04 (R = 30) showed slow post-change adaptation | Primary discount γ changed from 0.98 to **0.90**. Variants added: "hedge" (average over γ ∈ {0.5, 0.8, 0.9, 0.95, 0.98}) and "AV-A-g98" (the pre-registered setting, reported as sensitivity). | γ was chosen by a **synthetic** design study (`experiments/exp_design_synthetic.py`; Bernoulli streams, no real data) using the pre-stated criterion (lowest mean restricted delay subject to false alarm ≤ α). The pre-registered γ is still reported. | Yes: the S04 smoke test (R = 30) had been seen. The choice itself used synthetic data only. |
| D5 | After the synthetic horizon study | Added baseline **B4-cusum-50k**: Bernoulli CUSUM calibrated for a 50,000-sample horizon. Also added the synthetic horizon experiment (`exp_horizon_synthetic.py`) and a real-data long-horizon null experiment. | B4 is calibrated for the known 2,000-sample stream horizon. In real deployments the horizon is unknown, and over long horizons a 2,000-sample design has a large false-alarm probability (82.5 % by 50,000 samples at the ATP boundary). A horizon-matched comparison is required for fairness. | Synthetic results only. |
| D6 | Implementation | CUSUM/EWMA thresholds are calibrated by simulating the label sequence directly (Binomial number of labels). | Exact for monitors that change only at sampled times; makes long horizons computable. | No. |

## D7 — Degenerate exceedance proxy (found in the quick pipeline run, before any full run)
When no out-of-group calibration residual exceeded λ (corn S14/S15 protein), the proxy fell back to the constant 0,
which makes the adaptive sampling rule undefined (division by zero). The constant fallback is now the smoothed rate
(k + 0.5)/(n + 1). Corn bundles were rebuilt. No other scenario uses the fallback. The non-stationary null (Exp-V)
uses rank terciles of g (so that tied proxies still give three non-empty blocks).

## D8 — Corn in-domain pool equals the validation set
The pre-registered corn split (50 calibration / 30 validation of 80 samples) leaves no separate in-domain pool; the 30
validation samples (instrument m5) are reused as the in-domain pre-change pool, so the pre-change exceedance rate is
≈ 1 − 0.95 by construction. Corn is used only for gross instrument-transfer and multi-property checks; this reuse is
reported as a limitation.

## D9 — Long-horizon experiment: explicit short-design-horizon charts
In Exp-H the oracle charts B4/B5 are Monte-Carlo calibrated to the exact stream length (20,000). To show what happens
when a chart designed for the 2,000-sample study horizon is simply left running (the practical situation), the
variants B4-cusum-2k and B5-ewma-2k (thresholds calibrated for 2,000 samples) were added to Exp-H after its first run.

## D10–D14 — Review-stage additions (after all pre-registered results had been seen)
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

## D15–D16 — further review-stage additions to study 1 (exploratory)
| # | Addition | Why |
|---|---|---|
| D15 | Ablation (Exp-A) repeated on all 19 harmful units, not only the 7 proxy-development units (Exp-X5). | Seven units were too few for corrected significance. |
| D16 | AV-A-lab (centred IPW bet with diagnostic-guided sampling, defined in PREREGISTRATION_2.md before any of its real-data results) run on the study-1 units. | It is the adaptive counterpart of AV-U-lab. |

## Study 2 (PREREGISTRATION_2.md, commit 7a3bc21)
No registered setting, unit, seed or analysis was changed. One analysis was added:
- D17 (addition, exploratory). After the primary results were seen, a cluster-level sensitivity analysis was added: paired RMD differences averaged within each calibration (11 clusters with harmful units) and within each target library (8), then an exact Wilcoxon signed-rank test across clusters. Reason: units sharing a calibration or a library are not independent.

## Study 3 (PREREGISTRATION_3.md, commit fa587d9)
No registered unit, seed, setting or test was changed. Implementation notes and one addition:
- Calibration caps "by whole groups" add whole sites or lots until at least 12,000 spectra are reached, as in studies 1–2; the mango calibration therefore has 12,454 spectra.
- After the build, the mango unit labels were reformatted (season and instrument printed as integers). This changed no data; the bundle checksum was unchanged.
- The unused v3 mango file was deleted after download; only v4 (registered) is used and checksummed.
- D18 (addition, exploratory). After the S6 results had been seen, the chronological windows were stratified by their largest 200-sample exceedance rate (> 0.20 = 2 p0, a local violation of H0, versus ≤ 0.20). The window composition is recomputed deterministically (identical S6 summary; checked).

## Round 14 additions (exploratory; after all pre-registered results were known)
- D19. Late reference results (Exp-X6, `review_additions.py x_delay`): AV-U-lab on the 21 study-1 units with fixed (100, 500 samples) and exponential (mean 100, 500) turnaround; results used in sampling order (guarantee unchanged; proved by construction and checked by a unit test) or, for contrast, in arrival order. Change streams use the Exp-M seeds; boundary streams use seeds master + 1000 i + 77 (1,000 per unit); turnaround seeds master + 6000/7000 + i.
- D20. Noisier reference laboratory (Exp-X7, `x_refnoise`): Gaussian reference noise with SD k × SD(validation errors), k = 0, 0.25, 0.5, 1; λ unchanged; 200 in-domain streams of 2,000 samples per unit; seeds master + 8000 + i.
- `avopv_monitor.py` (user-facing plan/draw/update script) added; tested against `run_av_labelled` and against the Fig. 8 stream (alarm at sample 819).
- D21 (round 15, exploratory). Multiplicity-corrected routine check B10-spend: check k at alpha_k = 6 alpha / (pi^2 k^2), split equally between the bias t-test and the SEP F-test; also each test alone. Run by `experiments/iso_corrected.py` on the study-3 streams regenerated with the registered seeds; the stored AV-U-lab and B10 results are reproduced exactly (results/iso_check.json: max |difference| 6e-14). Ideal-condition check: 4 x 1,000 normal streams of 20,000 samples, seed master + 95000. Not pre-registered; added after all study-3 results were known, to answer the objection that uncorrected B10 is a straw man.

## Internal review round 1 additions (exploratory; specified after all pre-registered results were known, before any of these analyses was run)
All are run by `experiments/round1_additions.py` (stored results only, or the existing pools and bundles); none replaces a registered analysis. Seeds were fixed in this entry before the runs.
- D22. Detector mode with a meaningful threshold. The e-CUSUM of Section 2.4 (AV-A-det, AV-U-det) alarmed at $1/\alpha$ = 20, i.e. it guarantees only ARL₀ ≥ 20 samples. Added: the same detectors with threshold A = 50,000 (ARL₀ ≥ 50,000 samples, the B4-50k design horizon), named AV-A-det50k and AV-U-det50k. (a) Boundary false-alarm rate over 20,000 samples on the Exp-H streams (identical seeds master + 991 + i) for both thresholds. (b) The Exp-R long-pre streams (5,000 in-control, then 1,500 target samples; identical seeds master + 1000 i over the 11 harmful non-corn units), compared with B4-50k. The stored AV-A-det and B4-50k results must be reproduced exactly (checked).
- D23. Gradual drift. Streams of 500 in-domain samples followed by 2,000 samples in which each sample comes from the target pool with probability rising linearly from 1/2,000 to 1 (and otherwise from the in-domain pool). All harmful units of studies 1–3; R = 200; seeds master + 200000 + 10000 s + i (s = study 1, 2, 3; i = unit index in that study's sorted unit list). Monitors AV-U-lab, AV-A, B4-50k, B9. Delay from the start of the ramp, restricted to 2,000. Primary summary: AV-U-lab against B4-50k and B9 over the 75 harmful units of studies 2–3 (direction counts, Hodges–Lehmann, Wilcoxon, Holm over the two comparators).
- D24. Analytically motivated limit for the tablets (S13). The IDRC 2002 label claim is not published; for illustration only, λ = 5 % of the mean validation reference value (as in a 95–105 % assay specification). Target exceedance rate and the Exp-M monitors on S13 with this λ (identical Exp-M seeds).
- D25. Further analyses of stored results: (a) per-unit paired-bootstrap intervals (10,000 resamples, as in study 1) of the RMD difference AV-U-lab − B4-50k and AV-U-lab − B9 in studies 2–3, counts of differences of at least one reference interval (1/b = 20 samples), the gain in reference analyses (−Δ × b) and the number of units with power < 0.2 for both monitors; (b) study-1 sensitivity with the eight corn units collapsed into two clusters (S14, S15) and into one cluster, for AV-A and AV-U-lab against B4-50k (exact Wilcoxon); (c) observed references to detection of AV-U-lab divided by the bound $\ln(1/\alpha)/\mathrm{KL}(p_1\Vert p_0)$, with $p_1$ the target pool rate, for harmful study-2 and study-3 units with AV-U-lab power ≥ 0.8.
