# Module 4: `recovery/` (`bdoc/recovery_README.md`)

**Status:** Completed and tested (2026-12-16)  
**Source location:** `backend/src/memsim/recovery/`  
**Tests:** `backend/tests/test_recovery.py` (`6` new tests; `37` total passing across Modules 1–4 via `python -m unittest discover -s backend/tests -v`)

---

## 1. Purpose
Implements repeated **parameter-recovery** and **model-recovery** pipelines using deterministic `SeedSequence` child seeds, computing bias/RMSE/correlation, parameter trade-off correlations, confusion matrices (including explicit `"inconclusive"` outcomes), and inversion matrices.

---

## 2. Files Created
- `backend/src/memsim/recovery/parameter_recovery.py`:
  - `sample_parameter_sets()` — samples valid parameters inside model bounds or custom sub-ranges.
  - `ParameterRecoveryResult` — holds `runs_df`, `summary_df`, `estimate_correlation_matrix`, `convergence_rate`, `any_boundary_hit_rate`, `n_runs`, `seed`.
  - `run_parameter_recovery()` — runs repeated simulations + MLE fits and computes bias, MAE, RMSE, Pearson $r$, Spearman $\rho$, boundary-hit rate, and parameter-estimate trade-off correlations.
- `backend/src/memsim/recovery/model_recovery.py`:
  - `INCONCLUSIVE_LABEL = "inconclusive"`
  - `ModelRecoveryResult` — holds `runs_df`, `confusion_matrix` (`generating_model` $\times$ `[models..., "inconclusive"]`), `confusion_proportions`, `inversion_matrix` ($P(\text{generating} \mid \text{selected})$), `per_model_summary`, and overall recovery/inconclusive/misclassification rates.
  - `run_model_recovery()` — simulates datasets per generating model and evaluates recovery via `compare_models()`.
- `backend/src/memsim/recovery/__init__.py` — exports public recovery APIs.

---

## 3. Verification Summary
- All 6 new tests in `backend/tests/test_recovery.py` (and all 37 tests across Modules 1–4) passed in `6.317s`.
- Verified: bounded parameter sampling, deterministic repeated parameter recovery, confusion + inversion matrix shapes and probability invariants, and `100%` inconclusive reporting when `ltm_strength == 0.0`.
