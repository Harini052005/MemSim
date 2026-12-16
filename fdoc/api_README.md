# Module 8 Integration Notes: `api/` (`fdoc/api_README.md`)

**Backend Status:** Module 8 (`backend/src/memsim/api/`) completed; **all 8 backend modules complete and passing (53/53 `pytest`)**.  
**Frontend Status:** Ready for **Module 9 (React + Vite + Tailwind CSS)** upon user approval. Per `rules.md`, once Module 9 begins, `backend/` is frozen.

---

## 1. API Base URL & CORS
- **Local backend server:** `http://127.0.0.1:8000` (Swagger OpenAPI docs at `/docs`)
- **Base prefix:** `/api/v1`
- **CORS pre-configured for:** `http://localhost:5173`, `http://127.0.0.1:5173`, `http://localhost:3000`, `http://127.0.0.1:3000`

---

## 2. Frontend-to-Backend Endpoint Map (Module 9 Pages)
1. **Overview Page:** `GET /api/v1/health`, `GET /api/v1/models`
2. **Model Simulator Page:** `POST /api/v1/simulate`
3. **Model Comparison Page:** `POST /api/v1/compare` (consumes `summary_table`, `fit_results`, `predictive_checks`, `is_inconclusive`, `inconclusive_reason`, `warnings`)
4. **Recovery Analysis Page:** `POST /api/v1/recovery/parameters`, `POST /api/v1/recovery/models` (renders `"inconclusive"` column explicitly)
5. **Experimental Design Explorer Page:** `POST /api/v1/sweep`, `POST /api/v1/distinguishability` (renders `limitations`)
6. **Data & Reproducibility Page:** `POST /api/v1/reproducibility/manifest`, `POST /api/v1/report/export`

---

## 3. Error & Null-Value Handling Contract
- HTTP `400` responses include `{ "detail": "<reason>" }` (e.g., invalid parameter bounds or blocked unverified empirical dataset). Display cleanly in a Tailwind alert banner.
- Non-finite metrics (e.g., `parameter_se` when `hessian_invertible === false`, or undefined `inversion_matrix` cells) are serialized as JSON `null` — render `"N/A"` gracefully.
