import type {
  CompareResponse,
  DistinguishabilityResponse,
  ExportReportResponse,
  HealthResponse,
  ManifestResponse,
  ModelName,
  ModelRecoveryResponse,
  ModelSpec,
  ParameterRecoveryResponse,
  SimulationResponse,
  SweepResponse,
  TrialDesignPayload,
  TrialRow,
} from "../types/memsim";

const API_BASE =
  (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, "") ??
  "http://127.0.0.1:8000/api/v1";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    let detail = `HTTP ${response.status}`;
    try {
      const payload = (await response.json()) as { detail?: unknown };
      if (typeof payload.detail === "string") {
        detail = payload.detail;
      } else if (payload.detail) {
        detail = JSON.stringify(payload.detail);
      }
    } catch {
      // Keep status message if response body is not JSON.
    }
    throw new ApiError(detail, response.status);
  }

  return (await response.json()) as T;
}

export const memsimApi = {
  getHealth: () => requestJson<HealthResponse>("/health"),

  getModels: () => requestJson<{ models: ModelSpec[] }>("/models"),

  simulate: (payload: {
    model_name: ModelName;
    design: TrialDesignPayload;
    params?: Record<string, number>;
    seed: number;
    shuffle?: boolean;
  }) =>
    requestJson<SimulationResponse>("/simulate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  sweep: (payload: {
    design: TrialDesignPayload;
    model_params?: Record<string, Record<string, number>>;
    model_names?: ModelName[];
  }) =>
    requestJson<SweepResponse>("/sweep", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  compare: (payload: {
    trials: TrialRow[];
    observed: number[];
    model_names?: ModelName[];
    n_folds: number;
    n_restarts: number;
    seed: number;
    min_cv_margin: number;
    min_bic_margin: number;
    provenance?: {
      dataset_id: string;
      source_type: string;
      citation: string;
      licence: string;
      audit_status: string;
      notes?: string;
      seed?: number | null;
    };
  }) =>
    requestJson<CompareResponse>("/compare", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  runParameterRecovery: (payload: {
    model_name: ModelName;
    design: TrialDesignPayload;
    n_runs: number;
    n_restarts: number;
    seed: number;
  }) =>
    requestJson<ParameterRecoveryResponse>("/recovery/parameters", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  runModelRecovery: (payload: {
    design: TrialDesignPayload;
    n_runs_per_model: number;
    n_folds: number;
    n_restarts: number;
    seed: number;
    min_cv_margin: number;
    min_bic_margin: number;
  }) =>
    requestJson<ModelRecoveryResponse>("/recovery/models", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  evaluateDistinguishability: (payload: {
    design: TrialDesignPayload;
    model_params?: Record<string, Record<string, number>>;
    overlap_diff_threshold: number;
    separation_jsd_threshold: number;
  }) =>
    requestJson<DistinguishabilityResponse>("/distinguishability", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getManifest: (seed: number) =>
    requestJson<ManifestResponse>(`/reproducibility/manifest?seed=${encodeURIComponent(seed)}`, {
      method: "POST",
    }),

  exportReport: (payload: {
    design: TrialDesignPayload;
    output_subdir: string;
    n_runs_param: number;
    n_runs_model: number;
    seed: number;
  }) =>
    requestJson<ExportReportResponse>("/report/export", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};
