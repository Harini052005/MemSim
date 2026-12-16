# Module 2: `simulation/` (`bdoc/simulation_README.md`)

**Status:** Completed and tested (2026-12-16)  
**Source location:** `backend/src/memsim/simulation/`  
**Tests:** `backend/tests/test_simulation.py` (`11` new tests; `23` total passing across Modules 1–2 via `python -m unittest discover -s backend/tests -v`)

---

## 1. Purpose
Provides reproducible trial-level dataset generation and experimental condition sweeps across `boosting`, `chunking`, and `offloading` using explicit `numpy.random.Generator` seeds and full provenance tracking.

---

## 2. Files Created
- `backend/src/memsim/simulation/simulator.py`:
  - `TrialDesignConfig` — validated factorial design configuration (`set_sizes`, `n_ltm_values`, `ltm_strengths`, `chunk_sizes`, `probe_types`, `n_alternatives`, `repeats_per_condition`).
  - `build_trial_table()` — generates valid trial rows while excluding impossible combinations (`n_ltm > set_size`, `"ltm"` probe when `n_ltm == 0`, `"new"` probe when `n_ltm == set_size`).
  - `SimulationMetadata` & `SimulationResult` — stores generating model name, validated parameters, seed, trial count, design config, and `is_synthetic = True`.
  - `simulate_dataset()` — simulates deterministic trial-level binary accuracy (`observed`), `p_mem_true`, `p_correct_true`, and provenance metadata.
  - `simulate_multi_subject()` — simulates multiple synthetic participants using deterministic `SeedSequence` child seeds.
- `backend/src/memsim/simulation/design_sweep.py`:
  - `sweep_model_predictions()` — computes exact predictions per unique condition across candidate models.
  - `summarize_prediction_spread()` — pivots wide and computes `max_pairwise_diff` per condition to expose overlap vs. divergence.
- `backend/src/memsim/simulation/__init__.py` — exports all public simulation classes and functions.

---

## 3. Verification Summary
- All 11 new tests in `backend/tests/test_simulation.py` (and all 23 tests total across Modules 1–2) passed in `0.298s`.
- Verified: identical seeds yield identical `trials` DataFrames and metadata; impossible design cells are filtered; Monte Carlo simulated accuracy matches `p_correct_true` within expected tolerance ($n = 3000$ repeats); condition sweeps detect zero spread when `ltm_strength == 0` and clear divergence under `set_size > capacity`.
