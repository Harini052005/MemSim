"""Experimental distinguishability metrics across task-condition grids."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import combinations

import numpy as np
import pandas as pd

from memsim.models import MODEL_REGISTRY, get_model
from memsim.simulation import (
    TrialDesignConfig,
    summarize_prediction_spread,
    sweep_model_predictions,
)

_PROB_EPS = 1e-12


def bernoulli_jsd(p: np.ndarray | float, q: np.ndarray | float) -> np.ndarray:
    """Compute symmetric Bernoulli Jensen-Shannon divergence in bits ([0, 1])."""
    p_arr = np.clip(np.asarray(p, dtype=np.float64), _PROB_EPS, 1.0 - _PROB_EPS)
    q_arr = np.clip(np.asarray(q, dtype=np.float64), _PROB_EPS, 1.0 - _PROB_EPS)
    if np.any(np.isnan(p_arr)) or np.any(np.isnan(q_arr)):
        raise ValueError("Probabilities passed to bernoulli_jsd must not contain NaN.")

    m_arr = 0.5 * (p_arr + q_arr)

    def _kl(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        return a * np.log2(a / b) + (1.0 - a) * np.log2((1.0 - a) / (1.0 - b))

    jsd = 0.5 * _kl(p_arr, m_arr) + 0.5 * _kl(q_arr, m_arr)
    return np.clip(jsd, 0.0, 1.0)


@dataclass(frozen=True)
class DistinguishabilityResult:
    """Results of a quantitative experimental-distinguishability sweep."""

    condition_table: pd.DataFrame
    overlapping_conditions: pd.DataFrame
    separating_conditions: pd.DataFrame
    pairwise_summary: pd.DataFrame
    criterion_name: str
    overlap_diff_threshold: float
    separation_jsd_threshold: float
    limitations: list[str]


def evaluate_distinguishability(
    design: TrialDesignConfig,
    model_params: Mapping[str, Mapping[str, float] | Sequence[float] | np.ndarray] | None = None,
    model_names: Sequence[str] | None = None,
    overlap_diff_threshold: float = 0.03,
    separation_jsd_threshold: float = 0.01,
) -> DistinguishabilityResult:
    """Quantify where candidate models overlap vs. separate across experimental conditions.

    Uses pairwise absolute accuracy differences and symmetric Bernoulli Jensen-Shannon
    divergence (in bits) over deterministic model predictions.
    """
    selected = tuple(
        get_model(name).name
        for name in (model_names if model_names is not None else MODEL_REGISTRY.keys())
    )
    if len(selected) < 2:
        raise ValueError("evaluate_distinguishability requires at least two models.")
    if overlap_diff_threshold < 0.0 or separation_jsd_threshold < 0.0:
        raise ValueError("Distinguishability thresholds must be non-negative.")

    sweep_df = sweep_model_predictions(design, model_params=model_params, model_names=selected)
    wide = summarize_prediction_spread(sweep_df).copy()

    pair_diff_cols: list[str] = []
    pair_jsd_cols: list[str] = []
    pairwise_rows: list[dict[str, object]] = []

    for model_a, model_b in combinations(selected, 2):
        p_a = wide[model_a].to_numpy(dtype=np.float64)
        p_b = wide[model_b].to_numpy(dtype=np.float64)
        abs_diff = np.abs(p_a - p_b)
        jsd = bernoulli_jsd(p_a, p_b)

        diff_col = f"diff_{model_a}_vs_{model_b}"
        jsd_col = f"jsd_{model_a}_vs_{model_b}"
        wide[diff_col] = abs_diff
        wide[jsd_col] = jsd
        pair_diff_cols.append(diff_col)
        pair_jsd_cols.append(jsd_col)

        pairwise_rows.append(
            {
                "pair": f"{model_a}_vs_{model_b}",
                "mean_abs_diff": float(np.mean(abs_diff)),
                "max_abs_diff": float(np.max(abs_diff)),
                "mean_jsd_bits": float(np.mean(jsd)),
                "max_jsd_bits": float(np.max(jsd)),
                "n_separating_conditions": int(np.sum(jsd >= separation_jsd_threshold)),
            }
        )

    wide["min_pairwise_jsd"] = wide[pair_jsd_cols].min(axis=1)
    wide["mean_pairwise_jsd"] = wide[pair_jsd_cols].mean(axis=1)
    wide["max_pairwise_jsd"] = wide[pair_jsd_cols].max(axis=1)

    def _classify_row(row: pd.Series) -> str:
        if float(row["max_pairwise_diff"]) < float(overlap_diff_threshold):
            return "overlapping"
        if float(row["min_pairwise_jsd"]) >= float(separation_jsd_threshold):
            return "all_models_separable"
        return "partially_separable"

    wide["separability_status"] = wide.apply(_classify_row, axis=1)
    wide = wide.sort_values(
        by=["min_pairwise_jsd", "max_pairwise_diff"],
        ascending=[False, False],
    ).reset_index(drop=True)

    overlapping = wide[wide["separability_status"] == "overlapping"].reset_index(drop=True)
    separating = wide[wide["separability_status"] != "overlapping"].reset_index(drop=True)

    limitations = [
        "Distinguishability values depend on the specified mathematical equations and chosen parameter vectors.",
        "Thresholds (overlap_diff_threshold and separation_jsd_threshold) are declared heuristics, not universal optimality proofs.",
        "Simulated separation identifies candidate experimental conditions for future testing, not proof that a mechanism occurs in human participants.",
    ]

    return DistinguishabilityResult(
        condition_table=wide,
        overlapping_conditions=overlapping,
        separating_conditions=separating,
        pairwise_summary=pd.DataFrame(pairwise_rows),
        criterion_name="bernoulli_jsd_and_abs_diff",
        overlap_diff_threshold=float(overlap_diff_threshold),
        separation_jsd_threshold=float(separation_jsd_threshold),
        limitations=limitations,
    )
