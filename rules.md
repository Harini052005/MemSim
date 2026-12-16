# Project Rules (`rules.md`)

These rules govern all development, architecture, styling, data handling, and AI-agent actions for **MemSim**. Every rule below is mandatory unless the user explicitly approves an exception in writing.

---

## 1. Specification & Permission Discipline
- **Follow `MemSim_Project_Specification.md`:** Always follow the scientific guardrails, workflow, testing standards, and milestone requirements defined in `MemSim_Project_Specification.md`.
- **Never assume or guess:** Never assume requirements, scientific equations, dataset properties, or architecture choices, and do not run code based on unconfirmed assumptions.
- **Ask when in doubt:** Whenever there is any ambiguity, conflict, or missing detail, stop and ask the user before proceeding.
- **Ask before violating or changing any rule:** Never violate or override any rule in `rules.md` or `MemSim_Project_Specification.md` without asking the user for explicit permission first.

---

## 2. Repository & Development Workflow (Backend First, Then Frontend)
- **Separate backend and frontend structure:** Maintain clearly separated `backend/` and `frontend/` directories at the project root.
- **Dedicated documentation folders (`bdoc/` and `fdoc/`):**
  - `bdoc/` stores all documentation and technical information about the **backend** (architecture, modules, models, schemas, endpoints, tests, and changes).
  - `fdoc/` stores all documentation and technical information about the **frontend** (pages, reusable components, Tailwind design tokens, API integration contracts, and changes).
  - **Update on every finished module:** Every time any module is finished, create a dedicated README file with an appropriate module name (e.g., `<module>_README.md`) inside **both** `bdoc/` and `fdoc/`, and update the folder index (`bdoc/README.md` and `fdoc/README.md`) so backend and frontend documentation stay accurate and synchronized (documenting module details in its respective folder and integration/UI-contract impact in the counterpart folder).
- **Strict build order:**
  1. Build, test, and complete the **backend** first.
  2. Move to the **frontend** only after the backend is finished and approved.
- **Backend freeze during frontend phase:** Once frontend development begins, **never modify the backend** unless the user explicitly requests or approves a backend change.

---

## 3. Code Quality & Reusability
- Write clean, neat, modular, and reusable code across both backend and frontend.
- Avoid duplicated logic; extract shared helpers, components, schemas, and utilities cleanly.
- Follow consistent naming, formatting, typing, and documentation conventions throughout the codebase.

---

## 4. Frontend Styling & Design System
- **Unified styling:** Maintain a single, consistent design system across all frontend pages and components.
- **Tailwind CSS only:** Always use **Tailwind CSS** for frontend styling.
- **No inline CSS:** Never use inline CSS (`style="..."`, inline `<style>` overrides, or JS style objects) anywhere in the frontend.
- **Required Color Palette** ([Color Hunt Palette](https://colorhunt.co/palette/f4baa3f4f0e2a6c8e2619dc6)):
  - `#F4BAA3` — Accent / Warm Peach
  - `#F4F0E2` — Background / Warm Cream
  - `#A6C8E2` — Secondary / Soft Sky Blue
  - `#619DC6` — Primary / Steel Blue

---

## 5. Data Integrity & Verification
- **Use appropriate data only:** Only use verified, scientifically appropriate, and properly audited data (synthetic or empirical) as defined in `MemSim_Project_Specification.md`.
- **No fabricated or mismatched data:** Never use placeholder results as real findings or incompatible datasets without user approval.
- **Ask on data corrections:** If any data issue, schema mismatch, or correction is needed, stop and ask the user before altering or substituting data.

---

## 6. Version Control (Manual Git Only)
- **Never run Git operations:** Never execute any `git` commands (such as `git add`, `git commit`, `git push`, `git pull`, `git checkout`, `git branch`, `git reset`, `git init`, etc.).
- **Always manual:** All Git and version-control operations must be performed manually by the user.
- **Maintain `.gitignore`:** Always keep `.gitignore` up to date with all necessary ignore patterns (virtual environments, caches, `node_modules`, build artifacts, `.env` secrets, logs, raw/processed datasets, large binaries, and generated outputs) as new modules or tools are added.
