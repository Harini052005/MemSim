# Module 5: `evaluation/` (`bdoc/evaluation_README.md`)

**Status:** Completed and tested (2026-12-16)  
**Source location:** `backend/src/memsim/evaluation/`  
**Tests:** `backend/tests/test_evaluation.py` (`6` new tests; `43` total passing across Modules 1–5 via `python -m unittest discover -s backend/tests -v`)

---

## 1. Purpose
Implements fitted/posterior predictive checks (`predictive_checks.py`) and quantitative experimental distinguishability metrics (`metrics.py`) across condition grids, explicitly flagging limitations and avoiding unsupported "optimal design" claims.

---

## 2. Files Created
- `backend/src/memsim/evaluation/predictive_checks.py`:
  - `PredictiveCheckResult` — condition-level observed vs. predicted accuracy, 95% simulated predictive intervals (`ci_95_low`, `ci_95_high`, `within_95_pi`), `calibration_coverage`, `mae`, `rmse`, `brier_score`, `mean_log_loss`.
  - `run_predictive_check()` & `compare_predictive_checks()` — deterministic replicated simulations per experimental cell.
- `backend/src/memsim/evaluation/metrics.py`:
  - `bernoulli_jsd()` — symmetric Bernoulli Jensen–Shannon divergence in bits (`[0, 1]`).
  - `DistinguishabilityResult` & `evaluate_distinguishability()` — computes pairwise absolute differences, pairwise JSDs, `min_pairwise_jsd`, `overlapping_conditions`, `separating_conditions`, `pairwise_summary`, and explicit `limitations`.
- `backend/src/memsim/evaluation/__init__.py` — exports public evaluation APIs.

---

## 3. Verification Summary
- All 6 new tests in `backend/tests/test_evaluation.py` (and all 43 tests across Modules 1–5) passed in `6.312s`.
- Verified: calibrated predictive checks ($\ge 75\%$ 95%-PI coverage on synthetic data from true parameters), deterministic reproducibility, JSD symmetry/bounds, and clear separation between overlapping (`ltm_strength == 0.0`) and separating conditions.
