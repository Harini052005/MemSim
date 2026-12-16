"""Multi-start bounded maximum-likelihood optimizer with transparent diagnostics."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from memsim.models import (
    get_model,
    validate_observed_responses,
    validate_trials,
)
from .likelihoods import compute_information_criteria, estimate_parameter_se


@dataclass(frozen=True)
class FitResult:
    """Result of fitting one candidate model to trial-level behavioural data."""

    model_name: str
    parameters: dict[str, float]
    parameter_se: dict[str, float]
    log_likelihood: float
    negative_log_likelihood: float
    aic: float
    bic: float
    aicc: float
    n_trials: int
    n_params: int
    converged: bool
    n_restarts: int
    n_successful_restarts: int
    restart_spread_nll: float
    boundary_hits: list[str]
    hessian_invertible: bool
    warnings: list[str]
    seed: int

    def to_dict(self) -> dict[str, Any]:
        """Serialize fit result to a JSON-friendly dictionary."""
        return asdict(self)


def _generate_start_points(
    bounds: Sequence[tuple[float, float]],
    default_vec: np.ndarray,
    n_restarts: int,
    rng: np.random.Generator,
) -> list[np.ndarray]:
    starts: list[np.ndarray] = [default_vec.copy()]
    lows = np.array([b[0] for b in bounds], dtype=np.float64)
    highs = np.array([b[1] for b in bounds], dtype=np.float64)
    for _ in range(n_restarts - 1):
        starts.append(rng.uniform(lows, highs))
    return starts


def fit_model(
    model_name: str,
    trials: pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
    observed: Sequence[int] | np.ndarray | pd.Series,
    n_restarts: int = 8,
    seed: int = 42,
    method: str = "L-BFGS-B",
    boundary_tol: float = 1e-5,
) -> FitResult:
    """Fit a candidate WM-LTM model using multi-start bounded maximum likelihood.

    Diagnostics (non-convergence, boundary hits, restart NLL spread, and Hessian SE
    failures) are explicitly recorded in ``warnings`` and never suppressed.
    """
    if int(n_restarts) < 1:
        raise ValueError(f"n_restarts must be >= 1, got {n_restarts}.")
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or int(seed) < 0:
        raise ValueError(f"seed must be a non-negative integer, got {seed!r}.")

    model = get_model(model_name)
    validated_trials = validate_trials(trials)
    y = validate_observed_responses(observed, expected_length=validated_trials.n_trials)
    bounds = model.get_bounds()
    param_names = model.parameter_names()
    default_vec = model.to_vector(model.get_default_parameters())

    def nll_objective(theta: np.ndarray) -> float:
        clipped = np.array(
            [np.clip(theta[i], bounds[i][0], bounds[i][1]) for i in range(len(bounds))],
            dtype=np.float64,
        )
        return -model.log_likelihood(validated_trials, y, clipped)

    rng = np.random.default_rng(int(seed))
    starts = _generate_start_points(bounds, default_vec, int(n_restarts), rng)

    best_x = default_vec.copy()
    best_nll = float(nll_objective(best_x))
    best_converged = False
    successful_nlls: list[float] = []
    warnings_list: list[str] = []

    for x0 in starts:
        res = minimize(
            nll_objective,
            x0=x0,
            method=method,
            bounds=bounds,
        )
        candidate_x = np.array(
            [np.clip(res.x[i], bounds[i][0], bounds[i][1]) for i in range(len(bounds))],
            dtype=np.float64,
        )
        candidate_nll = float(nll_objective(candidate_x))
        if res.success and np.isfinite(candidate_nll):
            successful_nlls.append(candidate_nll)
            if (not best_converged) or (candidate_nll < best_nll):
                best_nll = candidate_nll
                best_x = candidate_x
                best_converged = True
        elif (not best_converged) and np.isfinite(candidate_nll) and candidate_nll < best_nll:
            best_nll = candidate_nll
            best_x = candidate_x

    if not best_converged:
        warnings_list.append(
            f"Optimizer ({method}) failed to converge across all {n_restarts} restarts for '{model.name}'."
        )

    restart_spread = (
        float(max(successful_nlls) - min(successful_nlls))
        if len(successful_nlls) >= 2
        else 0.0
    )
    if restart_spread > 1.0:
        warnings_list.append(
            f"Multi-start NLL spread is {restart_spread:.3f} (> 1.0), suggesting multimodality or flat likelihood."
        )

    boundary_hits: list[str] = []
    for name, val, (low, high) in zip(param_names, best_x, bounds):
        if val - low <= boundary_tol:
            boundary_hits.append(f"{name}@lower({low})")
        elif high - val <= boundary_tol:
            boundary_hits.append(f"{name}@upper({high})")
    if boundary_hits:
        warnings_list.append(f"Parameter estimate(s) hit bounds: {', '.join(boundary_hits)}.")

    se_arr, hessian_ok = estimate_parameter_se(nll_objective, best_x, bounds)
    if not hessian_ok:
        warnings_list.append(
            "Asymptotic standard errors unavailable (boundary estimate or non-positive-definite Hessian)."
        )

    ll_total = -best_nll
    ic = compute_information_criteria(
        log_likelihood=ll_total,
        n_params=len(param_names),
        n_trials=validated_trials.n_trials,
    )

    return FitResult(
        model_name=model.name,
        parameters={name: float(val) for name, val in zip(param_names, best_x)},
        parameter_se={name: float(se) for name, se in zip(param_names, se_arr)},
        log_likelihood=float(ll_total),
        negative_log_likelihood=float(best_nll),
        aic=float(ic["aic"]),
        bic=float(ic["bic"]),
        aicc=float(ic["aicc"]),
        n_trials=validated_trials.n_trials,
        n_params=len(param_names),
        converged=best_converged,
        n_restarts=int(n_restarts),
        n_successful_restarts=len(successful_nlls),
        restart_spread_nll=restart_spread,
        boundary_hits=boundary_hits,
        hessian_invertible=hessian_ok,
        warnings=warnings_list,
        seed=int(seed),
    )
