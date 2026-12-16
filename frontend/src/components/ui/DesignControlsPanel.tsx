import type { TrialDesignPayload } from "../../types/memsim";

const SET_SIZE_OPTIONS = [2, 4, 6, 8];
const N_LTM_OPTIONS = [0, 1, 2, 3, 4];
const STRENGTH_OPTIONS = [0.0, 0.5, 1.0];
const CHUNK_OPTIONS = [1, 2, 3];

function toggleItem<T>(current: T[], value: T): T[] {
  if (current.includes(value)) {
    return current.length > 1 ? current.filter((item) => item !== value) : current;
  }
  return [...current, value].sort((a, b) => Number(a) - Number(b));
}

export function DesignControlsPanel({
  design,
  onChange,
  showRepeats = true,
}: {
  design: TrialDesignPayload;
  onChange: (next: TrialDesignPayload) => void;
  showRepeats?: boolean;
}) {
  return (
    <div className="space-y-3 rounded-xl border border-memsim-sky/50 bg-memsim-cream/40 p-3.5">
      <div className="grid gap-3 sm:grid-cols-2">
        <div>
          <p className="mb-1.5 text-xs font-semibold text-slate-700">Set Sizes (N)</p>
          <div className="flex flex-wrap gap-1.5">
            {SET_SIZE_OPTIONS.map((val) => {
              const active = design.set_sizes.includes(val);
              return (
                <button
                  key={val}
                  type="button"
                  onClick={() => onChange({ ...design, set_sizes: toggleItem(design.set_sizes, val) })}
                  className={`cursor-pointer rounded-lg border px-2.5 py-1 text-xs font-medium transition-colors ${
                    active
                      ? "border-memsim-steel bg-memsim-steel text-white"
                      : "border-memsim-sky bg-white text-slate-700 hover:bg-memsim-sky/20"
                  }`}
                >
                  {val}
                </button>
              );
            })}
          </div>
        </div>

        <div>
          <p className="mb-1.5 text-xs font-semibold text-slate-700">LTM-Supported Items</p>
          <div className="flex flex-wrap gap-1.5">
            {N_LTM_OPTIONS.map((val) => {
              const active = design.n_ltm_values.includes(val);
              return (
                <button
                  key={val}
                  type="button"
                  onClick={() =>
                    onChange({ ...design, n_ltm_values: toggleItem(design.n_ltm_values, val) })
                  }
                  className={`cursor-pointer rounded-lg border px-2.5 py-1 text-xs font-medium transition-colors ${
                    active
                      ? "border-memsim-steel bg-memsim-steel text-white"
                      : "border-memsim-sky bg-white text-slate-700 hover:bg-memsim-sky/20"
                  }`}
                >
                  {val}
                </button>
              );
            })}
          </div>
        </div>

        <div>
          <p className="mb-1.5 text-xs font-semibold text-slate-700">LTM Strength (s)</p>
          <div className="flex flex-wrap gap-1.5">
            {STRENGTH_OPTIONS.map((val) => {
              const active = design.ltm_strengths.includes(val);
              return (
                <button
                  key={val}
                  type="button"
                  onClick={() =>
                    onChange({ ...design, ltm_strengths: toggleItem(design.ltm_strengths, val) })
                  }
                  className={`cursor-pointer rounded-lg border px-2.5 py-1 text-xs font-medium transition-colors ${
                    active
                      ? "border-memsim-steel bg-memsim-steel text-white"
                      : "border-memsim-sky bg-white text-slate-700 hover:bg-memsim-sky/20"
                  }`}
                >
                  {val.toFixed(1)}
                </button>
              );
            })}
          </div>
        </div>

        <div>
          <p className="mb-1.5 text-xs font-semibold text-slate-700">Chunk Sizes (c)</p>
          <div className="flex flex-wrap gap-1.5">
            {CHUNK_OPTIONS.map((val) => {
              const active = design.chunk_sizes.includes(val);
              return (
                <button
                  key={val}
                  type="button"
                  onClick={() =>
                    onChange({ ...design, chunk_sizes: toggleItem(design.chunk_sizes, val) })
                  }
                  className={`cursor-pointer rounded-lg border px-2.5 py-1 text-xs font-medium transition-colors ${
                    active
                      ? "border-memsim-steel bg-memsim-steel text-white"
                      : "border-memsim-sky bg-white text-slate-700 hover:bg-memsim-sky/20"
                  }`}
                >
                  {val}
                </button>
              );
            })}
          </div>
        </div>
      </div>

      <div className="grid gap-3 border-t border-memsim-sky/40 pt-3 sm:grid-cols-3">
        <div>
          <p className="mb-1 text-xs font-semibold text-slate-700">Probe Types</p>
          <div className="flex gap-1.5">
            {(["ltm", "new"] as const).map((probe) => {
              const active = design.probe_types.includes(probe);
              return (
                <button
                  key={probe}
                  type="button"
                  onClick={() => {
                    const next = active
                      ? design.probe_types.length > 1
                        ? design.probe_types.filter((p) => p !== probe)
                        : design.probe_types
                      : [...design.probe_types, probe];
                    onChange({ ...design, probe_types: next });
                  }}
                  className={`cursor-pointer rounded-lg border px-2.5 py-1 text-xs font-medium uppercase transition-colors ${
                    active
                      ? "border-memsim-peach bg-memsim-peach text-slate-900"
                      : "border-memsim-sky bg-white text-slate-700"
                  }`}
                >
                  {probe}
                </button>
              );
            })}
          </div>
        </div>

        <div>
          <label className="mb-1 block text-xs font-semibold text-slate-700">
            Alternatives (m-AFC)
          </label>
          <select
            value={design.n_alternatives}
            onChange={(e) => onChange({ ...design, n_alternatives: Number(e.target.value) })}
            className="w-full rounded-lg border border-memsim-sky bg-white px-2.5 py-1.5 text-xs text-slate-800"
          >
            <option value={2}>2-AFC (Change detection)</option>
            <option value={3}>3-AFC (Colour–object binding)</option>
            <option value={4}>4-AFC</option>
          </select>
        </div>

        {showRepeats && (
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700">
              Repeats / Condition
            </label>
            <input
              type="number"
              min={1}
              max={200}
              value={design.repeats_per_condition}
              onChange={(e) =>
                onChange({
                  ...design,
                  repeats_per_condition: Math.max(1, Number(e.target.value) || 1),
                })
              }
              className="w-full rounded-lg border border-memsim-sky bg-white px-2.5 py-1.5 text-xs text-slate-800"
            />
          </div>
        )}
      </div>
    </div>
  );
}
