# Review round 7 — Reviewer G (benchmark design critic)

**Recommendation before revision:** major revision

| # | Comment | Response | Change |
|---|---|---|---|
| G1 | Near-boundary units (p₁ = 0.105–0.122) are counted as "harmful" but no valid monitor can detect them, so the Wilcoxon test is diluted by ties. | Added a sensitivity analysis restricted to p₁ ≥ 0.15. Same conclusion: 14/15 units faster than B4-50k, HL −44 (−59 to −31), Holm p < 0.001. | §3.5 announces it as a review-stage addition; §4.2 reports it; tables/table_main_tests_sensitivity_p1ge015.*. |
| G2 | Small target pools are resampled with replacement, so post-change streams repeat samples. | Agreed; stated in the limitations, with pool sizes. | §4.7. |
| G3 | Streams are random permutations, not real time series. | Acknowledged in the limitations. Real temporal order was not available for most libraries. | §4.7 (already present). |
| G4 | Corn in-domain = validation. | D8; stated in the limitations. | §4.7. |
