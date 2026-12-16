# Module 9 Integration Record: `frontend/` (`bdoc/frontend_README.md`)

**Backend Status:** Frozen (Modules 1–8 unchanged during Module 9; `53/53` `pytest` passing).  
**Frontend Status:** Completed and verified (`tsc -b && vite build` succeeded in `6.45s`, 2026-12-16).

---

## 1. Backend Freeze Verification
No files inside `backend/` were modified during Module 9 (`frontend/`) implementation, strictly respecting `rules.md` Section 2.

---

## 2. Backend Endpoints Consumed by `frontend/`
- `GET /api/v1/health` & `GET /api/v1/models` → `AppShell.tsx`, `OverviewPage.tsx`, `SimulatorPage.tsx`
- `POST /api/v1/simulate` → `SimulatorPage.tsx`, `ComparisonPage.tsx` (presets)
- `POST /api/v1/compare` → `ComparisonPage.tsx`
- `POST /api/v1/recovery/parameters` & `POST /api/v1/recovery/models` → `RecoveryPage.tsx`
- `POST /api/v1/sweep` & `POST /api/v1/distinguishability` → `DesignExplorerPage.tsx`
- `POST /api/v1/reproducibility/manifest` & `POST /api/v1/report/export` → `ReproducibilityPage.tsx`

---

## 3. CORS & Environment Configuration
- Backend CORS in `backend/src/memsim/api/app.py` already allows `http://localhost:5173` and `http://127.0.0.1:5173` (Vite's default port).
- Frontend targets `http://127.0.0.1:8000/api/v1` by default (overridable via `VITE_API_BASE_URL`).
