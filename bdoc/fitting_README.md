# Module 3: `fitting/` (`bdoc/fitting_README.md`)

**Status:** Completed and tested (2026-12-16)  
**Source location:** `backend/src/memsim/fitting/`  
**Tests:** `backend/tests/test_fitting.py` (`8` new tests; `31` total passing across Modules 1–3 via `python -m unittest discover -s backend/tests -v`)

---

## 1. Purpose
Implements likelihood evaluation, multi-start bounded Maximum Likelihood Estimation (MLE) with explicit diagnostics, out-of-sample stratified K-fold cross-validation, and model comparison with transparent inconclusive gating.

---

## 2. Files Created
- `backend/src/memsim/fitting/likelihoods.py`:
  - `negative_log_likelihood()` — total negative Bernoulli log-likelihood for minimization.
  - `compute_information_criteria()` — computes `aic`, `bic`, and `aicc`.
  - `estimate_parameter_se()` — finite-difference Hessian SE estimator (returns `NaN`s and `hessian_invertible=False` on boundary hits or ill-conditioned Hessians).
- `backend/src/memsim/fitting/optimise.py`:
  - `FitResult` — stores fitted parameters, SEs, LL/NLL, AIC/BIC/AICc, convergence status, restart spread, boundary hits, Hessian flag, warnings, and seed.
  - `fit_model()` — deterministic multi-start `L-BFGS-B` optimizer recording all diagnostic warnings transparently.
- `backend/src/memsim/fitting/comparison.py`:
  - `cross_validate_model()` — deterministic stratified K-fold out-of-sample predictive log-likelihood.
  - `ModelComparisonResult` & `compare_models()` — compares candidate models using AIC/BIC + weights + CV log-likelihood, explicitly setting `is_inconclusive=True` and `selected_model=None` when convergence fails or the runner-up margin is below threshold.
- `backend/src/memsim/fitting/__init__.py` — exports public fitting APIs.

---

## 3. Verification Summary
- All 8 new tests in `backend/tests/test_fitting.py` (and all 31 tests across Modules 1–3) passed in `2.058s`.
- Verified: exact AIC/BIC/AICc calculations, parameter recovery on multi-condition synthetic data, boundary-hit warning logging, identification of separable generating models via CV + BIC, and honest `is_inconclusive=True` reporting on indistinguishable data (`ltm_strength = 0.0`).
