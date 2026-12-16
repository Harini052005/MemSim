"""Predictive checks comparing observed outcomes against model predictions."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd

from memsim.fitting import FitResult
from memsim.models import (
    get_model,
    validate_observed_responses,
    validate_trials,
)


@dataclass(frozen=True)
class PredictiveCheckResult:
    """Condition-level and overall predictive-check diagnostics for one model."""

    model_name: str
    cell_summary: pd.DataFrame
    overall_observed_accuracy: float
    overall_predicted_accuracy: float
    mae: float
    rmse: float
    brier_score: float
    mean_log_loss: float
    calibration_coverage: float
    n_trials: int
    n_sim: int
    seed: int


def run_predictive_check(
    model_name: str,
    trials: pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
    observed: Sequence[int] | np.ndarray | pd.Series,
    params: Mapping[str, float] | Sequence[float] | np.ndarray,
    group_by: Sequence[str] = ("set_size", "probe_type"),
    n_sim: int = 200,
    seed: int = 42,
) -> PredictiveCheckResult:
    """Run posterior/fitted predictive checks with simulated 95% intervals per cell."""
    if int(n_sim) < 1:
        raise ValueError(f"n_sim must be >= 1, got {n_sim}.")
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or int(seed) < 0:
        raise ValueError(f"seed must be a non-negative integer, got {seed!r}.")
    if not group_by:
        raise ValueError("group_by must contain at least one trial column name.")

    model = get_model(model_name)
    vt = validate_trials(trials)
    y = validate_observed_responses(observed, expected_length=vt.n_trials)
    validated_params = model.validate_parameters(params)

    base_df = (
        trials.copy()
        if isinstance(trials, pd.DataFrame)
        else pd.DataFrame({k: np.asarray(v) for k, v in trials.items()})
    )
    missing_cols = [col for col in group_by if col not in base_df.columns]
    if missing_cols:
        raise ValueError(f"trials missing group_by column(s): {missing_cols}.")

    p_pred = model.predict_accuracy(vt, validated_params)
    ll_per_trial = model.trial_log_likelihood(vt, y, validated_params)
    brier = float(np.mean((y - p_pred) ** 2))
    mean_log_loss = float(-np.mean(ll_per_trial))

    rng = np.random.default_rng(int(seed))
    sim_matrix = (rng.random((int(n_sim), vt.n_trials)) < p_pred[None, :]).astype(np.float64)

    work_df = base_df[list(group_by)].copy().reset_index(drop=True)
    work_df["_observed"] = y.astype(np.float64)
    work_df["_predicted"] = p_pred

    cell_rows: list[dict[str, object]] = []
    grouped = work_df.groupby(list(group_by), sort=True, dropna=False)
    for group_keys, grp in grouped:
        idx = grp.index.to_numpy()
        obs_mean = float(grp["_observed"].mean())
        pred_mean = float(grp["_predicted"].mean())
        sim_cell_means = sim_matrix[:, idx].mean(axis=1)
        ci_low = float(np.percentile(sim_cell_means, 2.5))
        ci_high = float(np.percentile(sim_cell_means, 97.5))

        key_tuple = group_keys if isinstance(group_keys, tuple) else (group_keys,)
        row: dict[str, object] = {
            col: val for col, val in zip(group_by, key_tuple)
        }
        row.update(
            {
                "n_trials": len(grp),
                "observed_accuracy": obs_mean,
                "predicted_accuracy": pred_mean,
                "sim_mean_accuracy": float(np.mean(sim_cell_means)),
                "ci_95_low": ci_low,
                "ci_95_high": ci_high,
                "residual": obs_mean - pred_mean,
                "within_95_pi": bool(ci_low - 1e-12 <= obs_mean <= ci_high + 1e-12),
            }
        )
        cell_rows.append(row)

    cell_df = pd.DataFrame(cell_rows)
    residuals = cell_df["residual"].to_numpy(dtype=np.float64)

    return PredictiveCheckResult(
        model_name=model.name,
        cell_summary=cell_df,
        overall_observed_accuracy=float(np.mean(y)),
        overall_predicted_accuracy=float(np.mean(p_pred)),
        mae=float(np.mean(np.abs(residuals))),
        rmse=float(np.sqrt(np.mean(residuals**2))),
        brier_score=brier,
        mean_log_loss=mean_log_loss,
        calibration_coverage=float(cell_df["within_95_pi"].mean()),
        n_trials=vt.n_trials,
        n_sim=int(n_sim),
        seed=int(seed),
    )


def compare_predictive_checks(
    trials: pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
    observed: Sequence[int] | np.ndarray | pd.Series,
    fit_results: Mapping[str, FitResult],
    group_by: Sequence[str] = ("set_size", "probe_type"),
    n_sim: int = 200,
    seed: int = 42,
) -> dict[str, PredictiveCheckResult]:
    """Run predictive checks across all fitted candidate models."""
    if not fit_results:
        raise ValueError("fit_results must not be empty.")
    return {
        name: run_predictive_check(
            model_name=res.model_name,
            trials=trials,
            observed=observed,
            params=res.parameters,
            group_by=group_by,
            n_sim=n_sim,
            seed=int(seed) + idx,
        )
        for idx, (name, res) in enumerate(fit_results.items())
    }
