# Module 3 Integration Notes: `fitting/` (`fdoc/fitting_README.md`)

**Backend Status:** Module 3 (`backend/src/memsim/fitting/`) completed (2026-12-16)  
**Frontend Status:** Not started (Module 9 begins only after Modules 1–8 are completed and `backend/` is frozen).

---

## 1. Purpose
Documents how Module 3 (`fitting/`) shapes the future **Module 9 (React + Vite + Tailwind CSS)** **Model Comparison** page, diagnostics banners, and uncertainty displays.

---

## 2. UI Contracts Established by Module 3
When Module 8 (`api/`) exposes fitting and model-comparison endpoints:
- **Comparison Table (`summary_table`):**
  - `model`, `log_likelihood`, `aic`, `delta_aic`, `aic_weight`, `bic`, `delta_bic`, `bic_weight`, `cv_log_likelihood`, `delta_cv_ll`, `cv_convergence_rate`, `converged`, `boundary_hit_count`, `hessian_invertible`.
- **Per-Model Fit Details (`FitResult`):**
  - `parameters`, `parameter_se` (may be `null`/`NaN` when `hessian_invertible === false`), `restart_spread_nll`, `boundary_hits`, `warnings`.
- **Inconclusive & Warning State:**
  - `selected_model`: `string | null`
  - `is_inconclusive`: `boolean`
  - `inconclusive_reason`: `string | null`
  - `selection_criterion`: `"cv_log_likelihood"` or `"bic"`
  - `warnings`: `string[]`

---

## 3. Frontend Display Rules (for Module 9)
- When `is_inconclusive` is `true`, display a prominent **"Inconclusive — Insufficient Evidence"** state (using `#F4BAA3` accent styling) instead of declaring a winning cognitive mechanism.
- Render all `warnings`, `boundary_hits`, and unavailable SEs (`hessian_invertible === false`) visibly—never hide optimizer warnings.
- Style strictly with **Tailwind CSS** (no inline CSS) using `#F4BAA3`, `#F4F0E2`, `#A6C8E2`, `#619DC6`.
