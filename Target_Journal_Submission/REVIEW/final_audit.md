# Final audit and readiness decision

## Consistency audit
- Every number in manuscript.md is generated (values from from results/manuscript_numbers.json; the build fails on a missing key). Remaining literal numbers are design constants or section numbers (checked in review round 9).
- Figures are produced by code/analysis/make_figures.py from the same result files. The graphical abstract reads its numbers from tables/table_long_horizon_pooled.csv.
- Tables 1–4 are generated from results/scenarios.csv, tables/table_main_tests.csv and tables/table_ablation.csv.
- Abstract 248 words; 5 highlights ≤ 85 characters; 6 keywords; 57 references, all verified (citation_audit.md).
- Hypotheses H1–H4: each outcome is reported as pre-registered, including the negative H2 at b = 0.05.
- Review round 11 (review_11.md) added two baselines, the registered discount, real chronological order, a planning bound and a pool-size sensitivity analysis. All are labelled exploratory (D10–D14). The γ = 0.98 result weakens a headline claim, and this is stated in the abstract.
- Abstract 248 words; Fig. 7 and Table 4 added and cited.

## Reproducibility audit
- `python code/run_all.py --mode quick --skip-build`: completed in 1 min 37 s on 23 Dec 2026 (including the review-stage experiments), writing only to results/quick_run/ (full results untouched).
- `pytest code/tests`: 10 passed.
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

**READY for submission, conditional on items 1–5 above.** These are authorship and declaration items that only the authors can supply. The scientific content, statistics, figures, tables, references and reproducibility package are complete and audited. No further experiments are required for submission. Every rejection risk that additional analysis could address has been addressed (review_11.md). The remaining risks are author items, the journal's acceptance time and editorial judgement.
