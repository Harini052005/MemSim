# Module 9: `frontend/` (`fdoc/frontend_README.md`)

**Status:** Completed and verified (`tsc -b && vite build` passed in `6.45s`, zero inline CSS verified, 2026-12-16)  
**Source location:** `frontend/`  
**Stack:** React 19 + TypeScript + Vite 7 + Tailwind CSS v4 (`@tailwindcss/vite`) + `lucide-react`

---

## 1. Purpose
Implements the complete, responsive, interactive **MemSim** research web application consuming the frozen FastAPI backend (`/api/v1`) with unified Tailwind CSS styling and zero inline CSS anywhere.

---

## 2. Design System & Palette (`frontend/src/index.css`)
- **Tailwind CSS v4 theme tokens (`@theme`):**
  - `memsim-peach`: `#F4BAA3` (Accent / Warm Peach — inconclusive warnings, highlight badges, secondary curves)
  - `memsim-cream`: `#F4F0E2` (Background / Warm Cream)
  - `memsim-sky`: `#A6C8E2` (Secondary / Soft Sky Blue — borders, grids, secondary series)
  - `memsim-steel`: `#619DC6` (Primary / Steel Blue — active nav, primary actions, primary curves)
- **Animations & responsiveness:**
  - Mobile collapsible navigation drawer + sticky responsive header + persistent desktop sidebar (`AppShell.tsx`).
  - Smooth `animate-fade-slide` page transitions, interactive hover tooltips on SVG charts, and button tactile feedback—strictly via Tailwind classes and `@keyframes` (zero `style=` attributes).

---

## 3. Files Created
- `frontend/package.json`, `frontend/index.html`, `frontend/vite.config.ts`, `frontend/tsconfig.json`, `frontend/src/vite-env.d.ts`, `frontend/src/index.css`
- **Types & API Client:**
  - `frontend/src/types/memsim.ts` — TypeScript interfaces matching all FastAPI `/api/v1` payloads.
  - `frontend/src/api/client.ts` — `memsimApi` wrapper using `VITE_API_BASE_URL` (default `http://127.0.0.1:8000/api/v1`).
- **Reusable Layout, UI & Custom SVG Charts:**
  - `frontend/src/components/layout/AppShell.tsx` — responsive sidebar/mobile drawer, live API health indicator, and offline retry alert.
  - `frontend/src/components/ui/Primitives.tsx` — `Card`, `Badge`, `AlertBanner`, `StatTile`, `PrimaryButton`, `SliderControl`, `DataTable`.
  - `frontend/src/components/ui/DesignControlsPanel.tsx` — reusable factorial trial-design controls (`set_sizes`, `n_ltm_values`, `ltm_strengths`, `chunk_sizes`, `probe_types`, `n_alternatives`, `repeats_per_condition`).
  - `frontend/src/components/charts/AccuracyLineChart.tsx` — interactive SVG accuracy curve chart with hover readout.
  - `frontend/src/components/charts/RecoveryScatterChart.tsx` — true vs. estimated scatter plot with $y=x$ reference line.
  - `frontend/src/components/charts/MatrixHeatmap.tsx` — confusion/inversion/correlation heatmap (highlighting `"inconclusive"` in `#F4BAA3`).
  - `frontend/src/components/charts/HorizontalBarChart.tsx` — SVG horizontal bar chart for condition-wise minimum pairwise JSD.
- **Six Application Pages (`frontend/src/pages/`):**
  1. `OverviewPage.tsx` — project overview, 3-model cards with parameter bounds, and synthetic vs. empirical scope notice.
  2. `SimulatorPage.tsx` — interactive parameter sliders, deterministic seed simulation, trial table, and one-click send to Comparison.
  3. `ComparisonPage.tsx` — AIC/BIC/CV comparison table, prominent `Inconclusive — Insufficient Evidence` banner, visible optimizer warnings, parameter SEs, and predictive checks.
  4. `RecoveryPage.tsx` — parameter recovery scatter plots + trade-off correlation matrix, and model recovery confusion + inversion matrices.
  5. `DesignExplorerPage.tsx` — condition sweep comparison curves, JSD bar chart, overlap vs. separation table, and explicit `limitations`.
  6. `ReproducibilityPage.tsx` — dataset audit summary (`ds006979`, `ds008037`), runtime manifest viewer/downloader, and one-click CSV/PNG/manifest export trigger.

---

## 4. Running Locally
1. Start the frozen backend from `MemSim/backend`:
   ```powershell
   uvicorn memsim.api.app:app --reload --port 8000
   ```
2. Start the frontend from `MemSim/frontend`:
   ```powershell
   npm run dev
   ```
