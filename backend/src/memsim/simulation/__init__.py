"""Trial-level behavioural simulator and experimental condition sweep tools."""

from __future__ import annotations

from .design_sweep import summarize_prediction_spread, sweep_model_predictions
from .simulator import (
    SimulationMetadata,
    SimulationResult,
    TrialDesignConfig,
    build_trial_table,
    simulate_dataset,
    simulate_multi_subject,
)

__all__ = [
    "SimulationMetadata",
    "SimulationResult",
    "TrialDesignConfig",
    "build_trial_table",
    "simulate_dataset",
    "simulate_multi_subject",
    "summarize_prediction_spread",
    "sweep_model_predictions",
]
