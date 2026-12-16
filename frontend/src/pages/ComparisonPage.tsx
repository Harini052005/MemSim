import { useMemo, useState } from "react";
import { memsimApi } from "../api/client";
import type { CompareResponse, TrialRow } from "../types/memsim";
import { AccuracyLineChart } from "../components/charts/AccuracyLineChart";
import {
  AlertBanner,
  Badge,
  Card,
  DataTable,
  PrimaryButton,
  StatTile,
} from "../components/ui/Primitives";

export function ComparisonPage({
  importedTrials,
  importedSourceLabel,
}: {
  importedTrials: TrialRow[] | null;
  importedSourceLabel: string | null;
}) {
  const [nFolds, setNFolds] = useState(4);
  const [minMargin, setMinMargin] = useState(2.0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<CompareResponse | null>(null);
  const [activeDatasetNote, setActiveDatasetNote] = useState<string | null>(importedSourceLabel);

  const runComparisonOnTrials = async (trials: TrialRow[], label: string) => {
    setLoading(true);
    setError(null);
    setActiveDatasetNote(label);
    try {
      const observed = trials.map((t) => Number(t.observed));
      const res = await memsimApi.compare({
        trials,
        observed,
        n_folds: nFolds,
        n_restarts: 4,
        seed: 42,
        min_cv_margin: minMargin,
        min_bic_margin: minMargin,
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Comparison failed.");
    } finally {
      setLoading(false);
    }
  };

  const runPresetComparison = async (preset: "separable" | "indistinguishable") => {
    setLoading(true);
    setError(null);
    try {
      const sim =
        preset === "separable"
          ? await memsimApi.simulate({
              model_name: "offloading",
              design: {
                set_sizes: [2, 4, 6, 8],
                n_ltm_values: [1, 2, 4],
                ltm_strengths: [1.0],
                chunk_sizes: [1, 2],
                probe_types: ["ltm", "new"],
                n_alternatives: 3,
                repeats_per_condition: 25,
              },
              params: { capacity: 3.0, baseline_fidelity: 0.75, offload_prob: 0.85 },
              seed: 101,
            })
          : await memsimApi.simulate({
              model_name: "boosting",
              design: {
                set_sizes: [2, 4],
                n_ltm_values: [1],
                ltm_strengths: [0.0],
                chunk_sizes: [2],
                probe_types: ["ltm", "new"],
                n_alternatives: 3,
                repeats_per_condition: 12,
              },
              seed: 88,
            });
      await runComparisonOnTrials(
        sim.trials,
        preset === "separable"
          ? "Preset: Separable Offloading Benchmark (seed=101)"
          : "Preset: Indistinguishable Benchmark (s=0.0, seed=88)"
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Preset simulation failed.");
      setLoading(false);
    }
  };

  const predictiveSeries = useMemo(() => {
    if (!result) return [];
    const topName = result.selected_model ?? String(result.summary_table[0]?.model ?? "boosting");
    const pc = result.predictive_checks[topName];
    if (!pc) return [];

    const ltmCells = pc.cell_summary.filter((c) => c.probe_type === "ltm");
    const newCells = pc.cell_summary.filter((c) => c.probe_type === "new");

    return [
      {
        id: "obs_ltm",
        label: "Observed (LTM)",
        strokeClass: "stroke-memsim-steel",
        fillClass: "bg-memsim-steel fill-memsim-steel",
        points: ltmCells.map((c) => ({ x: c.set_size, y: c.observed_accuracy })),
      },
      {
        id: "pred_ltm",
        label: `Predicted ${topName} (LTM)`,
        strokeClass: "stroke-memsim-sky",
        fillClass: "bg-memsim-sky fill-memsim-sky",
        dashed: true,
        points: ltmCells.map((c) => ({ x: c.set_size, y: c.predicted_accuracy })),
      },
      {
        id: "obs_new",
        label: "Observed (New)",
        strokeClass: "stroke-memsim-peach",
        fillClass: "bg-memsim-peach fill-memsim-peach",
        points: newCells.map((c) => ({ x: c.set_size, y: c.observed_accuracy })),
      },
    ].filter((s) => s.points.length > 0);
  }, [result]);

  return (
    <div className="space-y-5">
      <Card
        title="Model Fitting & Comparison Pipeline"
        subtitle="Multi-start MLE + Stratified K-Fold Cross-Validation + Predictive Checks"
        badge={<Badge variant="synthetic">Synthetic Benchmark</Badge>}
      >
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div className="flex flex-wrap gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700">CV Folds (0 = BIC only)</label>
              <input
                type="number"
                min={0}
                max={10}
                value={nFolds}
                onChange={(e) => setNFolds(Math.max(0, Number(e.target.value) || 0))}
                className="w-28 rounded-xl border border-memsim-sky bg-white px-3 py-1.5 text-xs"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700">Min Selection Margin</label>
              <input
                type="number"
                min={0}
                step={0.5}
                value={minMargin}
                onChange={(e) => setMinMargin(Math.max(0, Number(e.target.value) || 0))}
                className="w-28 rounded-xl border border-memsim-sky bg-white px-3 py-1.5 text-xs"
              />
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            {importedTrials && (
              <PrimaryButton
                loading={loading}
                onClick={() =>
                  runComparisonOnTrials(importedTrials, importedSourceLabel ?? "Simulator Trials")
                }
              >
                Compare Simulator Trials
              </PrimaryButton>
            )}
            <PrimaryButton
              variant="secondary"
              loading={loading}
              onClick={() => runPresetComparison("separable")}
            >
              Run Separable Preset
            </PrimaryButton>
            <PrimaryButton
              variant="peach"
              loading={loading}
              onClick={() => runPresetComparison("indistinguishable")}
            >
              Run Inconclusive Preset (s=0)
            </PrimaryButton>
          </div>
        </div>
        {activeDatasetNote && (
          <p className="mt-3 text-xs text-slate-600">
            Active dataset: <strong>{activeDatasetNote}</strong>
          </p>
        )}
      </Card>

      {error && <AlertBanner variant="error" title="Comparison Failed" message={error} />}

      {result && (
        <>
          {result.is_inconclusive ? (
            <AlertBanner
              variant="warning"
              title="Inconclusive — Insufficient Evidence"
              message={result.inconclusive_reason ?? "Models could not be reliably separated."}
            />
          ) : (
            <AlertBanner
              variant="success"
              title={`Selected Model: ${result.selected_model?.toUpperCase()}`}
              message={`Selected under ${result.selection_criterion} above minimum margin ${minMargin}. Note: synthetic model recovery validates fit behaviour, not human empirical truth.`}
            />
          )}

          {result.warnings.length > 0 && (
            <AlertBanner
              variant="warning"
              title={`Optimizer & Diagnostic Warnings (${result.warnings.length})`}
              message={
                <ul className="list-disc space-y-0.5 pl-4">
                  {result.warnings.map((w, idx) => (
                    <li key={idx}>{w}</li>
                  ))}
                </ul>
              }
            />
          )}

          <Card title="Model Comparison Metrics">
            <DataTable
              columns={[
                { key: "model", label: "Model" },
                { key: "log_likelihood", label: "Log-Lik" },
                { key: "aic", label: "AIC" },
                { key: "aic_weight", label: "AIC Wt" },
                { key: "bic", label: "BIC" },
                { key: "bic_weight", label: "BIC Wt" },
                ...(nFolds >= 2
                  ? [
                      { key: "cv_log_likelihood", label: "CV Log-Lik" },
                      { key: "delta_cv_ll", label: "Delta CV" },
                    ]
                  : []),
                { key: "converged", label: "Converged" },
                { key: "boundary_hit_count", label: "Bound Hits" },
              ]}
              rows={result.summary_table as Array<Record<string, unknown>>}
            />
          </Card>

          <div className="grid gap-5 lg:grid-cols-2">
            <Card title="Fitted Parameters & Standard Errors">
              <div className="space-y-3">
                {Object.values(result.fit_results).map((fit) => (
                  <div
                    key={fit.model_name}
                    className="rounded-xl border border-memsim-sky/40 bg-memsim-cream/40 p-3"
                  >
                    <div className="mb-2 flex items-center justify-between">
                      <span className="text-xs font-bold uppercase text-slate-800">
                        {fit.model_name}
                      </span>
                      <Badge variant={fit.hessian_invertible ? "primary" : "warning"}>
                        {fit.hessian_invertible ? "SE Available" : "SE Unavailable"}
                      </Badge>
                    </div>
                    <div className="grid gap-2 sm:grid-cols-3">
                      {Object.entries(fit.parameters).map(([pName, val]) => {
                        const se = fit.parameter_se[pName];
                        return (
                          <StatTile
                            key={pName}
                            label={pName}
                            value={val.toFixed(3)}
                            hint={`SE: ${se === null ? "N/A" : se.toFixed(3)}`}
                          />
                        );
                      })}
                    </div>
                  </div>
                ))}
              </div>
            </Card>

            <Card title="Predictive Check (Observed vs. Predicted)">
              <AccuracyLineChart series={predictiveSeries} yLabel="Cell Accuracy" />
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
