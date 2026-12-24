# Review round 15 (after round 14): is the ISO 12099-type baseline a straw man?

Simulated reviewers: R1, chemometrician who writes ISO 12099 routine-check SOPs; R2, sequential statistics; R3, editor.

| # | Issue raised | Severity | Action taken | Evidence | Status |
|---|---|---|---|---|---|
| I1 | (R1, R2) B10 repeats an uncorrected test after every 20 references; nobody expects that to stay at 5 %. The 92.6 % is a straw man. | Major | B10-spend: alpha spending alpha_k = 6 alpha/(pi^2 k^2) over checks, split between bias and SEP tests (exploratory D21), on the registered study-3 streams (reproduction of stored results exact). | tables/table_iso_corrected.csv; results/iso_statistics.json; §4.8 | **Resolved, and the answer is informative.** Under normal errors B10-spend is valid (3.1 %, 4,000 streams); uncorrected 98.8 %. On real in-control data it still alarms in 56.5 % of 20,000-sample deployments, although all 12 in-domain pools meet the requirement. |
| I2 | (R2) Which part of the check fails, and why? | Major | Bias test and SEP test run separately; per-pool shift diagnostics (bias, SEP ratio, kurtosis). | tables/table_iso_pools.csv | **Resolved.** SEP F-test 53.6 %, bias test 11.1 %. Pools with heavy-tailed errors (excess kurtosis 17–74) alarm in 95–100 %, even with SEP ratio 0.95; the F-test assumes normality. |
| I3 | (R1) The corrected check is faster in harmful units, so it may still be preferable. | Major | Paired comparison and specificity reported. | iso_statistics.json | **Reported honestly.** B10-spend faster than AV-U-lab in 32 of 46 harmful units (mean RMD 538 vs 922) but alarm probability 0.33 in benign units and 65.5 % of real-order mango windows. It tests "unchanged since validation"; AV-OPV tests "fit for purpose". Recommendation 5 rewritten. |

## Remaining
- Same as review_14.md (prospective deployment, length, author items, journal timing).
