# Module 4 Integration Notes: `recovery/` (`fdoc/recovery_README.md`)

**Backend Status:** Module 4 (`backend/src/memsim/recovery/`) completed (2026-12-16)  
**Frontend Status:** Not started (Module 9 begins only after Modules 1–8 are completed and `backend/` is frozen).

---

## 1. Purpose
Documents how Module 4 (`recovery/`) maps to the future **Module 9 (React + Vite + Tailwind CSS)** **Recovery Analysis** page.

---

## 2. UI Data Contracts Established by Module 4
When Module 8 (`api/`) exposes parameter-recovery and model-recovery endpoints:
- **Parameter Recovery (`ParameterRecoveryResult`):**
  - Scatter / diagnostic data (`runs_df`: `true_<param>`, `est_<param>`, `error_<param>`, `converged`, `has_boundary_hit`)
  - Summary table (`summary_df`: `parameter`, `bias`, `mae`, `rmse`, `pearson_r`, `spearman_r`, `convergence_rate`, `boundary_hit_rate`)
  - Estimate trade-off correlation matrix (`estimate_correlation_matrix`)
- **Model Recovery (`ModelRecoveryResult`):**
  - `confusion_matrix` (rows: generating model; columns: candidate models + `"inconclusive"`)
  - `confusion_proportions` and `inversion_matrix`
  - Headline rates: `overall_recovery_rate`, `overall_inconclusive_rate`, `overall_misclassification_rate`

---

## 3. Frontend Display Rules (for Module 9)
- Always render the `"inconclusive"` column explicitly in confusion heatmaps/tables—never omit inconclusive runs.
- Show `convergence_rate` and `any_boundary_hit_rate` alongside recovery metrics.
- Style strictly with **Tailwind CSS** (no inline CSS) using `#F4BAA3`, `#F4F0E2`, `#A6C8E2`, `#619DC6`.
