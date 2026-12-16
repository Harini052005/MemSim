# MemSim

**Working title:** MemSim: A Reproducible Computational Framework for Testing Competing Accounts of Working Memory–Long-Term Memory Interaction

> **Current status:** **All 9 modules complete & verified** (`backend/`: `53/53` `pytest` passing; `frontend/`: React + Vite + Tailwind CSS production build verified with zero inline CSS).

---

## Quick Start (Local Run)

1. **Start the Backend (from `MemSim/backend`):**
   ```powershell
   uvicorn memsim.api.app:app --reload --port 8000
   ```
2. **Start the Frontend (from `MemSim/frontend`):**
   ```powershell
   npm run dev
   ```
3. **Run Backend Tests (from `MemSim/backend`):**
   ```powershell
   python -m pytest tests -c pyproject.toml -v
   ```
4. **Run Reproducible CLI Example (from `MemSim/backend`):**
   ```powershell
   python examples/basic_model_recovery.py
   ```

---

## Project Rules & Governance
- Scientific guardrails & workflow: [MemSim_Project_Specification.md](MemSim_Project_Specification.md)
- Development, styling, documentation & manual-Git rules: [rules.md](rules.md)

---

## Repository Structure

```text
MemSim/
├── MemSim_Project_Specification.md   # Scientific & engineering specification
├── rules.md                          # Project rules (backend-first, Tailwind, bdoc/fdoc, manual Git)
├── docs/                             # Literature, model spec, dataset audit, methodology, decisions log
├── bdoc/                             # Backend module, schema, & API documentation
├── fdoc/                             # Frontend component, Tailwind, & API-contract documentation
├── backend/                          # Python scientific package & API (built and verified first)
└── frontend/                         # Reserved for Tailwind CSS frontend (built after backend is frozen)
```

---

## Next Steps
1. Resolve open questions in [docs/decisions_log.md](docs/decisions_log.md) (primary WM paradigm, backend API framework, and Tailwind frontend stack).
2. Complete **Milestone 1**: literature review ([docs/literature_review.md](docs/literature_review.md)), candidate dataset audit ([docs/dataset_audit.md](docs/dataset_audit.md)), and approved mathematical model specifications ([docs/model_specification.md](docs/model_specification.md)).
