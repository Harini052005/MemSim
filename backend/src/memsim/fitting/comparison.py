"""Model comparison via information criteria, out-of-sample CV, and inconclusive gating."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from memsim.models import (
    MODEL_REGISTRY,
    ValidatedTrials,
    get_model,
    validate_observed_responses,
    validate_trials,
)
from .optimise import FitResult, fit_model


@dataclass(frozen=True)
class ModelComparisonResult:
    """Comparison summary across candidate models with explicit uncertainty and inconclusive status."""

    summary_table: pd.DataFrame
    fit_results: dict[str, FitResult]
    selected_model: str | None
    is_inconclusive: bool
    inconclusive_reason: str | None
    selection_criterion: str
    warnings: list[str]


def _slice_validated_trials(trials: ValidatedTrials, indices: np.ndarray) -> ValidatedTrials:
    return ValidatedTrials(
        set_size=trials.set_size[indices],
        n_ltm=trials.n_ltm[indices],
        n_new=trials.n_new[indices],
        ltm_strength=trials.ltm_strength[indices],
        chunk_size=trials.chunk_size[indices],
        is_ltm_probe=trials.is_ltm_probe[indices],
        n_alternatives=trials.n_alternatives[indices],
    )


def _stratified_kfold_indices(
    y: np.ndarray,
    n_folds: int,
    rng: np.random.Generator,
) -> list[np.ndarray]:
    """Create deterministic stratified K-fold test index arrays."""
    if n_folds < 2:
        raise ValueError(f"n_folds must be >= 2, got {n_folds}.")
    if y.shape[0] < n_folds:
        raise ValueError(f"Cannot run {n_folds}-fold CV with only {y.shape[0]} trials.")

    folds: list[list[int]] = [[] for _ in range(n_folds)]
    for cls in (0, 1):
        cls_idx = np.flatnonzero(y == cls)
        if cls_idx.size > 0:
            cls_idx = cls_idx[rng.permutation(cls_idx.size)]
            for pos, idx in enumerate(cls_idx.tolist()):
                folds[pos % n_folds].append(idx)

    return [np.array(sorted(fold), dtype=np.int64) for fold in folds]


def _information_weights(deltas: np.ndarray) -> np.ndarray:
    shifted = np.exp(-0.5 * np.maximum(0.0, deltas))
    total = float(np.sum(shifted))
    if total <= 0.0 or not np.isfinite(total):
        return np.full_like(deltas, np.nan)
    return shifted / total


def cross_validate_model(
    model_name: str,
    trials: ValidatedTrials | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
    observed: Sequence[int] | np.ndarray | pd.Series,
    n_folds: int = 5,
    n_restarts: int = 5,
    seed: int = 42,
) -> dict[str, Any]:
    """Evaluate out-of-sample predictive log-likelihood using stratified K-fold CV."""
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or int(seed) < 0:
        raise ValueError(f"seed must be a non-negative integer, got {seed!r}.")

    model = get_model(model_name)
    vt = validate_trials(trials)
    y = validate_observed_responses(observed, expected_length=vt.n_trials)

    rng = np.random.default_rng(int(seed))
    folds = _stratified_kfold_indices(y, int(n_folds), rng)
    all_idx = np.arange(vt.n_trials, dtype=np.int64)

    fold_lls: list[float] = []
    fold_converged: list[bool] = []
    for fold_idx, test_idx in enumerate(folds):
        train_mask = np.ones(vt.n_trials, dtype=bool)
        train_mask[test_idx] = False
        train_idx = all_idx[train_mask]

        train_trials = _slice_validated_trials(vt, train_idx)
        test_trials = _slice_validated_trials(vt, test_idx)
        fit_res = fit_model(
            model.name,
            train_trials,
            y[train_idx],
            n_restarts=n_restarts,
            seed=int(seed) + fold_idx + 1,
        )
        test_ll = model.log_likelihood(test_trials, y[test_idx], fit_res.parameters)
        fold_lls.append(float(test_ll))
        fold_converged.append(bool(fit_res.converged))

    fold_arr = np.array(fold_lls, dtype=np.float64)
    return {
        "model": model.name,
        "cv_log_likelihood": float(np.sum(fold_arr)),
        "fold_log_likelihoods": fold_arr,
        "cv_fold_se": float(np.std(fold_arr, ddof=1) * np.sqrt(len(fold_arr))) if len(fold_arr) > 1 else 0.0,
        "cv_convergence_rate": float(np.mean(fold_converged)),
    }


def compare_models(
    trials: pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
    observed: Sequence[int] | np.ndarray | pd.Series,
    model_names: Sequence[str] | None = None,
    n_folds: int = 5,
    n_restarts: int = 6,
    seed: int = 42,
    min_cv_margin: float = 2.0,
    min_bic_margin: float = 2.0,
) -> ModelComparisonResult:
    """Fit and compare candidate models using AIC, BIC, and optional K-fold CV.

    Marks ``is_inconclusive=True`` (and ``selected_model=None``) whenever convergence fails
    or the margin between the best and runner-up model falls below the predeclared threshold.
    """
    selected = tuple(model_names) if model_names is not None else tuple(MODEL_REGISTRY.keys())
    if len(selected) < 2:
        raise ValueError("compare_models requires at least two candidate models.")
    if int(n_folds) != 0 and int(n_folds) < 2:
        raise ValueError("n_folds must be 0 (skip CV) or >= 2.")
    if min_cv_margin < 0.0 or min_bic_margin < 0.0:
        raise ValueError("Selection margins must be non-negative.")

    vt = validate_trials(trials)
    y = validate_observed_responses(observed, expected_length=vt.n_trials)

    fit_results: dict[str, FitResult] = {}
    cv_records: dict[str, dict[str, Any]] = {}
    all_warnings: list[str] = []

    for idx, name in enumerate(selected):
        model = get_model(name)
        fit_res = fit_model(
            model.name,
            vt,
            y,
            n_restarts=n_restarts,
            seed=int(seed) + idx * 100,
        )
        fit_results[model.name] = fit_res
        for warn in fit_res.warnings:
            all_warnings.append(f"[{model.name}] {warn}")

        if int(n_folds) >= 2:
            cv_res = cross_validate_model(
                model.name,
                vt,
                y,
                n_folds=n_folds,
                n_restarts=max(2, n_restarts // 2),
                seed=int(seed) + idx * 100,
            )
            cv_records[model.name] = cv_res

    rows: list[dict[str, Any]] = []
    for name, res in fit_results.items():
        row: dict[str, Any] = {
            "model": name,
            "log_likelihood": res.log_likelihood,
            "aic": res.aic,
            "bic": res.bic,
            "n_params": res.n_params,
            "converged": res.converged,
            "boundary_hit_count": len(res.boundary_hits),
            "hessian_invertible": res.hessian_invertible,
        }
        if int(n_folds) >= 2:
            row["cv_log_likelihood"] = cv_records[name]["cv_log_likelihood"]
            row["cv_convergence_rate"] = cv_records[name]["cv_convergence_rate"]
        rows.append(row)

    df = pd.DataFrame(rows)
    df["delta_aic"] = df["aic"] - df["aic"].min()
    df["aic_weight"] = _information_weights(df["delta_aic"].to_numpy())
    df["delta_bic"] = df["bic"] - df["bic"].min()
    df["bic_weight"] = _information_weights(df["delta_bic"].to_numpy())

    if int(n_folds) >= 2:
        criterion = "cv_log_likelihood"
        df["delta_cv_ll"] = df["cv_log_likelihood"].max() - df["cv_log_likelihood"]
        df = df.sort_values(by=["cv_log_likelihood", "bic"], ascending=[False, True]).reset_index(drop=True)
        top_model = str(df.loc[0, "model"])
        runner_up_margin = float(df.loc[1, "delta_cv_ll"])
        margin_insufficient = runner_up_margin < float(min_cv_margin)
        top_cv_ok = float(df.loc[0, "cv_convergence_rate"]) > 0.0
    else:
        criterion = "bic"
        df = df.sort_values(by=["bic", "aic"], ascending=[True, True]).reset_index(drop=True)
        top_model = str(df.loc[0, "model"])
        runner_up_margin = float(df.loc[1, "delta_bic"])
        margin_insufficient = runner_up_margin < float(min_bic_margin)
        top_cv_ok = True

    top_converged = bool(fit_results[top_model].converged) and top_cv_ok
    bic_top = str(df.sort_values("bic").iloc[0]["model"])
    if int(n_folds) >= 2 and bic_top != top_model:
        all_warnings.append(
            f"Metric disagreement: CV favours '{top_model}' while BIC favours '{bic_top}'."
        )

    is_inconclusive = (not top_converged) or margin_insufficient
    if not top_converged:
        reason = f"Top-ranked model '{top_model}' did not converge reliably."
        final_selected: str | None = None
    elif margin_insufficient:
        threshold = min_cv_margin if criterion == "cv_log_likelihood" else min_bic_margin
        reason = (
            f"Insufficient evidence under {criterion}: runner-up margin "
            f"{runner_up_margin:.3f} < threshold {threshold:.3f}."
        )
        final_selected = None
    else:
        reason = None
        final_selected = top_model

    return ModelComparisonResult(
        summary_table=df,
        fit_results=fit_results,
        selected_model=final_selected,
        is_inconclusive=is_inconclusive,
        inconclusive_reason=reason,
        selection_criterion=criterion,
        warnings=all_warnings,
    )
