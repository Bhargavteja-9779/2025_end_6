# Review round 16 (after round 15): consistency, supplementary material and submission format

Simulated reviewers: R3, editor (technical check on submission); R1, chemometrics reviewer reading the full text and supplement.

| # | Issue raised | Severity | Action taken | Evidence | Status |
|---|---|---|---|---|---|
| E1 | (R1) §3.1 says the mango data set "was excluded", but study 3 uses it. | Major (credibility) | Sentence corrected: excluded from study 1 because the repository blocked automated download at the time; obtained later and used only in study 3. Mango data providers added to the Acknowledgements (verified author names only). | manuscript §3.1, Acknowledgements | **Resolved.** |
| E2 | (R1) §2.2 says AV-U-lab was "tested prospectively"; all data are archival. | Major (overclaim) | Now "tested in two further pre-registered studies on new data (Sections 3.7 and 3.8)". | §2.2 | **Resolved.** |
| E3 | (R3) The text refers to "the Supplementary material" for derivations, data details and checksums, but no supplementary file existed. | Major | `code/analysis/build_supplement.py` generates Supplementary material (DOCX/PDF, 15 pages) from result files: Notes S1–S4 (planning bounds, data and splits with leakage audit, pre-registrations and full deviation log, monitoring script) and Tables S1–S17. Main text cites specific Notes and Tables; Appendix A statement added. | manuscript/supplementary_material.*; supplement_tables.json | **Resolved.** |
| E4 | (R3) Supplementary tables must be cited, in order. | Minor | Symbolic references ({{TS:name}}) numbered by first citation in both builders; all 17 cited in order (checked). | submission_checklist.md | **Resolved.** |
| E5 | (R3) Fig. 8 was cited in §3.9 before Fig. 2 (introduced in round 14). | Minor | Reference changed to Section 4.6; figure order now checked automatically on every build. | submission_checklist.md | **Resolved.** |
| E6 | (R3) `journal_selection/selected_journal.md` points to `manuscript/submission_checklist.md`, which did not exist. | Minor | `code/analysis/check_submission.py` generates it from the built files: 21 checks pass, 0 fail, 5 items for the authors. | manuscript/submission_checklist.md | **Resolved.** |
| E7 | (R1) Smaller inconsistencies: Exp-X list out of order and missing X6–X7; "power ≤ 0.00"; "92.62 %" to two decimals in the abstract; "as did the bias chart (0.23)" implied equal rates; runtime statement covered study 1 only; one hand-typed unit count. | Minor | All corrected; the unit count now comes from the results (`n_units`). A sweep of Section 4 found no other hand-typed result numbers. | manuscript | **Resolved.** |
| E8 | (R3) Table S4 printed target exceedance rates as 0/1 (one number format for all columns); a wide table was clipped; empty cells showed "nan". | Minor | Per-column number formats, right-aligned numeric columns, "–" for empty cells, transposed Table S16; leakage table regenerated narrower from results/leakage_audit.csv. | supplementary_material.pdf | **Resolved.** |

## Remaining
- Main-text length (≈ 9,100 words); the supplement now allows Section 4.6 to be moved there if the editor asks.
- Author items listed in submission_checklist.md; prospective deployment; journal timing.
