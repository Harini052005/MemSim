# Module 2 Integration Notes: `simulation/` (`fdoc/simulation_README.md`)

**Backend Status:** Module 2 (`backend/src/memsim/simulation/`) completed (2026-12-16)  
**Frontend Status:** Not started (Module 9 begins only after Modules 1–8 are completed and `backend/` is frozen).

---

## 1. Purpose
Documents how Module 2 (`simulation/`) maps to future **Module 9 (React + Vite + Tailwind CSS)** **Model Simulator** and **Experimental Design Explorer** views.

---

## 2. UI Controls & Response Shapes Established by Module 2
When Module 8 (`api/`) exposes simulation and design-sweep endpoints:
- **Design Inputs (`TrialDesignConfig`):**
  - `set_sizes` (array of ints $\ge 1$, e.g., `[2, 4, 6, 8]`)
  - `n_ltm_values` (array of ints $\ge 0$, e.g., `[0, 1, 2, 4]`)
  - `ltm_strengths` (array of floats in `[0.0, 1.0]`, e.g., `[0.0, 0.5, 1.0]`)
  - `chunk_sizes` (array of ints $\ge 1$, e.g., `[1, 2]`)
  - `probe_types` (`["ltm", "new"]`)
  - `n_alternatives` (int $\ge 2$, e.g., `3`)
  - `repeats_per_condition` (int $\ge 1$)
  - `seed` (non-negative int, default `42`)
- **Simulator Outputs (`SimulationResult`):**
  - Trial table with `trial_index`, factor columns, `p_mem_true`, `p_correct_true`, `observed`, `generating_model`, and `is_synthetic: true`.
  - Metadata block (`model_name`, `parameters`, `seed`, `n_trials`, `design_config`, `is_synthetic`).
- **Condition Sweep Outputs (`summarize_prediction_spread`):**
  - Per-condition predicted accuracy for `boosting`, `chunking`, `offloading`, plus `max_pairwise_diff` to highlight overlap vs. separation on the **Experimental Design Explorer** page.

---

## 3. Frontend Display Rules (for Module 9)
- Always show the `seed`, `model_name`, `parameters`, and a clear **`Synthetic Data`** badge (`is_synthetic: true`).
- State explicitly in the Experimental Design Explorer that simulated separation is a theoretical prediction under model assumptions, not empirical proof in humans.
- Style strictly with **Tailwind CSS** (no inline CSS) using `#F4BAA3`, `#F4F0E2`, `#A6C8E2`, `#619DC6`.
