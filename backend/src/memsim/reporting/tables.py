"""Reproducible table exports and run-manifest provenance utilities."""

from __future__ import annotations

import json
import platform
from collections.abc import Mapping
from datetime import datetime, timezone
from importlib import metadata as importlib_metadata
from pathlib import Path
from typing import Any

import pandas as pd

from memsim import __version__ as memsim_version
from memsim.evaluation import DistinguishabilityResult
from memsim.recovery import ModelRecoveryResult, ParameterRecoveryResult
from .figures import (
    plot_distinguishability_summary,
    plot_model_confusion_matrix,
    plot_parameter_recovery,
)


def _installed_version(package_name: str) -> str:
    try:
        return importlib_metadata.version(package_name)
    except importlib_metadata.PackageNotFoundError:
        return "not-installed"


def export_dataframe_csv(df: pd.DataFrame, output_path: str | Path) -> Path:
    """Validate and export a DataFrame to CSV."""
    if df.empty:
        raise ValueError("Cannot export an empty DataFrame.")
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(target, index=True if df.index.name is not None else False)
    return target


def build_reproducibility_manifest(
    seed: int,
    config: Mapping[str, Any] | None = None,
    notes: str = "",
    is_synthetic: bool = True,
) -> dict[str, Any]:
    """Build a JSON-serializable reproducibility manifest with exact runtime versions."""
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "memsim_version": memsim_version,
        "python_version": platform.python_version(),
        "packages": {
            "numpy": _installed_version("numpy"),
            "scipy": _installed_version("scipy"),
            "pandas": _installed_version("pandas"),
            "matplotlib": _installed_version("matplotlib"),
        },
        "seed": int(seed),
        "is_synthetic": bool(is_synthetic),
        "config": dict(config) if config is not None else {},
        "notes": notes,
    }


def export_recovery_report(
    output_dir: str | Path,
    param_results: Mapping[str, ParameterRecoveryResult] | None = None,
    model_recovery: ModelRecoveryResult | None = None,
    dist_result: DistinguishabilityResult | None = None,
    seed: int = 42,
    config: Mapping[str, Any] | None = None,
) -> dict[str, Path]:
    """Export reproducible CSV tables, PNG figures, and run_manifest.json."""
    base = Path(output_dir)
    base.mkdir(parents=True, exist_ok=True)
    exported: dict[str, Path] = {}

    if param_results:
        for model_name, res in param_results.items():
            exported[f"param_runs_{model_name}"] = export_dataframe_csv(
                res.runs_df, base / f"parameter_recovery_{model_name}_runs.csv"
            )
            exported[f"param_summary_{model_name}"] = export_dataframe_csv(
                res.summary_df, base / f"parameter_recovery_{model_name}_summary.csv"
            )
            exported[f"param_corr_{model_name}"] = export_dataframe_csv(
                res.estimate_correlation_matrix, base / f"parameter_recovery_{model_name}_corr.csv"
            )
            exported[f"param_fig_{model_name}"] = plot_parameter_recovery(
                res, base / f"parameter_recovery_{model_name}.png"
            )

    if model_recovery is not None:
        exported["model_recovery_runs"] = export_dataframe_csv(
            model_recovery.runs_df, base / "model_recovery_runs.csv"
        )
        exported["confusion_matrix"] = export_dataframe_csv(
            model_recovery.confusion_matrix, base / "model_recovery_confusion_counts.csv"
        )
        exported["confusion_proportions"] = export_dataframe_csv(
            model_recovery.confusion_proportions, base / "model_recovery_confusion_proportions.csv"
        )
        exported["inversion_matrix"] = export_dataframe_csv(
            model_recovery.inversion_matrix, base / "model_recovery_inversion_matrix.csv"
        )
        exported["model_recovery_summary"] = export_dataframe_csv(
            model_recovery.per_model_summary, base / "model_recovery_summary.csv"
        )
        exported["model_recovery_fig"] = plot_model_confusion_matrix(
            model_recovery, base / "model_recovery_confusion.png"
        )

    if dist_result is not None:
        exported["distinguishability_table"] = export_dataframe_csv(
            dist_result.condition_table, base / "distinguishability_conditions.csv"
        )
        exported["distinguishability_pairs"] = export_dataframe_csv(
            dist_result.pairwise_summary, base / "distinguishability_pairwise_summary.csv"
        )
        exported["distinguishability_fig"] = plot_distinguishability_summary(
            dist_result, base / "distinguishability_top_conditions.png"
        )

    manifest = build_reproducibility_manifest(
        seed=seed,
        config=config,
        notes="Generated strictly from MemSim simulation/recovery/evaluation outputs.",
        is_synthetic=True,
    )
    manifest_path = base / "run_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    exported["run_manifest"] = manifest_path
    return exported
