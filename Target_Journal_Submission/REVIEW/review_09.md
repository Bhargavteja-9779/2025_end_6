# Review round 9 — Reviewer I (claims audit against the evidence)

**Recommendation before revision:** minor revision

| # | Claim checked | Evidence | Outcome |
|---|---|---|---|
| I1 | Abstract: "12/12 units faster" lacked its conditions. | tables/table_limit_tests (q = 0.99, p₀ = 0.02, b = 0.10). | Abstract now states "p₀ = 0.02, 10 % budget". |
| I2 | "Behaves like a CUSUM tuned for several tens of thousands of samples". | horizon_synthetic.csv: AV-U 1,046 vs CUSUM(10k) 850 and CUSUM(50k) 1,125 at p₁ = 0.3. | Reworded to "between 10,000 and 50,000 samples". |
| I3 | "In clay and pH transfers" with an AUC range from two named units. | exp_error_analysis.csv: the listed units are clay only; the AUC range across them is 0.60–0.74. | Corrected to "clay transfers" with the computed range. |
| I4 | "One of 13 units above α at 20,000" for AV-A only. | exp_long_horizon_summary.csv. | Both AV variants now reported, with counts. |
| I5 | All numbers in the text come from result files. | The template uses 741 placeholders. Literal numbers that remain are design constants (stream lengths, budgets, α, p₀, percentiles, window sizes) or section numbers. | Pool sizes in the limitations converted to placeholders. |
| I6 | "Never compromised validity" (conclusion). | table_validity_pooled: AV-A 0.26 % (iid boundary), 0.01 % (non-stationary); 3.2 % at 20,000. | Supported. |
