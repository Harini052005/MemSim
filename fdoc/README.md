# Frontend Documentation (`fdoc/`)

> **Current Phase:** **All 9 Modules Complete (`backend/` 53/53 `pytest` + `frontend/` TypeScript/Vite production build verified)** — Ready to run end-to-end.

---

## 1. Purpose & Rules
- **Build sequence:** Start `frontend/` only after `backend/` is complete. Never modify `backend/` while working on `frontend/` without explicit user permission.
- **Styling mandate:**
  - Unified design system across all pages and components.
  - **Tailwind CSS only** — never use inline CSS (`style="..."`, inline `<style>` overrides, or JS style objects) anywhere.
- **Required Color Palette** ([Color Hunt Palette](https://colorhunt.co/palette/f4baa3f4f0e2a6c8e2619dc6)):
  - `#F4BAA3` — Accent / Warm Peach
  - `#F4F0E2` — Background / Warm Cream
  - `#A6C8E2` — Secondary / Soft Sky Blue
  - `#619DC6` — Primary / Steel Blue

---

## 2. Planned Stack & Pages (Pending Backend Completion & User Confirmation)
- **Frontend framework:** **React + Vite + Tailwind CSS** (confirmed by user; remains dormant until `backend/` is completed and frozen).
- **Primary modelled WM paradigm (v1):** **Visual change detection / colour–object binding** (API contracts will reflect this paradigm once `backend/` is built).
- **Planned functional views (adapted from `MemSim_Project_Specification.md` Section 10):**
  1. Overview (project purpose, three accounts, clear synthetic vs. empirical separation, limitations)
  2. Model Simulator (select model, parameters, conditions, deterministic seed, outcome plots)
  3. Model Comparison (fit/predictive metrics, uncertainty, diagnostics, inconclusive labels)
  4. Recovery Analysis (parameter-recovery plots, model-recovery confusion matrices)
  5. Experimental Design Explorer (overlap vs. separation across conditions)
  6. Data & Reproducibility (provenance, licence, config, seed, software version, exportable outputs)

---

## 3. Backend-Frontend Synchronization Log
- **2026-12-16 (Milestone 0):** Reserved `frontend/` directory and documented Tailwind CSS + Color Hunt palette rules. No frontend packages or components created yet; awaiting backend completion and framework confirmation.
- **2026-12-16 (Module 1 — `models/`):** Documented model IDs (`boosting`, `chunking`, `offloading`), 3-parameter bounds, and trial-input contract in `fdoc/models_README.md` for future Module 9 UI integration.
- **2026-12-16 (Module 2 — `simulation/`):** Documented `TrialDesignConfig`, `SimulationResult`, and condition-sweep contracts in `fdoc/simulation_README.md` for future Model Simulator and Experimental Design Explorer pages.
- **2026-12-16 (Module 3 — `fitting/`):** Documented `FitResult`, `ModelComparisonResult`, `is_inconclusive`, and diagnostic warning contracts in `fdoc/fitting_README.md` for the future Model Comparison page.
- **2026-12-16 (Module 4 — `recovery/`):** Documented `ParameterRecoveryResult`, `ModelRecoveryResult`, and `"inconclusive"` confusion-matrix contracts in `fdoc/recovery_README.md` for the future Recovery Analysis page.
- **2026-12-16 (Module 5 — `evaluation/`):** Documented `PredictiveCheckResult`, `DistinguishabilityResult`, and `limitations` display rules in `fdoc/evaluation_README.md` for Model Comparison and Experimental Design Explorer pages.
- **2026-12-16 (Module 6 — `data/`):** Documented `DatasetProvenance`, PII-blocking guarantees, and synthetic vs. empirical badge rules in `fdoc/data_README.md` for the Data & Reproducibility page.
- **2026-12-16 (Module 7 — `reporting/`):** Documented `run_manifest.json` provenance fields and CSV/PNG artifact contracts in `fdoc/reporting_README.md` for the Data & Reproducibility page.
- **2026-12-16 (Module 8 — `api/`):** Documented all 10 `/api/v1` FastAPI endpoints, CORS settings, `null` handling, and page-to-endpoint mappings in `fdoc/api_README.md`.
- **2026-12-16 (Module 9 — `frontend/`):** Built responsive 6-page React + Vite + Tailwind CSS UI (`AppShell`, reusable controls, custom SVG/Tailwind charts, zero inline CSS, Color Hunt palette). Verified `tsc -b && vite build`. Added `fdoc/frontend_README.md`.
