# Module 7: `reporting/` (`bdoc/reporting_README.md`)

**Status:** Completed and tested (2026-12-16)  
**Source location:** `backend/src/memsim/reporting/`  
**Example script:** `backend/examples/basic_model_recovery.py`  
**Tests:** `backend/tests/test_reporting.py` (`2` new tests; `49` total passing across Modules 1–7 via `python -m unittest discover -s backend/tests -v`)

---

## 1. Purpose
Generates reproducible Matplotlib figures, CSV summary tables, and JSON run manifests (`run_manifest.json`) directly from validated `memsim` simulation, recovery, and distinguishability outputs—never from hand-edited numbers.

---

## 2. Files Created
- `backend/src/memsim/reporting/figures.py`:
  - Uses headless `Agg` backend and project palette (`#F4BAA3`, `#F4F0E2`, `#A6C8E2`, `#619DC6`).
  - `plot_condition_predictions()` — predicted accuracy across set sizes per model (`[Synthetic Model Output]` labelled).
  - `plot_parameter_recovery()` — true vs. estimated scatter panels with $y=x$ line, Pearson $r$, and RMSE.
  - `plot_model_confusion_matrix()` — confusion heatmap including explicit `"inconclusive"` column.
  - `plot_distinguishability_summary()` — horizontal bar plot of top conditions by `min_pairwise_jsd`.
- `backend/src/memsim/reporting/tables.py`:
  - `export_dataframe_csv()` — validated CSV writer.
  - `build_reproducibility_manifest()` — records UTC timestamp, `memsim` version, Python version, installed package versions (`numpy`, `scipy`, `pandas`, `matplotlib`), seed, `is_synthetic`, and configuration.
  - `export_recovery_report()` — exports all CSVs, PNGs, and `run_manifest.json` in one call.
- `backend/src/memsim/reporting/__init__.py` — exports all public reporting APIs.
- `backend/examples/basic_model_recovery.py` — reproducible end-to-end CLI script exporting artifacts to `backend/outputs/example_basic_model_recovery/`.

---

## 3. Verification Summary
- All 2 new tests in `backend/tests/test_reporting.py` (and all 49 tests across Modules 1–7) passed in `10.518s`.
- Verified: valid non-empty PNG figure creation, CSV exports, `run_manifest.json` fields, and error handling on empty inputs or unmatched filter slices.
