# Module 6: `data/` (`bdoc/data_README.md`)

**Status:** Completed and tested (2026-12-16)  
**Source location:** `backend/src/memsim/data/`  
**Tests:** `backend/tests/test_data_validation.py` (`4` new tests; `47` total passing across Modules 1–6 via `python -m unittest discover -s backend/tests -v`)

---

## 1. Purpose
Implements trial-level dataset schema validation, PII protection, provenance tracking, and gated loading (`schemas.py`, `loaders.py`). Enforces the empirical dataset gate from `docs/dataset_audit.md` so unverified empirical datasets cannot enter the modeling pipeline.

---

## 2. Files Created
- `backend/src/memsim/data/schemas.py`:
  - `DatasetProvenance` — tracks `dataset_id`, `source_type` (`"synthetic"` | `"empirical"`), `citation`, `licence`, `audit_status` (`"synthetic_generated"` | `"approved_in_audit"` | `"unverified"`), `notes`, and `seed`. Rejects `source_type == "empirical"` unless `audit_status == "approved_in_audit"`.
  - `TrialDataset` — bundles validated `trials` DataFrame, `observed` array, and `DatasetProvenance`.
  - `check_no_pii_columns()` & `validate_trial_dataset_frame()` — enforces de-identified inputs (rejects columns such as `name`, `email`, `phone`, `address`, `dob`, `ssn`) and validates `m-AFC` trial schema + binary `observed` accuracy.
- `backend/src/memsim/data/loaders.py`:
  - `save_trial_dataset()` — writes validated CSV + `.meta.json` provenance sidecar.
  - `load_trial_dataset_csv()` — loads CSV + metadata sidecar, enforcing schema and empirical gate checks.
  - `load_simulation_as_dataset()` — adapts a Module 2 `SimulationResult` into a validated synthetic `TrialDataset`.
- `backend/src/memsim/data/__init__.py` — exports public data schemas and loaders.

---

## 3. Verification Summary
- All 4 tests in `backend/tests/test_data_validation.py` (and all 47 tests across Modules 1–6) passed in `6.493s`.
- Verified: blocking of `unverified` empirical datasets, PII column rejection, CSV + `.meta.json` round-trip fidelity, missing sidecar errors, and `SimulationResult` adapter provenance.
