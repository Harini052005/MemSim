# MemSim

**Working title:** MemSim: A Reproducible Computational Framework for Testing Competing Accounts of Working Memory–Long-Term Memory Interaction

> **Status:** **All 9 modules complete and verified** (`backend/`: `53/53` `pytest` passing; `frontend/`: React + Vite + Tailwind CSS production build passing with zero inline CSS).

---

## Overview

Working Memory (WM) performance improves when information is supported by Long-Term Memory (LTM), yet competing theoretical accounts can predict overlapping behavioural accuracy under standard task conditions:

1. **Boosting:** LTM strengthens or enhances active WM retrieval fidelity without reducing active WM slot load.
2. **Chunking:** Multi-element LTM associations (`chunk_size >= 2`) compress active WM load into fewer pointers while remaining bounded by WM capacity $K$.
3. **Offloading:** LTM-supported items bypass active WM storage into a passive-yet-accessible state, freeing WM capacity for concurrent novel items even when `chunk_size = 1`.

**Central Research Question (RQ1):** *Under which combinations of task conditions and observed measures can boosting, chunking, and offloading accounts be reliably distinguished—and when are they empirically or mathematically indistinguishable?*

MemSim v1 focuses on **visual working memory $m$-AFC / colour–object binding** tasks with an equal 3-parameter budget per model (`capacity`, `baseline_fidelity`, and one mechanism-specific LTM parameter) and treats transparent **"Inconclusive"** outcomes as valid scientific results.

---

## 9-Module Architecture

### Backend (`backend/` — Modules 1–8)
| Module | Package | Purpose | Docs |
|---|---|---|---|
| 1 | `memsim.models` | Shared `BaseWMModel`, validation, `BoostingModel`, `ChunkingModel`, `OffloadingModel` | [bdoc/models_README.md](bdoc/models_README.md) |
| 2 | `memsim.simulation` | Deterministic trial-level simulator (`numpy.random.Generator`) & condition sweeps | [bdoc/simulation_README.md](bdoc/simulation_README.md) |
| 3 | `memsim.fitting` | Multi-start MLE (`L-BFGS-B`), Hessian SEs, AIC/BIC, stratified CV, inconclusive gating | [bdoc/fitting_README.md](bdoc/fitting_README.md) |
| 4 | `memsim.recovery` | Repeated parameter recovery & model recovery confusion/inversion matrices | [bdoc/recovery_README.md](bdoc/recovery_README.md) |
| 5 | `memsim.evaluation` | Calibrated predictive checks & Bernoulli JSD distinguishability metrics | [bdoc/evaluation_README.md](bdoc/evaluation_README.md) |
| 6 | `memsim.data` | Trial-level schemas, PII rejection, CSV/JSON loaders & empirical audit gate | [bdoc/data_README.md](bdoc/data_README.md) |
| 7 | `memsim.reporting` | Reproducible Matplotlib PNG figures, CSV exports & `run_manifest.json` | [bdoc/reporting_README.md](bdoc/reporting_README.md) |
| 8 | `memsim.api` | FastAPI `/api/v1` REST endpoints with OpenAPI docs & CORS support | [bdoc/api_README.md](bdoc/api_README.md) |

### Frontend (`frontend/` — Module 9)
Built with **React 19 + TypeScript + Vite 7 + Tailwind CSS v4** (zero inline CSS, Color Hunt palette `#F4BAA3`, `#F4F0E2`, `#A6C8E2`, `#619DC6`), exposing 6 responsive views:
- **Overview**, **Model Simulator**, **Model Comparison**, **Recovery Analysis**, **Design Explorer**, and **Data & Reproducibility**.
- Documentation: [fdoc/frontend_README.md](fdoc/frontend_README.md) and [fdoc/README.md](fdoc/README.md).

---

## Repository Structure

```text
MemSim/
├── MemSim_Project_Specification.md   # Scientific guardrails & project specification
├── rules.md                          # Workflow, backend-first, Tailwind, bdoc/fdoc, manual-Git rules
├── docs/                             # Literature audit, model spec, dataset audit, methodology, decisions log
├── bdoc/                             # Backend module & API documentation
├── fdoc/                             # Frontend component, Tailwind & API-contract documentation
├── backend/                          # Python 3.13.2 (requires >=3.11) core package, FastAPI, tests, examples
└── frontend/                         # React + Vite + Tailwind CSS research dashboard
```

---

## Quick Start

### Prerequisites
- Python `>= 3.11` (verified on Python `3.13.2`)
- Node.js & npm (verified on Node `v24.14.1`, npm `11.11.0`)

### 1. Install Dependencies (One-Time Setup)
From `MemSim/backend`:
```powershell
python -m pip install -r requirements.txt
python -m pip install --no-build-isolation --no-deps -e .
```
From `MemSim/frontend`:
```powershell
npm install
```

### 2. Run Backend & Frontend Locally
Terminal 1 — start FastAPI backend (from `MemSim/backend`):
```powershell
uvicorn memsim.api.app:app --reload --port 8000
```
*(Interactive API docs available at `http://127.0.0.1:8000/docs`.)*

Terminal 2 — start Vite frontend (from `MemSim/frontend`):
```powershell
npm run dev
```
Open the displayed Vite URL (typically `http://localhost:5173`) in your browser.

---

## Verification & Reproducible Outputs

- **Run full backend test suite (53 tests across Modules 1–8):**
  ```powershell
  # From MemSim/backend
  python -m pytest tests -c pyproject.toml -v
  ```
- **Run reproducible end-to-end CLI benchmark:**
  ```powershell
  # From MemSim/backend
  python examples/basic_model_recovery.py
  ```
  Exports CSV tables, PNG figures, and `run_manifest.json` to `backend/outputs/example_basic_model_recovery/`.
- **Build frontend production bundle:**
  ```powershell
  # From MemSim/frontend
  npm run build
  ```

---

## Scientific Documentation & Scope Notes
- **Literature & Software Audit:** [docs/literature_review.md](docs/literature_review.md)
- **Approved Model Equations:** [docs/model_specification.md](docs/model_specification.md)
- **Candidate Dataset Audit:** [docs/dataset_audit.md](docs/dataset_audit.md) — OpenNeuro `ds006979` and `ds008037` were audited and excluded from LTM–WM comparison because neither manipulates pre-learned LTM associations; MemSim v1 therefore serves as a validated synthetic benchmark with strict gating for any future empirical dataset.
- **Methodology & Decisions:** [docs/methodology.md](docs/methodology.md) and [docs/decisions_log.md](docs/decisions_log.md)
- **Project Rules & Governance:** [MemSim_Project_Specification.md](MemSim_Project_Specification.md) and [rules.md](rules.md)
