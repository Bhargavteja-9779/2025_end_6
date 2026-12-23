# Claim–evidence audit

Every quantitative statement in the manuscript is a placeholder filled from `results/manuscript_numbers.json` (741 values), which `code/analysis/manuscript_numbers.py` derives from the result files. The build fails if a placeholder has no value. The table maps the main claims to their evidence.

| Claim | Evidence file | Value | Verdict |
|---|---|---|---|
| False-alarm probability ≤ α for any horizon (theory) | §2.2 proof sketch (Ville's inequality); unit test test_core.py | — | Supported (theorem; conditions stated) |
| AV-A pooled FA at iid boundary | tables/table_validity_pooled.csv | v_AV_A = 0.26 % | Supported (CP upper bound ≤ α) |
| AV-A FA at 20,000 samples | results/exp_long_horizon_summary.csv; tables/table_long_horizon_pooled.csv | lh_AV_A_20000 = 3.2 % | Supported; one unit above α point estimate disclosed |
| CUSUM(2k) FA at 20,000 | same | lh_B4_cusum_2k_20000 = 51.9 % | Supported |
| B1 periodic test invalid | table_validity_pooled | v_B1_binom = 18.07 % | Supported |
| AV-A faster than B4-50k | tables/table_main_tests.csv | 15/19 better, HL -33, Holm p < 0.001 | Supported; robust to excluding near-boundary units (sensitivity table) |
| AV-A slower than oracle-horizon B4/B5 | table_main_tests | HL 121 / 122 | Supported (reported as price of horizon-free validity) |
| Label-free monitors non-specific | results/exp_main_summary.csv (S01, S11) | S11 alarm prob B6/B7 = 1.00 | Supported |
| Adaptive sampling no gain at b=0.05 (H2 negative) | table_main_tests (AV-U row) | 7/12, Holm p 0.675 | Reported as not supported |
| Adaptive sampling helps at b ≥ 0.10 | tables/table_budget_tests.csv | 15/19 at b=0.10 and 0.20 | Supported (secondary family) |
| Adaptive sampling helps under strict limits | tables/table_limit_tests.csv | 12/12 at q=0.99 | Supported (secondary) |
| DR variant slower (H4) | tables/table_ablation.csv | mean RMD 745 vs 506 | Directionally supported; not significant after Holm (7 units) |
| Failures bias-driven in clay transfers | results/exp_error_analysis.csv | S04 bias −0.80λ, S10 −1.08λ; AUC 0.60–0.74 | Supported (descriptive) |
| Multi-property FWER control | results/exp_robustness_multiprop* | 0.3 % / 0.1 % vs 2.9 %/2.6 % uncorrected | Supported |
| Detector mode faster after long in-control period | results/exp_robustness_longpre* | 10/11 units, p 0.006 | Supported (secondary) |
| 16 µs/sample, 8 stored numbers | results/exp_compute.csv | us_* / state_AVA | Supported (hardware in run_info) |
| No leakage | results/leakage_audit.json | 0 site overlaps, 0 near-duplicates | Supported |
| Novelty: no prior method for chemometric OPV | supplementary/literature/literature_matrix.md (22 works, search log) | — | Hedged ('to our knowledge'); building blocks credited |

Claims removed or weakened during review: 'several tens of thousands' → 'between 10,000 and 50,000' (round 9); 'clay and pH' → 'clay' (round 9); abstract condition for the 12/12 result added (round 9). No claim of state-of-the-art accuracy is made.
