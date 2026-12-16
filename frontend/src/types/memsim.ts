export type ModelName = "boosting" | "chunking" | "offloading";

export interface ParameterSpec {
  name: string;
  lower: number;
  upper: number;
  default: number;
  description: string;
}

export interface ModelSpec {
  name: ModelName;
  parameters: ParameterSpec[];
}

export interface HealthResponse {
  status: string;
  memsim_version: string;
  models: ModelName[];
}

export interface TrialDesignPayload {
  set_sizes: number[];
  n_ltm_values: number[];
  ltm_strengths: number[];
  chunk_sizes: number[];
  probe_types: ("ltm" | "new")[];
  n_alternatives: number;
  repeats_per_condition: number;
}

export interface SimulationSummaryRow {
  set_size: number;
  probe_type: "ltm" | "new";
  n_trials: number;
  mean_observed: number;
  mean_predicted: number;
}

export interface TrialRow {
  trial_index: number;
  set_size: number;
  n_ltm: number;
  n_new: number;
  ltm_strength: number;
  chunk_size: number;
  probe_type: "ltm" | "new";
  n_alternatives: number;
  generating_model?: string;
  p_mem_true?: number;
  p_correct_true?: number;
  observed: number;
  is_synthetic?: boolean;
}

export interface SimulationResponse {
  metadata: {
    model_name: ModelName;
    parameters: Record<string, number>;
    seed: number;
    n_trials: number;
    design_config: Record<string, unknown>;
    is_synthetic: boolean;
  };
  summary: SimulationSummaryRow[];
  trials: TrialRow[];
}

export interface SweepResponse {
  is_synthetic: boolean;
  long_predictions: Array<{
    condition_id: number;
    set_size: number;
    n_ltm: number;
    n_new: number;
    ltm_strength: number;
    chunk_size: number;
    probe_type: "ltm" | "new";
    n_alternatives: number;
    model: ModelName;
    p_mem: number;
    p_correct: number;
    is_synthetic: boolean;
  }>;
  condition_spread: Array<Record<string, number | string | boolean>>;
}

export interface FitResultPayload {
  model_name: ModelName;
  parameters: Record<string, number>;
  parameter_se: Record<string, number | null>;
  log_likelihood: number;
  negative_log_likelihood: number;
  aic: number;
  bic: number;
  aicc: number | null;
  n_trials: number;
  n_params: number;
  converged: boolean;
  n_restarts: number;
  n_successful_restarts: number;
  restart_spread_nll: number;
  boundary_hits: string[];
  hessian_invertible: boolean;
  warnings: string[];
  seed: number;
}

export interface PredictiveCellRow {
  set_size: number;
  probe_type: "ltm" | "new";
  n_trials: number;
  observed_accuracy: number;
  predicted_accuracy: number;
  sim_mean_accuracy: number;
  ci_95_low: number;
  ci_95_high: number;
  residual: number;
  within_95_pi: boolean;
}

export interface PredictiveCheckPayload {
  model_name: ModelName;
  overall_observed_accuracy: number;
  overall_predicted_accuracy: number;
  mae: number;
  rmse: number;
  brier_score: number;
  mean_log_loss: number;
  calibration_coverage: number;
  cell_summary: PredictiveCellRow[];
}

export interface CompareResponse {
  provenance: {
    dataset_id: string;
    source_type: "synthetic" | "empirical";
    citation: string;
    licence: string;
    audit_status: string;
    notes: string;
    seed: number | null;
  };
  is_synthetic: boolean;
  selected_model: ModelName | null;
  is_inconclusive: boolean;
  inconclusive_reason: string | null;
  selection_criterion: string;
  warnings: string[];
  summary_table: Array<Record<string, number | string | boolean | null>>;
  fit_results: Record<string, FitResultPayload>;
  predictive_checks: Record<string, PredictiveCheckPayload>;
}

export interface ParameterRecoveryResponse {
  is_synthetic: boolean;
  model_name: ModelName;
  n_runs: number;
  seed: number;
  convergence_rate: number;
  any_boundary_hit_rate: number;
  summary_table: Array<{
    parameter: string;
    n_runs: number;
    n_evaluated: number;
    convergence_rate: number;
    boundary_hit_rate: number;
    bias: number;
    mae: number;
    rmse: number;
    pearson_r: number | null;
    spearman_r: number | null;
  }>;
  runs: Array<Record<string, number | string | boolean>>;
  estimate_correlation_matrix: Array<Record<string, number | string | null>>;
}

export interface ModelRecoveryResponse {
  is_synthetic: boolean;
  selection_criterion: string;
  n_runs_per_model: number;
  seed: number;
  overall_recovery_rate: number;
  overall_inconclusive_rate: number;
  overall_misclassification_rate: number;
  per_model_summary: Array<{
    generating_model: string;
    n_runs: number;
    recovery_rate: number;
    inconclusive_rate: number;
    misclassification_rate: number;
  }>;
  confusion_matrix: Array<Record<string, number | string>>;
  confusion_proportions: Array<Record<string, number | string | null>>;
  inversion_matrix: Array<Record<string, number | string | null>>;
  runs: Array<Record<string, unknown>>;
}

export interface DistinguishabilityResponse {
  is_synthetic: boolean;
  criterion_name: string;
  overlap_diff_threshold: number;
  separation_jsd_threshold: number;
  limitations: string[];
  pairwise_summary: Array<{
    pair: string;
    mean_abs_diff: number;
    max_abs_diff: number;
    mean_jsd_bits: number;
    max_jsd_bits: number;
    n_separating_conditions: number;
  }>;
  condition_table: Array<Record<string, number | string | boolean>>;
  overlapping_count: number;
  separating_count: number;
}

export interface ManifestResponse {
  manifest: {
    generated_utc: string;
    memsim_version: string;
    python_version: string;
    packages: Record<string, string>;
    seed: number;
    is_synthetic: boolean;
    config: Record<string, unknown>;
    notes: string;
  };
  dataset_audit_summary: {
    active_mode: string;
    audited_candidates: Array<{
      dataset_id: string;
      decision: string;
    }>;
  };
}

export interface ExportReportResponse {
  output_dir: string;
  artifacts: Record<string, string>;
}
