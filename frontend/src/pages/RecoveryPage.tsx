import { useState } from "react";
import { memsimApi } from "../api/client";
import type {
  ModelName,
  ModelRecoveryResponse,
  ParameterRecoveryResponse,
  TrialDesignPayload,
} from "../types/memsim";
import { MatrixHeatmap } from "../components/charts/MatrixHeatmap";
import { RecoveryScatterChart } from "../components/charts/RecoveryScatterChart";
import { DesignControlsPanel } from "../components/ui/DesignControlsPanel";
import {
  AlertBanner,
  Badge,
  Card,
  DataTable,
  PrimaryButton,
  StatTile,
} from "../components/ui/Primitives";

const RECOVERY_DESIGN: TrialDesignPayload = {
  set_sizes: [2, 4, 6, 8],
  n_ltm_values: [1, 2, 4],
  ltm_strengths: [0.5, 1.0],
  chunk_sizes: [1, 2],
  probe_types: ["ltm", "new"],
  n_alternatives: 3,
  repeats_per_condition: 20,
};

export function RecoveryPage() {
  const [tab, setTab] = useState<"parameter" | "model">("parameter");
  const [design, setDesign] = useState<TrialDesignPayload>(RECOVERY_DESIGN);
  const [modelName, setModelName] = useState<ModelName>("boosting");
  const [nRuns, setNRuns] = useState(6);
  const [nRunsPerModel, setNRunsPerModel] = useState(3);
  const [seed, setSeed] = useState(42);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [paramRes, setParamRes] = useState<ParameterRecoveryResponse | null>(null);
  const [modelRes, setModelRes] = useState<ModelRecoveryResponse | null>(null);

  const runParameterRecovery = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await memsimApi.runParameterRecovery({
        model_name: modelName,
        design,
        n_runs: nRuns,
        n_restarts: 4,
        seed,
      });
      setParamRes(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Parameter recovery failed.");
    } finally {
      setLoading(false);
    }
  };

  const runModelRecovery = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await memsimApi.runModelRecovery({
        design,
        n_runs_per_model: nRunsPerModel,
        n_folds: 0,
        n_restarts: 3,
        seed,
        min_cv_margin: 2.0,
        min_bic_margin: 2.0,
      });
      setModelRes(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Model recovery failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-5">
      <Card
        title="Recovery Experiments"
        subtitle="Repeated synthetic simulations with deterministic child seeds"
        badge={<Badge variant="synthetic">Synthetic Ground Truth</Badge>}
      >
        <div className="mb-4 flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => setTab("parameter")}
            className={`cursor-pointer rounded-xl border px-4 py-2 text-xs font-semibold transition-all ${
              tab === "parameter"
                ? "border-memsim-steel bg-memsim-steel text-white"
                : "border-memsim-sky bg-white text-slate-700 hover:bg-memsim-sky/20"
            }`}
          >
            Parameter Recovery
          </button>
          <button
            type="button"
            onClick={() => setTab("model")}
            className={`cursor-pointer rounded-xl border px-4 py-2 text-xs font-semibold transition-all ${
              tab === "model"
                ? "border-memsim-steel bg-memsim-steel text-white"
                : "border-memsim-sky bg-white text-slate-700 hover:bg-memsim-sky/20"
            }`}
          >
            Model Recovery (Confusion Matrix)
          </button>
        </div>

        <DesignControlsPanel design={design} onChange={setDesign} />

        <div className="mt-4 flex flex-wrap items-end justify-between gap-3">
          <div className="flex flex-wrap gap-3">
            {tab === "parameter" ? (
              <>
                <div>
                  <label className="mb-1 block text-xs font-semibold text-slate-700">Model</label>
                  <select
                    value={modelName}
                    onChange={(e) => setModelName(e.target.value as ModelName)}
                    className="rounded-xl border border-memsim-sky bg-white px-3 py-1.5 text-xs"
                  >
                    <option value="boosting">Boosting</option>
                    <option value="chunking">Chunking</option>
                    <option value="offloading">Offloading</option>
                  </select>
                </div>
                <div>
                  <label className="mb-1 block text-xs font-semibold text-slate-700">Repeated Runs</label>
                  <input
                    type="number"
                    min={2}
                    max={30}
                    value={nRuns}
                    onChange={(e) => setNRuns(Math.max(2, Number(e.target.value) || 2))}
                    className="w-24 rounded-xl border border-memsim-sky bg-white px-3 py-1.5 text-xs"
                  />
                </div>
              </>
            ) : (
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-700">Runs / Model</label>
                <input
                  type="number"
                  min={1}
                  max={20}
                  value={nRunsPerModel}
                  onChange={(e) => setNRunsPerModel(Math.max(1, Number(e.target.value) || 1))}
                  className="w-28 rounded-xl border border-memsim-sky bg-white px-3 py-1.5 text-xs"
                />
              </div>
            )}

            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700">Seed</label>
              <input
                type="number"
                min={0}
                value={seed}
                onChange={(e) => setSeed(Math.max(0, Number(e.target.value) || 0))}
                className="w-24 rounded-xl border border-memsim-sky bg-white px-3 py-1.5 text-xs font-mono"
              />
            </div>
          </div>

          <PrimaryButton
            loading={loading}
            onClick={tab === "parameter" ? runParameterRecovery : runModelRecovery}
          >
            {tab === "parameter" ? "Run Parameter Recovery" : "Run Model Recovery"}
          </PrimaryButton>
        </div>
      </Card>

      {error && <AlertBanner variant="error" title="Recovery Error" message={error} />}

      {tab === "parameter" && paramRes && (
        <div className="space-y-5">
          <div className="grid gap-3 sm:grid-cols-4">
            <StatTile label="Model" value={paramRes.model_name} />
            <StatTile label="Total Runs" value={String(paramRes.n_runs)} />
            <StatTile
              label="Convergence Rate"
              value={`${(paramRes.convergence_rate * 100).toFixed(1)}%`}
            />
            <StatTile
              label="Boundary Hit Rate"
              value={`${(paramRes.any_boundary_hit_rate * 100).toFixed(1)}%`}
              accent={paramRes.any_boundary_hit_rate > 0}
            />
          </div>

          <Card title="True vs. Estimated Parameter Recovery">
            <div className="grid gap-4 md:grid-cols-3">
              {paramRes.summary_table.map((row) => {
                const points = paramRes.runs.map((run) => ({
                  trueVal: Number(run[`true_${row.parameter}`]),
                  estVal: Number(run[`est_${row.parameter}`]),
                }));
                return (
                  <RecoveryScatterChart
                    key={row.parameter}
                    title={row.parameter}
                    points={points}
                    pearsonR={row.pearson_r}
                    rmse={row.rmse}
                  />
                );
              })}
            </div>
          </Card>

          <div className="grid gap-5 lg:grid-cols-2">
            <Card title="Recovery Metrics Summary">
              <DataTable
                columns={[
                  { key: "parameter", label: "Parameter" },
                  { key: "bias", label: "Bias" },
                  { key: "mae", label: "MAE" },
                  { key: "rmse", label: "RMSE" },
                  { key: "pearson_r", label: "Pearson r" },
                  { key: "boundary_hit_rate", label: "Bound Rate" },
                ]}
                rows={paramRes.summary_table as unknown as Array<Record<string, unknown>>}
              />
            </Card>

            <Card title="Parameter Estimate Trade-Off Correlation Matrix">
              <MatrixHeatmap
                rows={paramRes.estimate_correlation_matrix}
                indexKey="index"
                valueColumns={paramRes.summary_table.map((r) => r.parameter)}
                maxScale={1}
              />
            </Card>
          </div>
        </div>
      )}

      {tab === "model" && modelRes && (
        <div className="space-y-5">
          <div className="grid gap-3 sm:grid-cols-3">
            <StatTile
              label="Correct Recovery Rate"
              value={`${(modelRes.overall_recovery_rate * 100).toFixed(1)}%`}
            />
            <StatTile
              label="Inconclusive Rate"
              value={`${(modelRes.overall_inconclusive_rate * 100).toFixed(1)}%`}
              accent
            />
            <StatTile
              label="Misclassification Rate"
              value={`${(modelRes.overall_misclassification_rate * 100).toFixed(1)}%`}
            />
          </div>

          <div className="grid gap-5 lg:grid-cols-2">
            <Card
              title="Model Recovery Confusion Proportions"
              subtitle="Rows: Generating model | Columns: Recovered outcome (including 'inconclusive')"
            >
              <MatrixHeatmap
                rows={modelRes.confusion_proportions}
                indexKey="generating_model"
                valueColumns={["boosting", "chunking", "offloading", "inconclusive"]}
                maxScale={1}
              />
            </Card>

            <Card
              title="Inversion Matrix P(Generating | Selected)"
              subtitle="Conditional confidence when a specific model is selected"
            >
              <MatrixHeatmap
                rows={modelRes.inversion_matrix}
                indexKey="generating_model"
                valueColumns={["boosting", "chunking", "offloading"]}
                maxScale={1}
              />
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}
