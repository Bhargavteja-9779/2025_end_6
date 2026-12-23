# Review round 8 — Reviewer H (fairness of baselines)

**Recommendation before revision:** minor revision

| # | Comment | Response | Change |
|---|---|---|---|
| H1 | The CUSUM is designed for p₁ = 2p₀; other designs might be faster. | True; this is a standard design choice and the oracle-horizon CUSUM is already the fastest method. The limitations now name other designs and adaptive CUSUMs. | §4.7. |
| H2 | Baselines use uniform sampling only, while AV-A uses adaptive sampling. | AV-U is the like-for-like comparison and is reported throughout. CUSUM with IPW-weighted sampling has no standard calibration; noted. | §4.7. |
| H3 | Comparing against charts calibrated to the exact horizon is unfair to AV-OPV. | We report both oracle-horizon and long-horizon designs and state the price of horizon-free validity explicitly. | §4.2 (already present). |
| H4 | B2 and B3 give identical results; is this a bug? | No. With 20 references per batch, the Bonferroni binomial critical count and the 3σ p-chart limit are both 7. | §3.4 (already explained). |
