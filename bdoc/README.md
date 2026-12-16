# Backend Documentation (`bdoc/`)

> **Current Phase:** Milestone 0 — Repository & Research Audit (skeleton only; no model equations or API endpoints implemented yet).

---

## 1. Purpose & Build Order
Per `rules.md`, the backend (`backend/`) must be **designed, implemented, tested, and completed first** before any frontend work begins. Once frontend development starts, `backend/` is frozen unless explicitly approved by the user.

---

## 2. Environment & Packaging
- **Observed local Python version:** `3.13.2`
- **Package definition:** `backend/pyproject.toml` (`requires-python = ">=3.11"`, package name `memsim`, version `0.1.0`)
- **Core scientific dependencies:** `numpy`, `scipy`, `pandas`, `matplotlib`, `pyyaml`, `pytest` (dev)
- **HTTP API framework:** **FastAPI** (confirmed by user; will live under `backend/src/memsim/api/` once core scientific modules are complete).
- **Primary modelled WM paradigm (v1):** **Visual change detection / colour–object binding** (confirmed by user).

---

## 3. Planned Backend Module Map (`backend/src/memsim/`)

| Module | Responsibility | Current Status |
|---|---|---|
| 1. `models/` | Shared base model interface + boosting, chunking, offloading models | **Completed** (`bdoc/models_README.md`, 12/12 unit tests passing) |
| 2. `simulation/` | Reproducible trial-level simulator and experimental condition sweeps | **Completed** (`bdoc/simulation_README.md`, 11/11 unit tests passing; 23/23 total) |
| 3. `fitting/` | Likelihood computation, parameter estimation, model comparison | **Completed** (`bdoc/fitting_README.md`, 8/8 unit tests passing; 31/31 total) |
| 4. `recovery/` | Parameter-recovery and model-recovery pipelines | Next up (Milestone 4) |
| 5. `evaluation/` | Predictive checks and evaluation metrics | Planned |
| 6. `data/` | Dataset schemas and loaders (gated by `docs/dataset_audit.md`) | Planned (Gated) |
| 7. `reporting/` | Reproducible figure and table generation | Planned |
| 8. `api/` | FastAPI HTTP layer exposing tested `memsim` workflows to `frontend/` | Planned (Final backend module) |

---

## 4. Module Update Log
- **2026-12-16 (Milestone 0):** Created `backend/` directory skeleton, `pyproject.toml`, `requirements.txt`, `configs/default.yaml`, package `__init__.py` stubs, and `data/README.md`. No scientific logic or endpoints implemented yet.
- **2026-12-16 (Module 1 — `models/`):** Implemented `BaseWMModel`, input/parameter validation, `BoostingModel`, `ChunkingModel`, `OffloadingModel`, and `MODEL_REGISTRY` with 12 passing tests in `backend/tests/test_models.py`. Added `bdoc/models_README.md`.
- **2026-12-16 (Module 2 — `simulation/`):** Implemented `TrialDesignConfig`, `build_trial_table()`, `simulate_dataset()`, `simulate_multi_subject()`, `sweep_model_predictions()`, and `summarize_prediction_spread()` with 11 passing tests in `backend/tests/test_simulation.py` (23/23 total). Added `bdoc/simulation_README.md`.
- **2026-12-16 (Module 3 — `fitting/`):** Implemented `negative_log_likelihood()`, `compute_information_criteria()`, `estimate_parameter_se()`, `fit_model()`, `cross_validate_model()`, and `compare_models()` with 8 passing tests in `backend/tests/test_fitting.py` (31/31 total). Added `bdoc/fitting_README.md`.
