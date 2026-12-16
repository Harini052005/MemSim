# Module 5 Integration Notes: `evaluation/` (`fdoc/evaluation_README.md`)

**Backend Status:** Module 5 (`backend/src/memsim/evaluation/`) completed (2026-12-16)  
**Frontend Status:** Not started (Module 9 begins only after Modules 1–8 are completed and `backend/` is frozen).

---

## 1. Purpose
Documents how Module 5 (`evaluation/`) shapes the future **Module 9 (React + Vite + Tailwind CSS)** **Model Comparison** (predictive-check error bars) and **Experimental Design Explorer** (distinguishability heatmaps/tables) views.

---

## 2. UI Contracts Established by Module 5
When Module 8 (`api/`) exposes predictive checks and distinguishability endpoints:
- **Predictive Checks (`PredictiveCheckResult`):**
  - `cell_summary`: `observed_accuracy`, `predicted_accuracy`, `ci_95_low`, `ci_95_high`, `residual`, `within_95_pi`.
  - Headline diagnostics: `mae`, `rmse`, `brier_score`, `mean_log_loss`, `calibration_coverage`.
- **Distinguishability (`DistinguishabilityResult`):**
  - `condition_table`: `set_size`, `n_ltm`, `ltm_strength`, `chunk_size`, `probe_type`, per-model predictions, pairwise `diff_*` and `jsd_*`, `min_pairwise_jsd`, `max_pairwise_diff`, and `separability_status` (`"overlapping"`, `"partially_separable"`, `"all_models_separable"`).
  - `pairwise_summary` and `limitations: string[]`.

---

## 3. Frontend Display Rules (for Module 9)
- Always render the `limitations` list on the **Experimental Design Explorer** page so simulated distinguishability is never presented as empirical proof or an "optimal design" claim.
- Distinguish `"overlapping"` vs. `"all_models_separable"` conditions cleanly using `#F4BAA3` / `#A6C8E2` / `#619DC6` Tailwind badges (zero inline CSS).
