# Module 6 Integration Notes: `data/` (`fdoc/data_README.md`)

**Backend Status:** Module 6 (`backend/src/memsim/data/`) completed (2026-12-16)  
**Frontend Status:** Not started (Module 9 begins only after Modules 1–8 are completed and `backend/` is frozen).

---

## 1. Purpose
Documents how Module 6 (`data/`) shapes the future **Module 9 (React + Vite + Tailwind CSS)** **Data & Reproducibility** page and dataset-provenance banners across all views.

---

## 2. UI Contracts Established by Module 6
When Module 8 (`api/`) exposes dataset inspection / provenance endpoints:
- **Provenance Object (`DatasetProvenance`):**
  - `dataset_id`: `string`
  - `source_type`: `"synthetic" | "empirical"`
  - `citation`: `string`
  - `licence`: `string`
  - `audit_status`: `"synthetic_generated" | "approved_in_audit" | "unverified"`
  - `notes`: `string`
  - `seed`: `number | null`
- **Validation & Privacy Guarantees:**
  - Unaudited empirical datasets are rejected by the backend (`400` / validation error) and must surface a clear error banner in UI uploads.
  - PII columns are rejected by backend schema checks.

---

## 3. Frontend Display Rules (for Module 9)
- Clearly badge **`Synthetic`** (`#A6C8E2` / `#619DC6`) vs. **`Empirical (Approved in Audit)`** (`#F4BAA3`) datasets visually and textually.
- Display `dataset_id`, `citation`, `licence`, `audit_status`, and `seed` in the **Data & Reproducibility** page.
- Style strictly with **Tailwind CSS** (no inline CSS) using `#F4BAA3`, `#F4F0E2`, `#A6C8E2`, `#619DC6`.
