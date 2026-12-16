"""Pydantic v2 request schemas and JSON-safe serialization helpers for MemSim API."""

from __future__ import annotations

import math
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from pydantic import BaseModel, Field

from memsim.simulation import TrialDesignConfig


class TrialDesignPayload(BaseModel):
    """JSON payload mirroring ``TrialDesignConfig``."""

    set_sizes: list[int] = Field(default=[2, 4, 6, 8], min_length=1)
    n_ltm_values: list[int] = Field(default=[0, 1, 2, 4], min_length=1)
    ltm_strengths: list[float] = Field(default=[0.0, 0.5, 1.0], min_length=1)
    chunk_sizes: list[int] = Field(default=[1, 2], min_length=1)
    probe_types: list[str] = Field(default=["ltm", "new"], min_length=1)
    n_alternatives: int = Field(default=3, ge=2)
    repeats_per_condition: int = Field(default=10, ge=1)

    def to_config(self) -> TrialDesignConfig:
        """Convert to a validated ``TrialDesignConfig`` instance."""
        return TrialDesignConfig(
            set_sizes=tuple(self.set_sizes),
            n_ltm_values=tuple(self.n_ltm_values),
            ltm_strengths=tuple(self.ltm_strengths),
            chunk_sizes=tuple(self.chunk_sizes),
            probe_types=tuple(self.probe_types),
            n_alternatives=self.n_alternatives,
            repeats_per_condition=self.repeats_per_condition,
        )


class SimulationRequest(BaseModel):
    """Request body for running a deterministic synthetic simulation."""

    model_name: str
    design: TrialDesignPayload = Field(default_factory=TrialDesignPayload)
    params: dict[str, float] | None = None
    seed: int = Field(default=42, ge=0)
    shuffle: bool = False


class SweepRequest(BaseModel):
    """Request body for evaluating predictions across a condition grid."""

    design: TrialDesignPayload = Field(default_factory=TrialDesignPayload)
    model_params: dict[str, dict[str, float]] | None = None
    model_names: list[str] | None = None


class ProvenancePayload(BaseModel):
    """Optional provenance payload enforcing Module 6 empirical audit gating."""

    dataset_id: str = "synthetic_request"
    source_type: str = "synthetic"
    citation: str = "MemSim synthetic simulation"
    licence: str = "CC0-1.0 (synthetic)"
    audit_status: str = "synthetic_generated"
    notes: str = ""
    seed: int | None = None


class CompareModelsRequest(BaseModel):
    """Request body for model fitting, comparison, and predictive checks."""

    trials: list[dict[str, Any]] = Field(min_length=1)
    observed: list[int] = Field(min_length=1)
    model_names: list[str] | None = None
    n_folds: int = Field(default=4)
    n_restarts: int = Field(default=4, ge=1)
    seed: int = Field(default=42, ge=0)
    min_cv_margin: float = Field(default=2.0, ge=0.0)
    min_bic_margin: float = Field(default=2.0, ge=0.0)
    provenance: ProvenancePayload | None = None


class ParameterRecoveryRequest(BaseModel):
    """Request body for repeated parameter-recovery experiments."""

    model_name: str
    design: TrialDesignPayload = Field(default_factory=TrialDesignPayload)
    n_runs: int = Field(default=8, ge=1)
    param_ranges: dict[str, tuple[float, float]] | None = None
    n_restarts: int = Field(default=4, ge=1)
    seed: int = Field(default=42, ge=0)


class ModelRecoveryRequest(BaseModel):
    """Request body for multi-model confusion-matrix recovery experiments."""

    design: TrialDesignPayload = Field(default_factory=TrialDesignPayload)
    model_names: list[str] | None = None
    n_runs_per_model: int = Field(default=4, ge=1)
    n_folds: int = Field(default=0)
    n_restarts: int = Field(default=3, ge=1)
    seed: int = Field(default=42, ge=0)
    min_cv_margin: float = Field(default=2.0, ge=0.0)
    min_bic_margin: float = Field(default=2.0, ge=0.0)


class DistinguishabilityRequest(BaseModel):
    """Request body for experimental distinguishability sweeps."""

    design: TrialDesignPayload = Field(default_factory=TrialDesignPayload)
    model_params: dict[str, dict[str, float]] | None = None
    model_names: list[str] | None = None
    overlap_diff_threshold: float = Field(default=0.03, ge=0.0)
    separation_jsd_threshold: float = Field(default=0.01, ge=0.0)


class ExportReportRequest(BaseModel):
    """Request body for exporting reproducible CSV/PNG/manifest artifacts."""

    design: TrialDesignPayload = Field(default_factory=TrialDesignPayload)
    output_subdir: str = "api_export"
    n_runs_param: int = Field(default=3, ge=1)
    n_runs_model: int = Field(default=2, ge=1)
    seed: int = Field(default=42, ge=0)


def dataframe_to_records(df: pd.DataFrame, include_index: bool = False) -> list[dict[str, Any]]:
    """Convert a DataFrame to JSON-safe record dictionaries."""
    target = df.reset_index() if include_index else df
    return to_json_safe(target.to_dict(orient="records"))


def to_json_safe(obj: Any) -> Any:
    """Recursively convert NumPy, Pandas, Path, and non-finite float values for JSON."""
    if obj is None or isinstance(obj, (bool, str)):
        return obj
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        val = float(obj)
        return val if math.isfinite(val) else None
    if isinstance(obj, Path):
        return obj.as_posix()
    if isinstance(obj, pd.DataFrame):
        return dataframe_to_records(obj, include_index=obj.index.name is not None)
    if isinstance(obj, np.ndarray):
        return [to_json_safe(item) for item in obj.tolist()]
    if is_dataclass(obj) and not isinstance(obj, type):
        return to_json_safe(asdict(obj))
    if isinstance(obj, dict):
        return {str(k): to_json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_json_safe(item) for item in obj]
    return obj
