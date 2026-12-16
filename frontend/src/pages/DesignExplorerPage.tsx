import { useMemo, useState } from "react";
import { memsimApi } from "../api/client";
import type {
  DistinguishabilityResponse,
  SweepResponse,
  TrialDesignPayload,
} from "../types/memsim";
import { AccuracyLineChart } from "../components/charts/AccuracyLineChart";
import { HorizontalBarChart } from "../components/charts/HorizontalBarChart";
import { DesignControlsPanel } from "../components/ui/DesignControlsPanel";
import {
  AlertBanner,
  Badge,
  Card,
  DataTable,
  PrimaryButton,
  StatTile,
} from "../components/ui/Primitives";

const EXPLORER_DESIGN: TrialDesignPayload = {
  set_sizes: [2, 4, 6, 8],
  n_ltm_values: [1, 2, 4],
  ltm_strengths: [0.0, 0.5, 1.0],
  chunk_sizes: [1, 2],
  probe_types: ["ltm", "new"],
  n_alternatives: 3,
  repeats_per_condition: 1,
};

export function DesignExplorerPage() {
  const [design, setDesign] = useState<TrialDesignPayload>(EXPLORER_DESIGN);
  const [probeFilter, setProbeFilter] = useState<"new" | "ltm">("new");
  const [chunkFilter, setChunkFilter] = useState<number>(2);
  const [strengthFilter, setStrengthFilter] = useState<number>(1.0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sweepRes, setSweepRes] = useState<SweepResponse | null>(null);
  const [distRes, setDistRes] = useState<DistinguishabilityResponse | null>(null);

  const handleRunSweep = async () => {
    setLoading(true);
    setError(null);
    try {
      const matchedParams = {
        boosting: { capacity: 3.0, baseline_fidelity: 0.75, boost_gain: 0.8 },
        chunking: { capacity: 3.0, baseline_fidelity: 0.75, chunk_efficiency: 0.8 },
        offloading: { capacity: 3.0, baseline_fidelity: 0.75, offload_prob: 0.8 },
      };
      const [sweep, dist] = await Promise.all([
        memsimApi.sweep({ design, model_params: matchedParams }),
        memsimApi.evaluateDistinguishability({
          design,
          model_params: matchedParams,
          overlap_diff_threshold: 0.03,
          separation_jsd_threshold: 0.01,
        }),
      ]);
      setSweepRes(sweep);
      setDistRes(dist);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Design sweep failed.");
    } finally {
      setLoading(false);
    }
  };

  const curveSeries = useMemo(() => {
    if (!sweepRes) return [];
    const slice = sweepRes.long_predictions.filter(
      (r) =>
        r.probe_type === probeFilter &&
        r.chunk_size === chunkFilter &&
        Math.abs(r.ltm_strength - strengthFilter) < 1e-6
    );
    const models = ["boosting", "chunking", "offloading"] as const;
    const styleMap = {
      boosting: { stroke: "stroke-memsim-steel", fill: "bg-memsim-steel fill-memsim-steel" },
      chunking: { stroke: "stroke-memsim-peach", fill: "bg-memsim-peach fill-memsim-peach" },
      offloading: { stroke: "stroke-slate-700", fill: "bg-slate-700 fill-slate-700" },
    };

    return models.map((m) => {
      const bySetSize = new Map<number, number[]>();
      for (const row of slice.filter((r) => r.model === m)) {
        const list = bySetSize.get(row.set_size) ?? [];
        list.push(row.p_correct);
        bySetSize.set(row.set_size, list);
      }
      const points = Array.from(bySetSize.entries())
        .map(([x, vals]) => ({ x, y: vals.reduce((a, b) => a + b, 0) / vals.length }))
        .sort((a, b) => a.x - b.x);
      return {
        id: m,
        label: m.charAt(0).toUpperCase() + m.slice(1),
        strokeClass: styleMap[m].stroke,
        fillClass: styleMap[m].fill,
        points,
      };
    });
  }, [sweepRes, probeFilter, chunkFilter, strengthFilter]);

  const topBars = useMemo(() => {
    if (!distRes) return [];
    return distRes.condition_table.slice(0, 10).map((row) => ({
      label: `N=${row.set_size}, LTM=${row.n_ltm}, c=${row.chunk_size}, s=${Number(row.ltm_strength).toFixed(1)}, ${row.probe_type}`,
      value: Number(row.min_pairwise_jsd),
      status: String(row.separability_status),
    }));
  }, [distRes]);

  return (
    <div className="space-y-5">
      <Card
        title="Experimental Design Explorer"
        subtitle="Compare predictions across task conditions using Bernoulli Jensen–Shannon Divergence"
        badge={<Badge variant="synthetic">Simulated Predictions</Badge>}
      >
        <DesignControlsPanel design={design} onChange={setDesign} showRepeats={false} />
        <div className="mt-4 flex justify-end">
          <PrimaryButton loading={loading} onClick={handleRunSweep}>
            Run Condition Sweep
          </PrimaryButton>
        </div>
      </Card>

      {error && <AlertBanner variant="error" title="Sweep Error" message={error} />}

      {distRes && (
        <>
          <div className="grid gap-3 sm:grid-cols-3">
            <StatTile label="Total Conditions" value={String(distRes.condition_table.length)} />
            <StatTile label="Separating Conditions" value={String(distRes.separating_count)} />
            <StatTile label="Overlapping Conditions" value={String(distRes.overlapping_count)} accent />
          </div>

          <AlertBanner
            variant="info"
            title="Distinguishability Assumptions & Limitations"
            message={
              <ul className="list-disc space-y-0.5 pl-4">
                {distRes.limitations.map((lim, idx) => (
                  <li key={idx}>{lim}</li>
                ))}
              </ul>
            }
          />

          <div className="grid gap-5 lg:grid-cols-2">
            <Card title="Model Divergence by Set Size">
              <div className="mb-3 flex flex-wrap gap-2">
                <select
                  value={probeFilter}
                  onChange={(e) => setProbeFilter(e.target.value as "new" | "ltm")}
                  className="rounded-lg border border-memsim-sky bg-white px-2.5 py-1 text-xs"
                >
                  <option value="new">Probe: Novel (Spillover test)</option>
                  <option value="ltm">Probe: LTM</option>
                </select>
                <select
                  value={chunkFilter}
                  onChange={(e) => setChunkFilter(Number(e.target.value))}
                  className="rounded-lg border border-memsim-sky bg-white px-2.5 py-1 text-xs"
                >
                  {design.chunk_sizes.map((c) => (
                    <option key={c} value={c}>
                      Chunk size = {c}
                    </option>
                  ))}
                </select>
                <select
                  value={strengthFilter}
                  onChange={(e) => setStrengthFilter(Number(e.target.value))}
                  className="rounded-lg border border-memsim-sky bg-white px-2.5 py-1 text-xs"
                >
                  {design.ltm_strengths.map((s) => (
                    <option key={s} value={s}>
                      LTM strength s = {s.toFixed(1)}
                    </option>
                  ))}
                </select>
              </div>
              <AccuracyLineChart series={curveSeries} yLabel="Predicted m-AFC Accuracy" />
            </Card>

            <Card
              title="Top Conditions by Min Pairwise JSD (bits)"
              subtitle="Dark steel blue = all 3 models separable | Peach = partially separable"
            >
              <HorizontalBarChart items={topBars} />
            </Card>
          </div>

          <Card title="Pairwise Model Separation Summary">
            <DataTable
              columns={[
                { key: "pair", label: "Model Pair" },
                { key: "mean_abs_diff", label: "Mean |Diff|" },
                { key: "max_abs_diff", label: "Max |Diff|" },
                { key: "mean_jsd_bits", label: "Mean JSD (bits)" },
                { key: "max_jsd_bits", label: "Max JSD (bits)" },
                { key: "n_separating_conditions", label: "# Separating Cells" },
              ]}
              rows={distRes.pairwise_summary as unknown as Array<Record<string, unknown>>}
            />
          </Card>

          <Card title="Condition-Level Distinguishability Table (Top 20)">
            <DataTable
              columns={[
                { key: "set_size", label: "N" },
                { key: "n_ltm", label: "LTM" },
                { key: "chunk_size", label: "Chunk" },
                { key: "ltm_strength", label: "s" },
                { key: "probe_type", label: "Probe" },
                { key: "boosting", label: "Boosting" },
                { key: "chunking", label: "Chunking" },
                { key: "offloading", label: "Offloading" },
                { key: "min_pairwise_jsd", label: "Min JSD" },
                { key: "separability_status", label: "Status" },
              ]}
              rows={distRes.condition_table.slice(0, 20) as Array<Record<string, unknown>>}
            />
          </Card>
        </>
      )}
    </div>
  );
}
