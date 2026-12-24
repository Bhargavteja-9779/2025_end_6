# Rejection-risk report (Talanta), after review round 17

| Risk | Status after round 12 | Residual |
|---|---|---|
| "Statistics, not analytical chemistry" (desk rejection) | Addressed: OPV framing (USP <1220>/ICH Q14); total-error limits; planning rule for reference analyses (§2.5, Fig. 7a); worked example on a real stream (Fig. 8); real scan-date deployments; ISO 12099 comparison; practical recommendations. | Low–medium. Depends on the editor. |
| Novelty relative to e-process / active-testing literature | Differences stated (§1). The closest prior method (Podkopaev–Ramdas risk tracking) was implemented and beaten in 19/19 (study 1) and 28/29 (study 2, pre-registered) harmful units. | Low–medium. |
| Best variant found post hoc (forking paths) | **Removed**: second pre-registration (commit 7a3bc21) before building 40 new units; C1–C3 confirmed. | Low. |
| Generalisation (sources, matrices) | **Removed**: study 2 (40 KSSL-source units) and study 3 (46 LUCAS/ICRAF-source units and 24 mango season × instrument units), both pre-registered; 70 of 75 harmful units faster, none slower. | Low: archival data only; one fruit data set. |
| Non-independent units | **Removed**: cluster-level tests post hoc in study 2 and pre-registered in study 3 (21/21 clusters). The secondary AV-A claim is not significant per calibration (study 2), and this is stated. | Low. |
| Practical deployment (late results, noisy reference lab, no usable tool) | **Removed/addressed** in round 14: guarantee unchanged with late results used in order (Exp-X6); reference-lab noise quantified and recommendation added (Exp-X7); tested `avopv_monitor.py`. | Low. |
| Length (now 8,477 words, 6 tables, 9 figures) | Round 17 moved secondary results verbatim to Note S5; main text −664 words with no result removed. Further cuts (e.g. §4.6) possible on the editor's request. | Low. |
| Internal inconsistencies / desk-reject on format | **Removed** in round 16: full read-through (mango-exclusion sentence, 'prospectively', ordering, formats) and an automated submission checklist (21/21 checks pass). | Low. |
| ISO 12099-type baseline is a straw man (uncorrected) | **Removed** in round 15: multiplicity-corrected check B10-spend, valid under normal errors (3.1 %) but 56.5 % false alarms on real in-control data because the SEP F-test reacts to heavy-tailed errors; faster in 32/46 harmful units, reported. | Low. |
| No practitioner (ISO 12099) baseline | **Removed**: B10 routine check, pre-registered; 92.6 % false alarms over 20,000 in-control samples; 0.69 alarm probability in benign units. | Low. |
| Real time order on one library only | **Removed**: second data set (mango, real scan dates). Local lot effects found and reported; e-process alarms only where H0 is locally violated (exploratory stratification D18). | Low–medium: the stratification is post hoc. |
| Ablation too small | **Removed**: 19-unit ablation; most component effects significant after Holm. | Low. |
| Bias chart (ISO 12099) faster | Reported, with its non-specificity (0.77 in benign S11; 0.16 mean over 11 benign study-2 units; 18.1 % in real-order in-control windows). | Low–medium: a reviewer may value bias detection more than total error. |
| Speed claim of the registered monitor (AV-A) depends on tuning | Disclosed in the abstract. The recommendation is now the confirmed AV-U-lab. | Low. |
| Slower than charts with a known horizon | Reported as the price of horizon-free validity; confirmed again in study 2 (oracle CUSUM faster in 29/29). | Low. |
| H2 and S2 negative (diagnostic-guided sampling) | Reported, with an explanation. | Low. Honest negatives are usually accepted. |
| Deviations (14 + 4 additions) | All documented with timing (DEVIATIONS.md); exploratory work labelled; three pre-registrations with commit times. | Low. |
| Self-citation / overlap with Talanta 314 (2027) 130941 | Placeholder in the cover letter. | **Authors must resolve.** |
| Acceptance within 72 days | Cannot be controlled. Journal median 71 d; topic-matched median 74 d; 47 % ≤ 72 d. | High uncertainty. |
| Missing author details / declarations | Placeholders. | **Authors must complete.** |

**Overall acceptance estimate (subjective, not a measured quantity):** about 55–70 % after one revision round, conditional on the author items (50–65 % after round 12). The increase comes from the second confirmation with other sources and a fruit matrix and from the ISO 12099-type baseline, which remove the generalisation and practitioner-relevance objections. No journal decision can be guaranteed, and "removing all rejections" is not possible: editorial judgement, reviewer preference and timing remain outside anyone's control. This version removes every risk that further analysis on the available public data could remove. What remains (prospective lab deployment, author items, editorial judgement, timing) cannot be removed by analysis.
