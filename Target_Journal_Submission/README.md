# Submission package: Talanta

**Manuscript:** "Anytime-valid ongoing performance verification of multivariate spectroscopic calibrations with a reference-analysis budget"
**Target journal:** *Talanta* (Elsevier). Selection evidence is in `journal_selection/`.
**Status:** see `REVIEW/final_audit.md`. Author details and declarations must be completed before submission.

```
Target_Journal_Submission/
├── manuscript/          manuscript.docx, manuscript.pdf, manuscript.md (generated), manuscript_template.md (source), highlights.md, citation_order.json
├── figures/             fig1–fig9 (PNG 600 dpi + PDF; fig8 = worked example; fig9 = confirmatory evidence), graphical_abstract.png/.pdf (1992 × 796 px)
├── tables/              all result tables (CSV + Markdown), incl. Tables 1–6 sources, sensitivity, review-stage (table_x_*) and study-2 and study-3 replication (table_rep_*, table_rep3_*) analyses
├── cover_letter/        cover_letter.docx / .md (placeholders for author details and disclosure)
├── supplementary/       data_documentation.md; planning_bound.md (derivation S1); literature/ (literature matrix, novelty map, verified_refs.json, verification script)
├── journal_selection/   selected_journal.md, journal_comparison.md, journal_verification.md, evidence/
├── REVIEW/              review_01–17.md, claim_evidence_audit.md, citation_audit.md, rejection_risk_report.md, final_audit.md
├── results/             raw and summary results, statistics.json, metrics.json, manuscript_numbers.json, leakage audit
└── code/                avopv package, experiments (PREREGISTRATION.md, PREREGISTRATION_2.md + replication_units.csv (study 2), PREREGISTRATION_3.md + replication3_units.csv (study 3), DEVIATIONS.md, review_additions.py, replication.py, replication3.py, iso_corrected.py), scripts/build_replication.py, build_replication3.py, analysis scripts, run_all.py, tests
```

## Rebuild everything
```bash
cd code
pip install -r requirements.txt
python run_all.py --mode full --download     # data, scenarios, experiments, study-2 and study-3 replications, statistics, figures
python analysis/manuscript_numbers.py        # extract every number quoted in the paper
python analysis/build_manuscript.py          # manuscript.md / .docx / .pdf (needs pandoc and Node Playwright for the PDF)
python analysis/build_supplement.py          # supplementary_material.md / .docx / .pdf (Notes S1–S5, Tables S1–S17)
python analysis/check_submission.py          # manuscript/submission_checklist.md (format checks from the built files)
```
`--download` fetches about 2.5 GB of public data and checks every file against `code/data/checksums.json` (31 files). The study-1 monitoring experiments took about 10 min on four CPU cores; calibration builds and the two replications add to this, and each run writes its step timings to `results/run_info_*.json`.

The DOCX/PDF builds need pandoc (3.1.3 used) and Node.js with Playwright (22.24 / 1.63 used); everything else is in `requirements.txt`.

`python run_all.py --mode quick` is a smoke test (about 6 min) and writes only to `results/quick_run/`.

## Using AV-OPV in a laboratory
`code/avopv_monitor.py` implements the recommended procedure (uniform random selection, bet on referenced samples):

```bash
python avopv_monitor.py plan --p0 0.10 --p1 0.30 --alpha 0.05 --budget 0.05
python avopv_monitor.py draw --n 2000 --budget 0.05 --seed 12345 --out schedule.csv
python avopv_monitor.py update --data results.csv --lam 20.4 --p0 0.10 --alpha 0.05 --out monitor.csv
```
`results.csv` has columns `sample, prediction, reference` (reference empty when not selected). Use late reference results in sampling order.
