# Final audit and readiness decision

## Consistency audit
- Every number in manuscript.md is generated (values from from results/manuscript_numbers.json; the build fails on a missing key). Remaining literal numbers are design constants or section numbers (checked in review round 9).
- Figures are produced by code/analysis/make_figures.py from the same result files. The graphical abstract reads its numbers from tables/table_long_horizon_pooled.csv.
- Tables 1–6 are generated from results/scenarios.csv, tables/table_main_tests.csv, tables/table_ablation.csv, table_x_ablation_all*.csv, table_x_*.csv results/replication_statistics.json and results/replication3_statistics.json.
- Abstract 248 words; 5 highlights ≤ 85 characters; 6 keywords; 57 references, all verified (citation_audit.md).
- Hypotheses H1–H4: each outcome is reported as pre-registered, including the negative H2 at b = 0.05.
- Review round 11 (review_11.md) added two baselines, the registered discount, real chronological order, a planning bound and a pool-size sensitivity analysis. All are labelled exploratory (D10–D14). The γ = 0.98 result weakens a headline claim, and this is stated in the abstract.
- Abstract 248 words; Fig. 7 and Table 4 added and cited.
- Review round 12 (review_12.md): second pre-registration (PREREGISTRATION_2.md, commit 7a3bc21, pushed before any new calibration was built); 40 new units; C1–C3 confirmed, S2 negative, S1 not significant per calibration (all reported). Ablation on 19 units, AV-A-lab, worked example (Fig. 8), cluster sensitivity (D17). Abstract 250 words; highlights 70–76 characters; Figs 1–8 cited in order; Tables 1–5 cited.
- Review round 13 (review_13.md): third pre-registration (PREREGISTRATION_3.md, commit fa587d9, pushed before building); 70 new units (46 soil from LUCAS/ICRAF sources, 24 mango); D1–D3 and S4 confirmed; ISO 12099-type routine check added (B10); mango real-order analysis with exploratory stratification (D18). Abstract 248 words; Figs 1–9 and Tables 1–6 cited in order; 59 references verified; data checksums 31/31.

## Reproducibility audit
- `python code/run_all.py --mode quick --skip-build`: completed in 5 min 37 s on 24 Dec 2026 (including the review-stage experiments and the study-2 and study-3 replications), writing only to results/quick_run/ (full results untouched).
- Study-2 bundles: `build_replication.py --quick` rebuilt the first calibration pair byte-identically (MD5 of R12, R24, R34, R39 unchanged); `build_replication3.py --quick [--mango]` likewise (T01–T05, T47, T70 unchanged).
- `pytest code/tests`: 16 passed.
- Bundle rebuild is deterministic (λ within 1e-13, identical exceedance indicators).
- Data: 30 files with SHA-256 checksums (code/data/checksums.json); `download_data.py --verify-only` passed.
- Seeds: master seed 20261223 fixed in the pre-registration commit before any result. Stream seeds are derived deterministically; no seed selection.

## Items the authors must complete (cannot be done by the agent)
1. Author names, affiliations, ORCID iDs, corresponding author, CRediT roles, funding, acknowledgements.
2. Self-citation: confirm whether any author wrote Talanta 314 (2027) 130941 and complete the disclosure in the cover letter.
3. Review and confirm the generative-AI declaration wording.
4. Suggested reviewers.
5. Read the whole manuscript and approve every claim (author responsibility).

## Decision

**READY for submission, conditional on items 1–5 above.** These are authorship and declaration items that only the authors can supply. The scientific content, statistics, figures, tables, references and reproducibility package are complete and audited. No further experiments are required for submission. Every rejection risk that additional analysis on the available public data could address has been addressed (review_11.md, review_12.md). The remaining risks are author items, the journal's acceptance time and editorial judgement.
- Review round 14 (review_14.md): late reference results (Exp-X6, D19) and reference-laboratory noise (Exp-X7, D20) on the study-1 units; user-facing `avopv_monitor.py` (tested; reproduces Fig. 8); graphical abstract regenerated from result files. Earlier manuscript numbers unchanged (checked by script).
- Review round 15 (review_15.md): multiplicity-corrected ISO 12099-type check (D21) on the registered study-3 streams; stored results reproduced exactly (results/iso_check.json).
- Review round 16 (review_16.md): full read-through; two credibility errors fixed (mango data described as excluded; 'prospectively'); generated Supplementary material (Notes S1–S4, Tables S1–S17, all cited in order); generated submission checklist (21 pass, 0 fail, 5 author items); figure-order regression from round 14 fixed.
- Review round 17 (review_17.md): main text 9,141 → 8,477 words by moving secondary results verbatim to Note S5; checklist extended (abstract and highlight numbers supported in the body; length); 24 checks pass.
