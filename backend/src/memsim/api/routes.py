"""FastAPI routes exposing MemSim's tested scientific modules."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import APIRouter, HTTPException

from memsim import __version__ as memsim_version
from memsim.data import DatasetProvenance, validate_trial_dataset_frame
from memsim.evaluation import compare_predictive_checks, evaluate_distinguishability
from memsim.fitting import compare_models
from memsim.models import MODEL_REGISTRY, get_model
from memsim.recovery import run_model_recovery, run_parameter_recovery
from memsim.reporting import build_reproducibility_manifest, export_recovery_report
from memsim.simulation import (
    simulate_dataset,
    summarize_prediction_spread,
    sweep_model_predictions,
)
from .schemas import (
    CompareModelsRequest,
    DistinguishabilityRequest,
    ExportReportRequest,
    ModelRecoveryRequest,
    ParameterRecoveryRequest,
    SimulationRequest,
    SweepRequest,
    dataframe_to_records,
    to_json_safe,
)

router = APIRouter(prefix="/api/v1", tags=["memsim"])

_BACKEND_ROOT = Path(__file__).resolve().parents[3]
_OUTPUTS_ROOT = (_BACKEND_ROOT / "outputs").resolve()


def _execute_scientific(fn: Callable[[], Any]) -> Any:
    """Run a core scientific call and map validation errors cleanly to HTTP 400."""
    try:
        return fn()
    except (ValueError, TypeError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _resolve_safe_output_dir(subdir: str) -> Path:
    clean = subdir.strip()
    if not clean or Path(clean).is_absolute() or ".." in Path(clean).parts:
        raise ValueError("output_subdir must be a safe relative subdirectory name without '..'.")
    resolved = (_OUTPUTS_ROOT / clean).resolve()
    if _OUTPUTS_ROOT not in resolved.parents and resolved != _OUTPUTS_ROOT:
        raise ValueError("output_subdir escapes backend/outputs directory.")
    return resolved


def _serialize_models_catalog() -> list[dict[str, Any]]:
    catalog: list[dict[str, Any]] = []
    for name in MODEL_REGISTRY:
        model = get_model(name)
        catalog.append(
            {
                "name": model.name,
                "parameters": [
                    {
                        "name": spec.name,
                        "lower": spec.lower,
                        "upper": spec.upper,
                        "default": spec.default,
                        "description": spec.description,
                    }
                    for spec in model.parameter_specs
                ],
            }
        )
    return catalog


@router.get("/health")
def health() -> dict[str, Any]:
    """Return service status, package version, and active model names."""
    return {
        "status": "ok",
        "memsim_version": memsim_version,
        "models": list(MODEL_REGISTRY.keys()),
    }


@router.get("/models")
def list_models() -> dict[str, Any]:
    """Return full parameter specifications and bounds for all candidate models."""
    return {"models": _serialize_models_catalog()}


@router.post("/simulate")
def run_simulation(payload: SimulationRequest) -> dict[str, Any]:
    """Simulate a reproducible synthetic dataset under a candidate WM-LTM model."""

    def _work() -> dict[str, Any]:
        design = payload.design.to_config()
        res = simulate_dataset(
            model_name=payload.model_name,
            trials_or_design=design,
            params=payload.params,
            seed=payload.seed,
            shuffle=payload.shuffle,
        )
        summary = (
            res.trials.groupby(["set_size", "probe_type"], as_index=False)
            .agg(
                n_trials=("observed", "count"),
                mean_observed=("observed", "mean"),
                mean_predicted=("p_correct_true", "mean"),
            )
        )
        return {
            "metadata": to_json_safe(res.metadata.to_dict()),
            "summary": dataframe_to_records(summary),
            "trials": dataframe_to_records(res.trials),
        }

    return _execute_scientific(_work)


@router.post("/sweep")
def run_condition_sweep(payload: SweepRequest) -> dict[str, Any]:
    """Evaluate exact deterministic predictions and spread across condition cells."""

    def _work() -> dict[str, Any]:
        design = payload.design.to_config()
        long_df = sweep_model_predictions(
            design=design,
            model_params=payload.model_params,
            model_names=payload.model_names,
        )
        wide_df = summarize_prediction_spread(long_df)
        return {
            "is_synthetic": True,
            "long_predictions": dataframe_to_records(long_df),
            "condition_spread": dataframe_to_records(wide_df),
        }

    return _execute_scientific(_work)


@router.post("/compare")
def compare_candidate_models(payload: CompareModelsRequest) -> dict[str, Any]:
    """Fit candidate models, run predictive checks, and report comparison/inconclusive status."""

    def _work() -> dict[str, Any]:
        prov_dict = (
            payload.provenance.model_dump()
            if payload.provenance is not None
            else {
                "dataset_id": "api_submitted_synthetic",
                "source_type": "synthetic",
                "citation": "MemSim synthetic simulation",
                "licence": "CC0-1.0 (synthetic)",
                "audit_status": "synthetic_generated",
                "seed": payload.seed,
            }
        )
        provenance = DatasetProvenance.from_dict(prov_dict)
        raw_df = pd.DataFrame(payload.trials)
        raw_df["observed"] = payload.observed
        clean_df, observed_arr = validate_trial_dataset_frame(raw_df, require_observed=True)
        assert observed_arr is not None

        comp = compare_models(
            trials=clean_df,
            observed=observed_arr,
            model_names=payload.model_names,
            n_folds=payload.n_folds,
            n_restarts=payload.n_restarts,
            seed=payload.seed,
            min_cv_margin=payload.min_cv_margin,
            min_bic_margin=payload.min_bic_margin,
        )
        checks = compare_predictive_checks(
            trials=clean_df,
            observed=observed_arr,
            fit_results=comp.fit_results,
            seed=payload.seed,
        )
        return {
            "provenance": to_json_safe(provenance.to_dict()),
            "is_synthetic": provenance.source_type == "synthetic",
            "selected_model": comp.selected_model,
            "is_inconclusive": comp.is_inconclusive,
            "inconclusive_reason": comp.inconclusive_reason,
            "selection_criterion": comp.selection_criterion,
            "warnings": comp.warnings,
            "summary_table": dataframe_to_records(comp.summary_table),
            "fit_results": {
                name: to_json_safe(res.to_dict()) for name, res in comp.fit_results.items()
            },
            "predictive_checks": {
                name: {
                    "model_name": pc.model_name,
                    "overall_observed_accuracy": pc.overall_observed_accuracy,
                    "overall_predicted_accuracy": pc.overall_predicted_accuracy,
                    "mae": pc.mae,
                    "rmse": pc.rmse,
                    "brier_score": pc.brier_score,
                    "mean_log_loss": pc.mean_log_loss,
                    "calibration_coverage": pc.calibration_coverage,
                    "cell_summary": dataframe_to_records(pc.cell_summary),
                }
                for name, pc in checks.items()
            },
        }

    return _execute_scientific(_work)


@router.post("/recovery/parameters")
def parameter_recovery_endpoint(payload: ParameterRecoveryRequest) -> dict[str, Any]:
    """Run repeated synthetic parameter recovery for a single model."""

    def _work() -> dict[str, Any]:
        design = payload.design.to_config()
        res = run_parameter_recovery(
            model_name=payload.model_name,
            design=design,
            n_runs=payload.n_runs,
            param_ranges=payload.param_ranges,
            n_restarts=payload.n_restarts,
            seed=payload.seed,
        )
        return {
            "is_synthetic": True,
            "model_name": res.model_name,
            "n_runs": res.n_runs,
            "seed": res.seed,
            "convergence_rate": res.convergence_rate,
            "any_boundary_hit_rate": res.any_boundary_hit_rate,
            "summary_table": dataframe_to_records(res.summary_df),
            "runs": dataframe_to_records(res.runs_df),
            "estimate_correlation_matrix": dataframe_to_records(
                res.estimate_correlation_matrix, include_index=True
            ),
        }

    return _execute_scientific(_work)


@router.post("/recovery/models")
def model_recovery_endpoint(payload: ModelRecoveryRequest) -> dict[str, Any]:
    """Run repeated model-recovery simulations and return confusion/inversion matrices."""

    def _work() -> dict[str, Any]:
        design = payload.design.to_config()
        res = run_model_recovery(
            design=design,
            model_names=payload.model_names,
            n_runs_per_model=payload.n_runs_per_model,
            n_folds=payload.n_folds,
            n_restarts=payload.n_restarts,
            seed=payload.seed,
            min_cv_margin=payload.min_cv_margin,
            min_bic_margin=payload.min_bic_margin,
        )
        return {
            "is_synthetic": True,
            "selection_criterion": res.selection_criterion,
            "n_runs_per_model": res.n_runs_per_model,
            "seed": res.seed,
            "overall_recovery_rate": res.overall_recovery_rate,
            "overall_inconclusive_rate": res.overall_inconclusive_rate,
            "overall_misclassification_rate": res.overall_misclassification_rate,
            "per_model_summary": dataframe_to_records(res.per_model_summary),
            "confusion_matrix": dataframe_to_records(res.confusion_matrix, include_index=True),
            "confusion_proportions": dataframe_to_records(
                res.confusion_proportions, include_index=True
            ),
            "inversion_matrix": dataframe_to_records(res.inversion_matrix, include_index=True),
            "runs": dataframe_to_records(res.runs_df),
        }

    return _execute_scientific(_work)


@router.post("/distinguishability")
def distinguishability_endpoint(payload: DistinguishabilityRequest) -> dict[str, Any]:
    """Quantify condition-wise overlap vs. separation across candidate models."""

    def _work() -> dict[str, Any]:
        design = payload.design.to_config()
        res = evaluate_distinguishability(
            design=design,
            model_params=payload.model_params,
            model_names=payload.model_names,
            overlap_diff_threshold=payload.overlap_diff_threshold,
            separation_jsd_threshold=payload.separation_jsd_threshold,
        )
        return {
            "is_synthetic": True,
            "criterion_name": res.criterion_name,
            "overlap_diff_threshold": res.overlap_diff_threshold,
            "separation_jsd_threshold": res.separation_jsd_threshold,
            "limitations": res.limitations,
            "pairwise_summary": dataframe_to_records(res.pairwise_summary),
            "condition_table": dataframe_to_records(res.condition_table),
            "overlapping_count": len(res.overlapping_conditions),
            "separating_count": len(res.separating_conditions),
        }

    return _execute_scientific(_work)


@router.post("/reproducibility/manifest")
def manifest_endpoint(seed: int = 42) -> dict[str, Any]:
    """Return runtime reproducibility manifest and empirical dataset audit status."""

    def _work() -> dict[str, Any]:
        if seed < 0:
            raise ValueError("seed must be >= 0.")
        manifest = build_reproducibility_manifest(
            seed=seed,
            notes="Empirical datasets ds006979 and ds008037 audited as unsuitable for LTM-WM comparison (docs/dataset_audit.md).",
            is_synthetic=True,
        )
        return {
            "manifest": to_json_safe(manifest),
            "dataset_audit_summary": {
                "active_mode": "synthetic_benchmark",
                "audited_candidates": [
                    {"dataset_id": "ds006979", "decision": "unsuitable_for_ltm_wm"},
                    {"dataset_id": "ds008037", "decision": "unsuitable_for_ltm_wm"},
                ],
            },
        }

    return _execute_scientific(_work)


@router.post("/report/export")
def export_report_endpoint(payload: ExportReportRequest) -> dict[str, Any]:
    """Generate and export reproducible CSV tables, PNG figures, and run_manifest.json."""

    def _work() -> dict[str, Any]:
        out_dir = _resolve_safe_output_dir(payload.output_subdir)
        design = payload.design.to_config()
        model_res = run_model_recovery(
            design=design,
            n_runs_per_model=payload.n_runs_model,
            n_folds=0,
            n_restarts=2,
            seed=payload.seed,
        )
        dist_res = evaluate_distinguishability(design)
        exported = export_recovery_report(
            output_dir=out_dir,
            model_recovery=model_res,
            dist_result=dist_res,
            seed=payload.seed,
            config=design.to_dict(),
        )
        return {
            "output_dir": out_dir.relative_to(_BACKEND_ROOT).as_posix(),
            "artifacts": {
                k: v.relative_to(_BACKEND_ROOT).as_posix() for k, v in exported.items()
            },
        }

    return _execute_scientific(_work)
