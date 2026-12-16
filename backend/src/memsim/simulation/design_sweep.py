"""Experimental condition sweeps across candidate WM-LTM models.

Computes deterministic model predictions over a factorial design grid so that
overlapping vs. diverging task conditions can be quantified transparently.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace

import numpy as np
import pandas as pd

from memsim.models import MODEL_REGISTRY, get_model
from .simulator import TrialDesignConfig, build_trial_table

_CONDITION_COLUMNS = [
    "condition_id",
    "set_size",
    "n_ltm",
    "n_new",
    "ltm_strength",
    "chunk_size",
    "probe_type",
    "n_alternatives",
]


def sweep_model_predictions(
    design: TrialDesignConfig,
    model_params: Mapping[str, Mapping[str, float] | Sequence[float] | np.ndarray] | None = None,
    model_names: Sequence[str] | None = None,
) -> pd.DataFrame:
    """Evaluate exact deterministic predictions across unique experimental conditions.

    Returns a tidy long-format DataFrame with columns:
    ``condition_id``, condition factors, ``model``, ``p_mem``, ``p_correct``, ``is_synthetic``.
    """
    selected_models = tuple(model_names) if model_names is not None else tuple(MODEL_REGISTRY.keys())
    if not selected_models:
        raise ValueError("model_names must contain at least one model name.")

    unique_design = replace(design, repeats_per_condition=1)
    cond_df = build_trial_table(unique_design, shuffle=False).drop(columns=["trial_index"])
    cond_df.insert(0, "condition_id", np.arange(len(cond_df), dtype=np.int64))

    rows: list[pd.DataFrame] = []
    for name in selected_models:
        model = get_model(name)
        raw_params = None if model_params is None else model_params.get(model.name)
        validated_params = (
            model.get_default_parameters()
            if raw_params is None
            else model.validate_parameters(raw_params)
        )
        part = cond_df.copy()
        part["model"] = model.name
        part["p_mem"] = model.predict_memory_probability(cond_df, validated_params)
        part["p_correct"] = model.predict_accuracy(cond_df, validated_params)
        part["is_synthetic"] = True
        rows.append(part)

    return pd.concat(rows, ignore_index=True)


def summarize_prediction_spread(sweep_df: pd.DataFrame) -> pd.DataFrame:
    """Pivot condition sweep predictions wide and compute max pairwise accuracy spread.

    Each row represents one experimental condition, showing predicted ``p_correct`` per
    model alongside ``max_pairwise_diff = max(p_correct) - min(p_correct)``.
    """
    required = set(_CONDITION_COLUMNS) | {"model", "p_correct"}
    missing = sorted(required - set(sweep_df.columns))
    if missing:
        raise ValueError(f"sweep_df missing required columns: {missing}.")
    if sweep_df.empty:
        raise ValueError("sweep_df must not be empty.")

    wide = sweep_df.pivot(
        index=_CONDITION_COLUMNS,
        columns="model",
        values="p_correct",
    )
    model_cols = list(wide.columns)
    wide["max_pairwise_diff"] = wide[model_cols].max(axis=1) - wide[model_cols].min(axis=1)
    wide = wide.reset_index()
    wide.columns.name = None
    return wide
