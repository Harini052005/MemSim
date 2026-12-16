# Module 1: `models/` (`bdoc/models_README.md`)

**Status:** Completed and tested (2026-12-16)  
**Source location:** `backend/src/memsim/models/`  
**Tests:** `backend/tests/test_models.py` (`12` tests passed via `python -m unittest discover -s backend/tests -v`)

---

## 1. Purpose
Implements the three competing generative cognitive process models of Working Memory–Long-Term Memory (WM–LTM) interaction under a unified $m$-AFC visual working-memory interface (approved in `docs/model_specification.md`).

---

## 2. Files Created
- `backend/src/memsim/models/base.py`:
  - `ParameterSpec` — parameter metadata, bounds, and defaults.
  - `ValidatedTrials` & `validate_trials()` — strict boundary validation for trial inputs (`set_size`, `n_ltm`, `ltm_strength`, `chunk_size`, `probe_type`, `n_alternatives`).
  - `validate_observed_responses()` — validates binary (`0`/`1`) response vectors.
  - `slot_maintenance_probability()` — shared discrete-capacity slot rule $\min(1, K / \max(1, N_{\text{eff}}))$.
  - `BaseWMModel` — abstract base class handling `validate_parameters()`, `get_bounds()`, `get_default_parameters()`, `to_vector()`, `from_vector()`, `predict_memory_probability()`, `predict_accuracy()`, `trial_log_likelihood()`, `log_likelihood()`, and deterministic `simulate_trials()` via `numpy.random.Generator`.
- `backend/src/memsim/models/boosting.py` — `BoostingModel` (`capacity`, `baseline_fidelity`, `boost_gain`).
- `backend/src/memsim/models/chunking.py` — `ChunkingModel` (`capacity`, `baseline_fidelity`, `chunk_efficiency`).
- `backend/src/memsim/models/offloading.py` — `OffloadingModel` (`capacity`, `baseline_fidelity`, `offload_prob`).
- `backend/src/memsim/models/__init__.py` — exports all classes/validators, `MODEL_REGISTRY`, and `get_model(name)`.

---

## 3. Parameter Contract (Equal 3-Parameter Budget)
| Model | `name` | Parameter 1 | Parameter 2 | Parameter 3 |
|---|---|---|---|---|
| `BoostingModel` | `"boosting"` | `capacity` `[1.0, 8.0]` | `baseline_fidelity` `[0.05, 0.99]` | `boost_gain` `[0.0, 1.0]` |
| `ChunkingModel` | `"chunking"` | `capacity` `[1.0, 8.0]` | `baseline_fidelity` `[0.05, 0.99]` | `chunk_efficiency` `[0.0, 1.0]` |
| `OffloadingModel` | `"offloading"` | `capacity` `[1.0, 8.0]` | `baseline_fidelity` `[0.05, 0.99]` | `offload_prob` `[0.0, 1.0]` |

---

## 4. Verification Summary
- All 12 unit tests in `backend/tests/test_models.py` passed (`0.178s`), verifying parameter bounds, trial validation, zero-LTM baseline equivalence, boosting zero-spillover, chunking $c_t=1$ collapse vs. $c_t \ge 2$ spillover, offloading overload buffering, likelihood accuracy, and deterministic RNG simulation.
- Note: `pytest` and `pyyaml` are not yet installed in the local Python environment; tests were written `unittest`/`pytest`-compatible and verified with `python -m unittest`.
