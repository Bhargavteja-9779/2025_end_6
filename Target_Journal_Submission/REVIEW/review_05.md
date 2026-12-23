# Review round 5 — Reviewer E (reproducibility and open science)

**Recommendation before revision:** minor revision

| # | Comment | Response | Change |
|---|---|---|---|
| E1 | Can every number be regenerated? | Yes. `run_all.py --mode full` rebuilds the scenarios, runs all experiments, statistics and figures. `analysis/manuscript_numbers.py` extracts all quoted numbers. The manuscript is built from a template that fails on any missing number. | §3.6 states this; code README. |
| E2 | Quick mode must not overwrite full results. | Fixed during development: quick mode writes to results/quick_run/. | utils.py, run_all.py. |
| E3 | Report software versions, hardware and run time. | requirements.txt pins versions; hardware.json is written by run_all; run time in §3.6. | §3.6. |
| E4 | Are the data downloadable and checksummed? | download_data.py with SHA-256 for 30 files; verified 30/30. | Data availability statement updated with the bucket URL. |
| E5 | Pre-registration timing must be verifiable. | Commit 0cf2158 (pre-registration) precedes every monitoring result; deviations D1–D9 have timing notes. | No change. |
| E6 | Rebuilding the bundles is deterministic? | Verified: λ agrees to ~1e-13 and exceedance indicators are identical. | README. |
