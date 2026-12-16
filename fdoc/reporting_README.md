# Module 7 Integration Notes: `reporting/` (`fdoc/reporting_README.md`)

**Backend Status:** Module 7 (`backend/src/memsim/reporting/`) completed (2026-12-16)  
**Frontend Status:** Not started (Module 9 begins only after Modules 1–8 are completed and `backend/` is frozen).

---

## 1. Purpose
Documents how Module 7 (`reporting/`) connects to the future **Module 9 (React + Vite + Tailwind CSS)** **Data & Reproducibility** page and export/download actions.

---

## 2. UI Contracts Established by Module 7
When Module 8 (`api/`) exposes export / manifest endpoints:
- **Reproducibility Manifest (`run_manifest.json`):**
  - `generated_utc`, `memsim_version`, `python_version`, `packages` (`numpy`, `scipy`, `pandas`, `matplotlib`), `seed`, `is_synthetic`, `config`, `notes`.
- **Exportable Artifacts:**
  - CSV tables (`parameter_recovery_*`, `model_recovery_confusion_*`, `model_recovery_inversion_matrix.csv`, `distinguishability_conditions.csv`).
  - PNG figures generated directly from backend calculations (already styled to match `#F4BAA3`, `#F4F0E2`, `#A6C8E2`, `#619DC6`).

---

## 3. Frontend Display Rules (for Module 9)
- Display `memsim_version`, `python_version`, `seed`, `is_synthetic`, and active configuration parameters in the **Data & Reproducibility** view.
- Provide clean export/download triggers backed by real Module 7 outputs (no hardcoded placeholder reports).
- Style strictly with **Tailwind CSS** (no inline CSS) using `#F4BAA3`, `#F4F0E2`, `#A6C8E2`, `#619DC6`.
