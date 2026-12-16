# Decisions and Assumptions Log (`decisions_log.md`)

This log records architectural, scientific, and scope decisions, alternatives considered, and unresolved questions.

---

## 1. Recorded Decisions

| ID | Date | Area | Decision | Rationale / Source | Status |
|---|---|---|---|---|---|
| D-001 | 2026-12-16 | Architecture | Use separate `backend/` and `frontend/` folders instead of a single Streamlit app; build and freeze `backend/` before starting `frontend/`. | Explicitly requested by user in `rules.md` and confirmed in chat (`"use seperate frontend and backend folders to perform further"`), overriding the Streamlit-only default in `MemSim_Project_Specification.md` Section 6.3 / 7.1. | Approved |
| D-002 | 2026-12-16 | Documentation | Maintain `bdoc/` (backend docs) and `fdoc/` (frontend docs) and update both whenever a module is completed, alongside scientific specs in `docs/`. | Required by `rules.md` Section 2. | Approved |
| D-003 | 2026-12-16 | Frontend Styling | Use Tailwind CSS only (no inline CSS anywhere) with Color Hunt palette `#F4BAA3`, `#F4F0E2`, `#A6C8E2`, `#619DC6`. | Required by `rules.md` Section 4. | Approved |
| D-004 | 2026-12-16 | Version Control | Never execute `git` commands via AI agent; all Git operations are manual. | Required by `rules.md` Section 6. | Approved |
| D-005 | 2026-12-16 | Runtime | Local Python version observed as `3.13.2`; package configured with `requires-python = ">=3.11"`. | Verified via `python --version` in Milestone 0. | Observed / Active |
| D-006 | 2026-12-16 | Scientific Paradigm (Q-001) | Target **visual change detection / colour–object binding** as the primary WM task paradigm for MemSim v1 behavioural models. | Selected by user via `ask_question`. | Approved |
| D-007 | 2026-12-16 | Backend API (Q-002) | Use **FastAPI** under `backend/src/memsim/api/` to expose the tested core package to the frontend (implemented after core scientific modules are complete). | Selected by user via `ask_question`. | Approved |
| D-008 | 2026-12-16 | Frontend Stack (Q-003) | Use **React + Vite + Tailwind CSS** under `frontend/` once `backend/` is completed and frozen. | Selected by user via `ask_question`. | Approved |

---

## 2. Unresolved Questions (Ask User Before Proceeding)

| ID | Milestone | Question | Impact | Status |
|---|---|---|---|---|
| Q-004 | M1 | Formal mathematical model specification (`docs/model_specification.md`) review & approval before writing any model equations in `backend/src/memsim/models/`. | Required by `MemSim_Project_Specification.md` Section 16.4 Milestone 1. | Approved (`"yes begin module 1"`) |
