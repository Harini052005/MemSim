# Module 1 Integration Notes: `models/` (`fdoc/models_README.md`)

**Backend Status:** Module 1 (`backend/src/memsim/models/`) completed (2026-12-16)  
**Frontend Status:** Not started (Module 9 begins only after Modules 1–8 are completed and `backend/` is frozen).

---

## 1. Purpose
Documents how Module 1 (`models/`) shapes future **Module 9 (React + Vite + Tailwind CSS)** UI controls, labels, and validation contracts.

---

## 2. UI Parameter & Trial Schema Contract Established by Module 1
When Module 8 (`api/`) exposes Module 1 and Module 9 builds the **Model Simulator** and **Overview** pages, the frontend forms will bind to these exact model identifiers, parameter names, and bounds:

| Model ID | Display Label | Parameters & Slider Bounds |
|---|---|---|
| `boosting` | Boosting | `capacity` (`1.0`–`8.0`), `baseline_fidelity` (`0.05`–`0.99`), `boost_gain` (`0.0`–`1.0`) |
| `chunking` | Chunking | `capacity` (`1.0`–`8.0`), `baseline_fidelity` (`0.05`–`0.99`), `chunk_efficiency` (`0.0`–`1.0`) |
| `offloading` | Offloading | `capacity` (`1.0`–`8.0`), `baseline_fidelity` (`0.05`–`0.99`), `offload_prob` (`0.0`–`1.0`) |

### Trial Input Fields Required by Backend
- `set_size` (int $\ge 1$)
- `n_ltm` (int $0 \le n_{\text{ltm}} \le \text{set\_size}$)
- `ltm_strength` (float $0.0$–$1.0$)
- `chunk_size` (int $\ge 1$)
- `probe_type` (`"ltm"` or `"new"`)
- `n_alternatives` (int $\ge 2$, e.g., `2` for 2-AFC or `3` for 3-AFC)

---

## 3. Frontend Design Reminders (for Module 9)
- Style all parameter sliders, model cards, and badges strictly with **Tailwind CSS** (no inline CSS) using the palette `#F4BAA3`, `#F4F0E2`, `#A6C8E2`, `#619DC6`.
- Clearly label simulated model predictions as **synthetic model output** (never real EEG or human participant data).
