# Review round 2 — Reviewer B (chemometrician, NIR calibration maintenance)

**Recommendation before revision:** major revision

| # | Comment | Response | Change |
|---|---|---|---|
| B1 | λ is data-derived (95th percentile of validation errors), not an application requirement. For SOC vis-NIR it is very large (Table 1) because of organic soils. | In practice λ comes from the analytical target profile. Here a data-derived convention is needed for a benchmark across 21 units. Robustness to the 90/95/99th percentile is reported (§4.4, Fig. 5a). | §4.6 step 1 now says λ should come from the ATP and must include the reference-method uncertainty. Large SOC λ is visible in Table 1. |
| B2 | Practitioners use bias/slope checks and control charts of reference−NIR differences (ISO 12099). Why not compare? | Those charts test bias, which is a different H₀ from the total-error proportion. Our error analysis shows bias drives many failures, so a bias chart is a useful complement for diagnosis. | ISO 12099 cited in §1 and in §4.6 as a complement. A bias chart as a further baseline is listed for future work in the limitations (all baselines use the exceedance indicator). |
| B3 | Is the error measured on the original or the log scale for SOC? | Original scale. The PLS is fitted on log(1+y) and predictions are back-transformed before errors and λ are computed. | No text change; the code (`models/calibration.py`) documents it. |
| B4 | Q/T² baseline: why 95th-percentile flags with a CUSUM rather than per-sample 99 % limits? | A per-sample rule with 2,000 samples would alarm almost surely; the CUSUM on flags, MC-calibrated to α, is the fairer horizon-controlled version. | §3.4 describes B6; no further change. |

Open item recorded in limitations: comparison with a bias-only chart.
