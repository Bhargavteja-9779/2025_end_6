# Review round 11 — Rejection-risk round (all reviewer requests that more work could address)

Goal: remove every rejection risk in `rejection_risk_report.md` (previous version) that further work could address. All additions are review-stage and exploratory (DEVIATIONS.md D10–D14). They reuse the streams and sampling draws of the pre-registered experiments.

| # | Risk / anticipated reviewer request | Action | Outcome (from result files) |
|---|---|---|---|
| K1 | "Compare with the ISO 12099 bias/control-chart practice." | Added B8: two-sided CUSUM on standardised reference−prediction differences, bootstrap-calibrated on validation data. | B8 is the fastest label-based detector in harmful units (mean RMD 323 vs 741). It is non-specific: alarm probability 0.77 in benign S11, 18.1 % in in-control chronological windows, 50.23 % over 20,000 samples. Reported in full, including its speed advantage. |
| K2 | "Compare with Podkopaev & Ramdas risk tracking." | Added B9 (CM-EB lower confidence sequence, the target bound used in their real-data experiments; checked against the paper). | Valid and conservative. AV-A faster in 16/19, AV-U-lab in 19/19. |
| K3 | "The headline depends on γ chosen after the pre-registration." | Ran γ = 0.98 on all 21 units. | **The AV-A advantage over B4-50k disappears** (6 better / 10 worse, Holm p 0.233). Now stated in the abstract, §4.2, limitations and conclusions. |
| K4 | "Novelty is only an application; nothing for the analyst to plan with." | Derived the information bound for the number of reference analyses (§2.5, Supplementary S1) and measured how close practical monitors come (Exp-X4, Fig. 7a). Derived from it the referenced-subsequence bet AV-U-lab. | Planning rule: 2–4 × ln(1/α)/KL(p1‖p0) references. AV-U-lab is faster than B4-50k in 19/19 (also 17/19 with γ = 0.98) and than AV-U in 18/19. Labelled exploratory; needs prospective confirmation. |
| K5 | "Streams are random permutations, not real time series." | Exp-X3: real scan-date order for 8 KSSL pools. | Exceedances cluster in time (worst 200-scan window 10–30 %). AV-A 0.8 %, oracle CUSUM 4.4 % (max 22.5 %), Q/T² 100.0 %, CTM 67.4 %. |
| K6 | "Small target pools are resampled with replacement." | Sensitivity analysis on the 7 harmful units with ≥ 1,500 target samples. | Same direction vs B4-50k (5/1), not significant with n = 7 (Holm p 0.312). Reported. |
| K7 | Unit tests for the new monitors. | 2 tests added (boundary validity; normalisation of the CM-EB mixture). | 10/10 pass. |

Risks that further work cannot remove are listed in `rejection_risk_report.md`: acceptance time, the authors' declarations and the self-citation decision.
