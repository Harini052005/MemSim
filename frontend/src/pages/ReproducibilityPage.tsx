import { useEffect, useState } from "react";
import { Download, FileCheck2 } from "lucide-react";
import { memsimApi } from "../api/client";
import type { ExportReportResponse, ManifestResponse } from "../types/memsim";
import {
  AlertBanner,
  Badge,
  Card,
  DataTable,
  PrimaryButton,
  StatTile,
} from "../components/ui/Primitives";

export function ReproducibilityPage() {
  const [seed, setSeed] = useState(42);
  const [exportSubdir, setExportSubdir] = useState("frontend_report");
  const [manifestData, setManifestData] = useState<ManifestResponse | null>(null);
  const [exportRes, setExportRes] = useState<ExportReportResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadManifest = async (targetSeed: number) => {
    try {
      const res = await memsimApi.getManifest(targetSeed);
      setManifestData(res);
    } catch {
      // Handled by global health alert when backend is offline.
    }
  };

  useEffect(() => {
    void loadManifest(seed);
  }, []);

  const handleExportReport = async () => {
    setLoading(true);
    setError(null);
    try {
      const [manifest, exported] = await Promise.all([
        memsimApi.getManifest(seed),
        memsimApi.exportReport({
          design: {
            set_sizes: [2, 4, 6, 8],
            n_ltm_values: [1, 2, 4],
            ltm_strengths: [0.0, 0.5, 1.0],
            chunk_sizes: [1, 2],
            probe_types: ["ltm", "new"],
            n_alternatives: 3,
            repeats_per_condition: 15,
          },
          output_subdir: exportSubdir,
          n_runs_param: 3,
          n_runs_model: 2,
          seed,
        }),
      ]);
      setManifestData(manifest);
      setExportRes(exported);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Export failed.");
    } finally {
      setLoading(false);
    }
  };

  const downloadManifestJson = () => {
    if (!manifestData) return;
    const blob = new Blob([JSON.stringify(manifestData, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `memsim_manifest_seed_${seed}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-5">
      <Card
        title="Data Provenance & Candidate Dataset Audit"
        subtitle="Strict gating per docs/dataset_audit.md and MemSim_Project_Specification.md"
        badge={<Badge variant="synthetic">Active: Synthetic Benchmark</Badge>}
      >
        {manifestData ? (
          <DataTable
            columns={[
              { key: "dataset_id", label: "Candidate Dataset" },
              { key: "decision", label: "Audit Decision" },
            ]}
            rows={manifestData.dataset_audit_summary.audited_candidates}
          />
        ) : (
          <p className="text-xs text-slate-500">Connect to backend to inspect live audit summary.</p>
        )}
      </Card>

      {manifestData && (
        <Card title="Runtime Environment & Reproducibility Manifest">
          <div className="mb-4 grid gap-3 sm:grid-cols-4">
            <StatTile label="MemSim Version" value={manifestData.manifest.memsim_version} />
            <StatTile label="Python Version" value={manifestData.manifest.python_version} />
            <StatTile label="Active Seed" value={String(manifestData.manifest.seed)} />
            <StatTile
              label="Data Mode"
              value={manifestData.manifest.is_synthetic ? "Synthetic" : "Empirical"}
              accent
            />
          </div>

          <div className="grid gap-2 sm:grid-cols-4">
            {Object.entries(manifestData.manifest.packages).map(([pkg, ver]) => (
              <div
                key={pkg}
                className="flex items-center justify-between rounded-xl border border-memsim-sky/40 bg-memsim-cream/50 px-3 py-2 text-xs"
              >
                <span className="font-mono font-semibold text-slate-700">{pkg}</span>
                <span className="text-slate-600">{ver}</span>
              </div>
            ))}
          </div>

          <div className="mt-4 flex justify-end">
            <PrimaryButton variant="secondary" onClick={downloadManifestJson}>
              <Download className="h-4 w-4" /> Download Manifest JSON
            </PrimaryButton>
          </div>
        </Card>
      )}

      <Card
        title="Generate & Export Reproducible Report Bundle"
        subtitle="Exports verified CSV tables, Matplotlib PNG figures, and run_manifest.json into backend/outputs/"
      >
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div className="flex flex-wrap gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700">Output Subfolder</label>
              <input
                type="text"
                value={exportSubdir}
                onChange={(e) => setExportSubdir(e.target.value)}
                className="w-48 rounded-xl border border-memsim-sky bg-white px-3 py-1.5 text-xs"
              />
            </div>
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

          <PrimaryButton loading={loading} onClick={handleExportReport}>
            <FileCheck2 className="h-4 w-4" /> Export Tables & Figures
          </PrimaryButton>
        </div>

        {error && (
          <div className="mt-4">
            <AlertBanner variant="error" title="Export Failed" message={error} />
          </div>
        )}

        {exportRes && (
          <div className="mt-4 space-y-2 rounded-xl border border-memsim-sky/50 bg-memsim-cream/50 p-4">
            <p className="text-xs font-semibold text-slate-800">
              Exported successfully to <code className="font-mono">{exportRes.output_dir}</code>:
            </p>
            <ul className="grid gap-1.5 text-xs text-slate-700 sm:grid-cols-2">
              {Object.entries(exportRes.artifacts).map(([key, path]) => (
                <li key={key} className="truncate font-mono text-[11px]">
                  {key}: {path}
                </li>
              ))}
            </ul>
          </div>
        )}
      </Card>
    </div>
  );
}
