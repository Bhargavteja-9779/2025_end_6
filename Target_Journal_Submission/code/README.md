# AV-OPV: anytime-valid ongoing performance verification of multivariate calibrations

Code, configuration and pre-registration for the manuscript
*"Anytime-valid ongoing performance verification of spectroscopic calibration models with a reference-analysis budget"*.

## Contents
| Path | What |
|---|---|
| `experiments/PREREGISTRATION.md` | Design, hypotheses and analysis plan, committed before any monitoring result |
| `experiments/DEVIATIONS.md` | Every deviation from the pre-registration (D1–D9), with when and why |
| `config/default.yaml` | All parameters and the single master seed (20261223) |
| `src/avopv/` | Package: preprocessing, data loaders, PLS/HGB calibration, exceedance proxy, scenarios, monitors (`monitoring/eprocess.py` = AV-OPV; `baselines.py` = B1–B7), metrics, statistics, utilities |
| `scripts/download_data.py` | Downloads OSSL v1.3 and the Eigenvector corn and tablet data; verifies SHA-256 (`data/checksums.json`) |
| `scripts/build_scenarios.py` | Fits the calibrations and builds the 21 monitoring units (S01–S15) |
| `scripts/audit_leakage.py` | Split reproduction, site overlap and near-duplicate audit |
| `experiments/exp_design_synthetic.py`, `exp_horizon_synthetic.py` | Synthetic design and horizon studies |
| `experiments/experiments.py` | Real-data experiments Exp-M, -V, -H, -B, -A, -R, -C, -E |
| `analysis/make_statistics.py`, `analysis/make_figures.py` | Pre-registered tests, tables, figures (all manuscript numbers come from these outputs) |
| `tests/` | Unit tests (`python -m pytest -q tests`) |

## Reproduce
```bash
pip install -r requirements.txt
python run_all.py --mode full --download   # data download + full study
python run_all.py --mode quick             # ~3 min pipeline check; writes to results/quick_run/
```
CPU only (4 cores, 16 GB RAM used). GPU is not needed; `utils.detect_hardware()` records the device in `results/hardware.json`.
Bundles rebuilt from the same data reproduce the stored ones (acceptance limits agree to ~1e-13; exceedance indicators identically).

## Using the monitor on your own calibration
```python
from avopv.monitoring.eprocess import run_av
# E: (1, T) 0/1 indicator |prediction - reference| > lambda (only read where a reference is taken)
# g: (1, T) exceedance proxy in (0,1) (any predictable score; validity does not depend on it)
# U: (1, T) uniforms that decide whether a reference analysis is taken (U < pi_t)
res = run_av(E, g, U, p0=0.10, alpha=0.05, b=0.05, policy="adaptive", discount=0.9)
```
In deployment the reference value is only needed when the sampler selects the sample; `E` at other times is never read.

## Licence
Code: MIT. Data: see the original licences (OSSL CC-BY 4.0; Eigenvector data sets as distributed).
