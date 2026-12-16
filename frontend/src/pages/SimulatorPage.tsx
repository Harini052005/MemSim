import { useEffect, useMemo, useState } from "react";
import { memsimApi } from "../api/client";
import type {
  ModelName,
  ModelSpec,
  SimulationResponse,
  TrialDesignPayload,
  TrialRow,
} from "../types/memsim";
import { AccuracyLineChart } from "../components/charts/AccuracyLineChart";
import { DesignControlsPanel } from "../components/ui/DesignControlsPanel";
import {
  AlertBanner,
  Badge,
  Card,
  DataTable,
  PrimaryButton,
  SliderControl,
  StatTile,
} from "../components/ui/Primitives";

const DEFAULT_DESIGN: TrialDesignPayload = {
  set_sizes: [2, 4, 6, 8],
  n_ltm_values: [1, 2],
  ltm_strengths: [1.0],
  chunk_sizes: [2],
  probe_types: ["ltm", "new"],
  n_alternatives: 3,
  repeats_per_condition: 20,
};

export function SimulatorPage({
  models,
  onSendTrialsToCompare,
}: {
  models: ModelSpec[];
  onSendTrialsToCompare: (trials: TrialRow[], sourceLabel: string) => void;
}) {
  const [selectedModel, setSelectedModel] = useState<ModelName>("boosting");
  const [params, setParams] = useState<Record<string, number>>({});
  const [design, setDesign] = useState<TrialDesignPayload>(DEFAULT_DESIGN);
  const [seed, setSeed] = useState<number>(42);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<SimulationResponse | null>(null);

  const activeSpec = useMemo(
    () => models.find((m) => m.name === selectedModel) ?? models[0],
    [models, selectedModel]
  );

  useEffect(() => {
    if (!activeSpec) return;
    const defaults: Record<string, number> = {};
    for (const p of activeSpec.parameters) {
      defaults[p.name] = p.default;
    }
    setParams(defaults);
  }, [activeSpec]);

  const handleRunSimulation = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await memsimApi.simulate({
        model_name: selectedModel,
        design,
        params,
        seed,
        shuffle: false,
      });
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Simulation request failed.");
    } finally {
      setLoading(false);
    }
  };

  const chartSeries = useMemo(() => {
    if (!result) return [];
    const ltmRows = result.summary.filter((r) => r.probe_type === "ltm");
    const newRows = result.summary.filter((r) => r.probe_type === "new");

    return [
      {
        id: "ltm_obs",
        label: "LTM Probe (Simulated)",
        strokeClass: "stroke-memsim-steel",
        fillClass: "bg-memsim-steel fill-memsim-steel",
        points: ltmRows.map((r) => ({ x: r.set_size, y: r.mean_observed })),
      },
      {
        id: "ltm_pred",
        label: "LTM Probe (Model p_true)",
        strokeClass: "stroke-memsim-sky",
        fillClass: "bg-memsim-sky fill-memsim-sky",
        dashed: true,
        points: ltmRows.map((r) => ({ x: r.set_size, y: r.mean_predicted })),
      },
      {
        id: "new_obs",
        label: "Novel Probe (Simulated)",
        strokeClass: "stroke-memsim-peach",
        fillClass: "bg-memsim-peach fill-memsim-peach",
        points: newRows.map((r) => ({ x: r.set_size, y: r.mean_observed })),
      },
    ].filter((s) => s.points.length > 0);
  }, [result]);

  return (
    <div className="grid gap-5 xl:grid-cols-12">
      <div className="space-y-4 xl:col-span-5">
        <Card
          title="Simulation Controls"
          subtitle="Deterministic NumPy Generator seed"
          badge={<Badge variant="synthetic">Synthetic Data</Badge>}
        >
          <div className="space-y-4">
            <div>
              <p className="mb-1.5 text-xs font-semibold text-slate-700">Generating Model</p>
              <div className="grid grid-cols-3 gap-2">
                {(["boosting", "chunking", "offloading"] as ModelName[]).map((name) => (
                  <button
                    key={name}
                    type="button"
                    onClick={() => setSelectedModel(name)}
                    className={`cursor-pointer rounded-xl border px-3 py-2 text-xs font-semibold capitalize transition-all ${
                      selectedModel === name
                        ? "border-memsim-steel bg-memsim-steel text-white shadow-xs"
                        : "border-memsim-sky bg-white text-slate-700 hover:bg-memsim-sky/20"
                    }`}
                  >
                    {name}
                  </button>
                ))}
              </div>
            </div>

            {activeSpec && (
              <div className="space-y-2.5">
                {activeSpec.parameters.map((spec) => (
                  <SliderControl
                    key={spec.name}
                    label={spec.name}
                    value={params[spec.name] ?? spec.default}
                    min={spec.lower}
                    max={spec.upper}
                    step={spec.name === "capacity" ? 0.1 : 0.02}
                    description={spec.description}
                    onChange={(val) => setParams((prev) => ({ ...prev, [spec.name]: val }))}
                  />
                ))}
              </div>
            )}

            <DesignControlsPanel design={design} onChange={setDesign} />

            <div className="flex flex-wrap items-end justify-between gap-3">
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-700">Random Seed</label>
                <input
                  type="number"
                  min={0}
                  value={seed}
                  onChange={(e) => setSeed(Math.max(0, Number(e.target.value) || 0))}
                  className="w-28 rounded-xl border border-memsim-sky bg-white px-3 py-2 text-xs font-mono text-slate-800"
                />
              </div>

              <PrimaryButton onClick={handleRunSimulation} loading={loading}>
                Run Simulation
              </PrimaryButton>
            </div>
          </div>
        </Card>
      </div>

      <div className="space-y-5 xl:col-span-7">
        {error && <AlertBanner variant="error" title="Simulation Error" message={error} />}

        {result ? (
          <>
            <Card
              title={`Simulated Behavioural Outcomes: ${result.metadata.model_name.toUpperCase()}`}
              subtitle={`Seed ${result.metadata.seed} • ${result.metadata.n_trials} synthetic trials`}
              badge={<Badge variant="synthetic">Synthetic Model Output</Badge>}
            >
              <div className="mb-4 grid gap-3 sm:grid-cols-3">
                <StatTile label="Generating Model" value={result.metadata.model_name} />
                <StatTile label="Total Trials" value={String(result.metadata.n_trials)} />
                <StatTile label="Seed" value={String(result.metadata.seed)} />
              </div>

              <AccuracyLineChart series={chartSeries} yLabel="Simulated & Predicted Accuracy" />

              <div className="mt-4 flex justify-end">
                <PrimaryButton
                  variant="peach"
                  onClick={() =>
                    onSendTrialsToCompare(
                      result.trials,
                      `${result.metadata.model_name} (seed=${result.metadata.seed}, n=${result.metadata.n_trials})`
                    )
                  }
                >
                  Fit & Compare on These Trials
                </PrimaryButton>
              </div>
            </Card>

            <Card title="Sample Trial-Level Data (First 12 Rows)">
              <DataTable
                columns={[
                  { key: "trial_index", label: "Trial" },
                  { key: "set_size", label: "N" },
                  { key: "n_ltm", label: "LTM" },
                  { key: "chunk_size", label: "Chunk" },
                  { key: "ltm_strength", label: "s" },
                  { key: "probe_type", label: "Probe" },
                  { key: "p_correct_true", label: "p_true" },
                  { key: "observed", label: "Observed" },
                ]}
                rows={result.trials.slice(0, 12) as unknown as Array<Record<string, unknown>>}
              />
            </Card>
          </>
        ) : (
          <Card title="Simulated Results">
            <p className="py-12 text-center text-sm text-slate-500">
              Select a model, configure parameters and trial conditions, and click{" "}
              <strong>Run Simulation</strong> to generate reproducible synthetic trials.
            </p>
          </Card>
        )}
      </div>
    </div>
  );
}
