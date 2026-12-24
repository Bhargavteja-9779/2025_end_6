# Claim–evidence audit

Every quantitative statement in the manuscript is a placeholder filled from `results/manuscript_numbers.json` (1173 values), which `code/analysis/manuscript_numbers.py` derives from the result files. The build fails if a placeholder has no value. The table maps the main claims to their evidence.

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
| AV-A advantage over B4-50k depends on γ (review stage) | tables/table_x_prereg_gamma.csv | γ 0.98: 6/10, Holm p 0.233 | Reported as a negative sensitivity result |
| AV-U-lab faster than B4-50k and B9 | tables/table_x_new_methods.csv | 19/19 and 19/19; γ 0.98: 17/19 | Supported; exploratory (post hoc) |
| AV-U-lab valid | tables/table_x_validity.csv | 0.50 % (2k), 3.54 % (20k) | Supported; also a theorem |
| B8 bias chart faster but non-specific | table_x_new_methods, table_x_specificity, table_x_validity, table_x_temporal_pooled | RMD 323; S11 0.77; 20k 50.23 % | Supported |
| Real chronological order: label-free monitors alarm in most windows | tables/table_x_temporal_pooled.csv | Q/T² 100.0 %, CTM 67.4 %, AV-A 0.8 % | Supported (overlapping windows; descriptive) |
| Planning rule 2–4 × bound | tables/table_x_planning.csv; supplementary/planning_bound.md | AV-U-lab 1.7–3.6, AV-U 2.1–4.4 | Supported for 0.2 ≤ p1 ≤ 0.8 (synthetic) |
| Information bounds | supplementary/planning_bound.md (derivation) | — | Standard Wald/Lorden argument; first-order |

| Study 2 C1: AV-U-lab and AV-A valid on 40 new units | tables/table_rep_validity.csv | 0.45 % / 0.27 % (40,000 streams each) | Confirmed (pre-registered) |
| Study 2 C2/C3: AV-U-lab faster than B4-50k and B9 | tables/table_rep_primary.csv; table_rep_cluster.csv | 28/1/0 and 28/1/0, Holm p < 0.001; cluster p < 0.001 | Confirmed (pre-registered); robust to clustering |
| Study 2 S1: AV-A faster than B4-50k | tables/table_rep_secondary.csv | 20/2/7, Holm p 0.003; per-calibration p 0.102 | Supported per unit, not per calibration; both stated |
| Study 2 S2: AV-A-lab faster than AV-U-lab | tables/table_rep_secondary.csv | 9/1/19, p 0.081 | Not supported; reported as negative |
| Study 2 S4: label-free monitors non-specific | tables/table_rep_specificity.csv | Q/T² 0.92, CTM 1.00, B8 0.16, AV-U-lab 0.00 (11 benign units) | Supported |
| Ablation on 19 units | tables/table_x_ablation_all_tests.csv | random proxy, DR, cum, mix, γ 0.98: 19/0/0 Holm p < 0.001; AV-U 15/0/4 p 0.231 | Supported (exploratory, D15) |
| Worked example | results/fig8_example.json | alarm at 819 (319 after change, 38 references) | Descriptive |

| Study 3 D1: AV-U-lab and AV-A valid on 70 new units | tables/table_rep3_validity.csv | 0.44 % / 0.25 % (70,000 streams each) | Confirmed (pre-registered) |
| Study 3 D2/D3: AV-U-lab faster than B4-50k and B9 | tables/table_rep3_primary.csv, table_rep3_secondary.csv | 42/4/0 each; soil 30/3/0, mango 12/1/0, clusters 21/0/0; Holm p < 0.001 | Confirmed (pre-registered) |
| Studies 2+3: 70 of 75 harmful units faster, never slower | replication_statistics.json + replication3_statistics.json | 28+42 better, 1+4 ties, 0 worse | Supported (sum of two pre-registered results) |
| B10 ISO 12099-type check invalid over long horizons (S4) | tables/table_rep3_long.csv | 92.62 % (CI 92.18–93.05) | Confirmed (pre-registered) |
| B10, B8, B6, B7 non-specific in benign units (S5) | tables/table_rep3_specificity.csv | 0.69, 0.23, 0.64, 0.89 vs AV-U-lab 0.00 | Supported (descriptive) |
| Mango real order: e-process alarms only in windows with local violations | tables/table_rep3_chrono_strata.csv | 0.0 % in 87 windows without; 26–90 % for bias chart, B10, label-free | Supported; exploratory stratification (D18) |

| Late reference results used in sampling order keep the guarantee | eprocess.run_av_labelled_delayed; test_delayed_results_in_order_equal_undelayed_and_shift; tables/table_x_delay.csv | identical wealth path; boundary FA ≤ 0.8 % per unit | Supported (proof by construction + simulation; exploratory D19) |
| The monitor cannot separate reference-lab noise from calibration failure | tables/table_x_refnoise.csv | k = 1: exceedance 18.7 %, alarms 36.4 %; ≤ 0.5 % where exceedance ≤ p0 | Supported (exploratory D20) |
| avopv_monitor.py implements the published procedure | test_user_monitor_matches_package; Fig. 8 stream reproduced (alarm 819) | exact match | Supported |

| Corrected routine check valid under normal errors but not on real errors | table_iso_corrected.csv; iso_statistics.json | 3.1 % (ideal) vs 56.5 % (real in-control); SEP test 53.6 %, bias 11.1 % | Supported (exploratory D21) |
| Corrected routine check faster but non-specific | iso_statistics.json | faster in 32/46 harmful; benign alarm 0.33; mango real order 65.5 % | Supported (exploratory D21) |

Claims removed or weakened during review: 'several tens of thousands' → 'between 10,000 and 50,000' (round 9); 'clay and pH' → 'clay' (round 9); abstract condition for the 12/12 result added (round 9). No claim of state-of-the-art accuracy is made.

Round 11: the abstract claim of faster detection than the long-horizon CUSUM now carries its dependence on the discount; 'close to useless' softened to 'of little use'.

Round 12: the AV-U-lab claim moved from exploratory to confirmed (study 2). The conclusions no longer say 'needs prospective confirmation'. The ablation limitation was replaced by an independence limitation.

Round 13: 'confirmed on soil data only' replaced by 'confirmed with three source libraries and two matrices'; the abstract now reports the ISO 12099-type routine check; the bias-chart sentence was dropped from the abstract for length (kept in §4.6).
