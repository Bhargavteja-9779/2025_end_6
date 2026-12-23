# Submission package: Talanta

**Manuscript:** "Anytime-valid ongoing performance verification of multivariate spectroscopic calibrations with a reference-analysis budget"
**Target journal:** *Talanta* (Elsevier). Selection evidence is in `journal_selection/`.
**Status:** see `REVIEW/final_audit.md`. Author details and declarations must be completed before submission.

```
Target_Journal_Submission/
├── manuscript/          manuscript.docx, manuscript.pdf, manuscript.md (generated), manuscript_template.md (source), highlights.md, citation_order.json
├── figures/             fig1–fig7 (PNG 600 dpi + PDF), graphical_abstract.png/.pdf (1992 × 796 px)
├── tables/              all result tables (CSV + Markdown), incl. Tables 1–4 sources, sensitivity and review-stage (table_x_*) analyses
├── cover_letter/        cover_letter.docx / .md (placeholders for author details and disclosure)
├── supplementary/       data_documentation.md; planning_bound.md (derivation S1); literature/ (literature matrix, novelty map, verified_refs.json, verification script)
├── journal_selection/   selected_journal.md, journal_comparison.md, journal_verification.md, evidence/
├── REVIEW/              review_01–11.md, claim_evidence_audit.md, citation_audit.md, rejection_risk_report.md, final_audit.md
├── results/             raw and summary results, statistics.json, metrics.json, manuscript_numbers.json, leakage audit
└── code/                avopv package, experiments (PREREGISTRATION.md, DEVIATIONS.md, review_additions.py), analysis scripts, run_all.py, tests
```

## Rebuild everything
```bash
cd code
pip install -r requirements.txt
python run_all.py --mode full --download     # data, scenarios, experiments, statistics, figures
python analysis/manuscript_numbers.py        # extract every number quoted in the paper
python analysis/build_manuscript.py          # manuscript.md / .docx / .pdf (needs pandoc and Node Playwright for the PDF)
```
`python run_all.py --mode quick` is a smoke test (about 1–3 min) and writes only to `results/quick_run/`.
