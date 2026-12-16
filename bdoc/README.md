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
| `models/` | Shared base model interface + boosting, chunking, offloading models | Milestone 0 stub (no equations yet) |
| `simulation/` | Reproducible trial-level simulator and experimental condition sweeps | Milestone 0 stub |
| `fitting/` | Likelihood computation, parameter estimation, model comparison | Milestone 0 stub |
| `recovery/` | Parameter-recovery and model-recovery pipelines | Milestone 0 stub |
| `evaluation/` | Predictive checks and evaluation metrics | Milestone 0 stub |
| `data/` | Dataset schemas and loaders (gated by `docs/dataset_audit.md`) | Milestone 0 stub |
| `reporting/` | Reproducible figure and table generation | Milestone 0 stub |
| `api/` | Backend HTTP layer exposing tested `memsim` workflows to `frontend/` | Milestone 0 stub |

---

## 4. Module Update Log
- **2026-12-16 (Milestone 0):** Created `backend/` directory skeleton, `pyproject.toml`, `requirements.txt`, `configs/default.yaml`, package `__init__.py` stubs, and `data/README.md`. No scientific logic or endpoints implemented yet.
