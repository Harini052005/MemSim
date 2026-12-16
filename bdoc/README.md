# Backend Documentation (`bdoc/`)

> **Current Phase:** **All 8 Backend Modules Complete & Verified (53/53 `pytest` passing)** — Ready to freeze `backend/` before starting Module 9 (`frontend/`).

---

## 1. Purpose & Build Order
Per `rules.md`, the backend (`backend/`) must be **designed, implemented, tested, and completed first** before any frontend work begins. Once frontend development starts, `backend/` is frozen unless explicitly approved by the user.

---

## 2. Environment & Packaging
- **Observed local Python version:** `3.13.2`
- **Package definition:** `backend/pyproject.toml` (`requires-python = ">=3.11"`, package name `memsim`, version `0.1.0`)
- **Core scientific dependencies:** `numpy`, `scipy`, `pandas`, `matplotlib`, `pyyaml`, `pytest` (dev)
- **HTTP API framework:** **FastAPI** (`uvicorn[standard]`, `httpx`, `pytest`, `pyyaml` installed globally without venv; `memsim` editable-installed from `backend/`).
- **Primary modelled WM paradigm (v1):** **Visual change detection / colour–object binding** (confirmed by user).

---

## 3. Planned Backend Module Map (`backend/src/memsim/`)

| Module | Responsibility | Current Status |
|---|---|---|
| 1. `models/` | Shared base model interface + boosting, chunking, offloading models | **Completed** (`bdoc/models_README.md`, 12/12 unit tests passing) |
| 2. `simulation/` | Reproducible trial-level simulator and experimental condition sweeps | **Completed** (`bdoc/simulation_README.md`, 11/11 unit tests passing; 23/23 total) |
| 3. `fitting/` | Likelihood computation, parameter estimation, model comparison | **Completed** (`bdoc/fitting_README.md`, 8/8 unit tests passing; 31/31 total) |
| 4. `recovery/` | Parameter-recovery and model-recovery pipelines | **Completed** (`bdoc/recovery_README.md`, 6/6 unit tests passing; 37/37 total) |
| 5. `evaluation/` | Predictive checks and evaluation metrics | **Completed** (`bdoc/evaluation_README.md`, 6/6 unit tests passing; 43/43 total) |
| 6. `data/` | Dataset schemas and loaders (gated by `docs/dataset_audit.md`) | **Completed** (`bdoc/data_README.md`, 4/4 unit tests passing; 47/47 total) |
| 7. `reporting/` | Reproducible figure and table generation | **Completed** (`bdoc/reporting_README.md`, 2/2 unit tests passing; 49/49 total) |
| 8. `api/` | FastAPI HTTP layer exposing tested `memsim` workflows to `frontend/` | **Completed** (`bdoc/api_README.md`, 4/4 API tests passing; **53/53 total**) |

---

## 4. Module Update Log
- **2026-12-16 (Milestone 0):** Created `backend/` directory skeleton, `pyproject.toml`, `requirements.txt`, `configs/default.yaml`, package `__init__.py` stubs, and `data/README.md`. No scientific logic or endpoints implemented yet.
- **2026-12-16 (Module 1 — `models/`):** Implemented `BaseWMModel`, input/parameter validation, `BoostingModel`, `ChunkingModel`, `OffloadingModel`, and `MODEL_REGISTRY` with 12 passing tests in `backend/tests/test_models.py`. Added `bdoc/models_README.md`.
- **2026-12-16 (Module 2 — `simulation/`):** Implemented `TrialDesignConfig`, `build_trial_table()`, `simulate_dataset()`, `simulate_multi_subject()`, `sweep_model_predictions()`, and `summarize_prediction_spread()` with 11 passing tests in `backend/tests/test_simulation.py` (23/23 total). Added `bdoc/simulation_README.md`.
- **2026-12-16 (Module 3 — `fitting/`):** Implemented `negative_log_likelihood()`, `compute_information_criteria()`, `estimate_parameter_se()`, `fit_model()`, `cross_validate_model()`, and `compare_models()` with 8 passing tests in `backend/tests/test_fitting.py` (31/31 total). Added `bdoc/fitting_README.md`.
- **2026-12-16 (Module 4 — `recovery/`):** Implemented `sample_parameter_sets()`, `run_parameter_recovery()`, and `run_model_recovery()` (confusion & inversion matrices with explicit `"inconclusive"` column) with 6 passing tests in `backend/tests/test_recovery.py` (37/37 total). Added `bdoc/recovery_README.md`.
- **2026-12-16 (Module 5 — `evaluation/`):** Implemented `run_predictive_check()`, `compare_predictive_checks()`, `bernoulli_jsd()`, and `evaluate_distinguishability()` with 6 passing tests in `backend/tests/test_evaluation.py` (43/43 total). Added `bdoc/evaluation_README.md`.
- **2026-12-16 (Module 6 — `data/`):** Implemented `DatasetProvenance`, `TrialDataset`, `validate_trial_dataset_frame()`, `save_trial_dataset()`, `load_trial_dataset_csv()`, and `load_simulation_as_dataset()` with 4 passing tests in `backend/tests/test_data_validation.py` (47/47 total). Added `bdoc/data_README.md`.
- **2026-12-16 (Module 7 — `reporting/`):** Implemented `figures.py`, `tables.py`, `export_recovery_report()`, and `examples/basic_model_recovery.py` with 2 passing tests in `backend/tests/test_reporting.py` (49/49 total). Added `bdoc/reporting_README.md`.
- **2026-12-16 (Module 8 — `api/`):** Installed `fastapi`, `uvicorn[standard]`, `httpx`, `pytest`, `pyyaml` and editable `memsim`; implemented `schemas.py`, `routes.py`, `app.py` with 4 passing API tests in `backend/tests/test_api.py` (53/53 `pytest` total). Added `bdoc/api_README.md`.
- **2026-12-16 (Module 9 — `frontend/`):** Built the React + Vite + Tailwind CSS frontend consuming `/api/v1` without modifying any file in the frozen `backend/`. Added `bdoc/frontend_README.md`.
