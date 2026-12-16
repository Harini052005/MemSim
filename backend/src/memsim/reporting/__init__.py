"""Reproducible figure and table generation utilities for MemSim."""

from __future__ import annotations

from .figures import (
    MODEL_COLORS,
    PALETTE,
    plot_condition_predictions,
    plot_distinguishability_summary,
    plot_model_confusion_matrix,
    plot_parameter_recovery,
)
from .tables import (
    build_reproducibility_manifest,
    export_dataframe_csv,
    export_recovery_report,
)

__all__ = [
    "MODEL_COLORS",
    "PALETTE",
    "build_reproducibility_manifest",
    "export_dataframe_csv",
    "export_recovery_report",
    "plot_condition_predictions",
    "plot_distinguishability_summary",
    "plot_model_confusion_matrix",
    "plot_parameter_recovery",
]
