# Module 8: `api/` (`bdoc/api_README.md`)

**Status:** Completed and tested (2026-12-16)  
**Source location:** `backend/src/memsim/api/`  
**Tests:** `backend/tests/test_api.py` (`4` new API tests; `53` total passing via `pytest` across all 8 backend modules)

---

## 1. Purpose
Exposes all tested MemSim scientific workflows (Modules 1–7) over HTTP/JSON via FastAPI for the future Module 9 React + Vite + Tailwind CSS frontend.

---

## 2. Files Created
- `backend/src/memsim/api/schemas.py` — Pydantic v2 request schemas (`TrialDesignPayload`, `SimulationRequest`, `SweepRequest`, `CompareModelsRequest`, `ParameterRecoveryRequest`, `ModelRecoveryRequest`, `DistinguishabilityRequest`, `ExportReportRequest`) and `to_json_safe()` (converts NumPy/Pandas types and non-finite `NaN`/`Inf` floats safely to JSON `null`).
- `backend/src/memsim/api/routes.py` — `/api/v1` router mapping domain validation errors cleanly to HTTP `400`, enforcing empirical dataset gating (`audit_status == "approved_in_audit"`), and guarding `output_subdir` against path traversal.
- `backend/src/memsim/api/app.py` — `create_app()` and module-level `app` with CORS enabled for `localhost:5173` / `127.0.0.1:5173` / `localhost:3000`.
- `backend/src/memsim/api/__init__.py` — exports `app` and `create_app`.

---

## 3. Endpoint Catalog (`/api/v1`)
| Method & Path | Backing Module(s) | Purpose |
|---|---|---|
| `GET /api/v1/health` | `models/` | Service status, version, registered models |
| `GET /api/v1/models` | `models/` | Parameter names, bounds, defaults, descriptions |
| `POST /api/v1/simulate` | `simulation/` | Reproducible synthetic dataset + condition summary |
| `POST /api/v1/sweep` | `simulation/` | Deterministic predictions & pairwise spread |
| `POST /api/v1/compare` | `data/`, `fitting/`, `evaluation/` | Fit models, CV, predictive checks, inconclusive status |
| `POST /api/v1/recovery/parameters` | `recovery/` | Repeated parameter-recovery metrics & correlations |
| `POST /api/v1/recovery/models` | `recovery/` | Confusion matrix (`+ inconclusive`) & inversion matrix |
| `POST /api/v1/distinguishability` | `evaluation/` | Pairwise JSD/diff condition sweep & limitations |
| `POST /api/v1/reproducibility/manifest` | `reporting/` | Runtime versions, seed, dataset audit summary |
| `POST /api/v1/report/export` | `reporting/` | Export CSVs, PNGs, and `run_manifest.json` |

---

## 4. Running Locally
From `MemSim/backend`:
```powershell
uvicorn memsim.api.app:app --reload --port 8000
```

## 5. Verification Summary
- All **53 tests** across Modules 1–8 passed (`python -m pytest "e:\PG-Academic\MAJOR PROJECT\MemSim\backend\tests" -c "e:\PG-Academic\MAJOR PROJECT\MemSim\backend\pyproject.toml" -v` → `53 passed in 16.93s`).
- Verified: all 10 endpoints, invalid model `400`, unverified empirical gate `400`, path traversal `400`, and artifact export cleanup.
