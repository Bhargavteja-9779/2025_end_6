# Review round 14 (after round 13): practical-deployment objections

Simulated reviewers: R1, QC manager in an NIR routine laboratory; R2, sequential statistics; R3, editor.

| # | Issue raised | Severity | Action taken | Evidence | Status |
|---|---|---|---|---|---|
| P1 | (R1) Reference results come back days later, not instantly. Does the guarantee survive, and what does it cost? | Major | Exp-X6 (D19): fixed and random turnaround; results used in sampling order (guarantee provably unchanged), and in arrival order for contrast. | tables/table_x_delay.csv; §4.5 | **Resolved.** Boundary false alarms ≤ 0.8 % in every unit and setting. Mean delay 697 → 765 / 1,026 samples (fixed 100 / 500); random turnaround with mean 500: 1,465 in sampling order, 933 in arrival order (the latter needs independence). Recommendation 3 added. |
| P2 | (R1) If the reference laboratory gets worse, the monitor will blame the calibration. | Major | Exp-X7 (D20): reference noise 0.25–1 × validation-error SD. | tables/table_x_refnoise.csv; §4.5 | **Reported as a limitation of the design, with guidance.** Exceedance rose to 18.7 % at k = 1 and AV-U-lab alarmed in 36.4 % of streams; in all 59 unit–noise combinations still at or below p0 it alarmed in ≤ 0.5 %. The monitor tests total error; recommendation 4 (reference-method QC) added. |
| P3 | (R1, R3) A laboratory cannot implement the method from the paper alone. | Minor–major | `avopv_monitor.py`: plan (budget from the KL bound), draw (random schedule with seed), update (CSV in, wealth/anytime p-value/alarm out). Unit-tested against the experiment code; reproduces the Fig. 8 worked example. | code/avopv_monitor.py; tests/test_core.py | **Resolved.** |
| P4 | (R3) The graphical abstract still showed only the study-1 result. | Minor | Regenerated from result files: studies 2–3 (70 of 75 failing units faster, never slower) and the ISO 12099-type check (93 %). | figures/graphical_abstract.png | **Resolved.** |

## Remaining
- Length: about 8,500 words of main text, 6 tables, 9 figures. Talanta sets no hard limit for full-length articles in the Guide for Authors as checked earlier, but an editor may ask to move Sections 4.6 and part of 4.5 to the supplement. This is an editorial choice left to the authors.
- Prospective deployment, author items and journal timing as in review_13.md.
