"""Likelihood evaluation, information criteria, and numerical SE utilities."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence

import numpy as np
import pandas as pd

from memsim.models import BaseWMModel, ValidatedTrials


def negative_log_likelihood(
    model: BaseWMModel,
    trials: ValidatedTrials | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
    observed: Sequence[int] | np.ndarray | pd.Series,
    params: Mapping[str, float] | Sequence[float] | np.ndarray,
) -> float:
    """Return total negative Bernoulli log-likelihood for minimization."""
    return -model.log_likelihood(trials, observed, params)


def compute_information_criteria(
    log_likelihood: float,
    n_params: int,
    n_trials: int,
) -> dict[str, float]:
    """Compute AIC, BIC, and AICc (when n_trials > n_params + 1)."""
    if not np.isfinite(log_likelihood):
        raise ValueError(f"log_likelihood must be finite, got {log_likelihood}.")
    if int(n_params) < 1:
        raise ValueError(f"n_params must be >= 1, got {n_params}.")
    if int(n_trials) < 1:
        raise ValueError(f"n_trials must be >= 1, got {n_trials}.")

    k = float(n_params)
    n = float(n_trials)
    aic = 2.0 * k - 2.0 * float(log_likelihood)
    bic = k * float(np.log(n)) - 2.0 * float(log_likelihood)
    if n > k + 1.0:
        aicc = aic + (2.0 * k * (k + 1.0)) / (n - k - 1.0)
    else:
        aicc = float("nan")
    return {"aic": aic, "bic": bic, "aicc": aicc}


def estimate_parameter_se(
    nll_fn: Callable[[np.ndarray], float],
    theta_hat: np.ndarray,
    bounds: Sequence[tuple[float, float]],
    rel_step: float = 1e-4,
    boundary_tol: float = 1e-4,
) -> tuple[np.ndarray, bool]:
    """Estimate asymptotic standard errors from a central-difference NLL Hessian.

    Returns ``(se_array, hessian_invertible)``. If any parameter lies on a bound or
    the Hessian is not positive definite, ``se_array`` falls back to NaNs for unstable
    entries and ``hessian_invertible`` is ``False``.
    """
    x = np.asarray(theta_hat, dtype=np.float64)
    dim = x.shape[0]
    se_out = np.full(dim, np.nan, dtype=np.float64)

    for idx, (low, high) in enumerate(bounds):
        if x[idx] - low <= boundary_tol or high - x[idx] <= boundary_tol:
            return se_out, False

    steps = np.array(
        [
            min(
                rel_step * max(1.0, abs(x[i])),
                0.25 * min(x[i] - bounds[i][0], bounds[i][1] - x[i]),
            )
            for i in range(dim)
        ],
        dtype=np.float64,
    )
    if np.any(steps <= 0.0):
        return se_out, False

    hessian = np.zeros((dim, dim), dtype=np.float64)
    f0 = float(nll_fn(x))

    for i in range(dim):
        ei = np.zeros(dim, dtype=np.float64)
        ei[i] = steps[i]
        f_plus = float(nll_fn(x + ei))
        f_minus = float(nll_fn(x - ei))
        hessian[i, i] = (f_plus - 2.0 * f0 + f_minus) / (steps[i] ** 2)

        for j in range(i + 1, dim):
            ej = np.zeros(dim, dtype=np.float64)
            ej[j] = steps[j]
            f_pp = float(nll_fn(x + ei + ej))
            f_pm = float(nll_fn(x + ei - ej))
            f_mp = float(nll_fn(x - ei + ej))
            f_mm = float(nll_fn(x - ei - ej))
            mixed = (f_pp - f_pm - f_mp + f_mm) / (4.0 * steps[i] * steps[j])
            hessian[i, j] = mixed
            hessian[j, i] = mixed

    if not np.all(np.isfinite(hessian)):
        return se_out, False

    try:
        eigvals = np.linalg.eigvalsh(hessian)
        if np.any(eigvals <= 1e-9):
            return se_out, False
        cov = np.linalg.inv(hessian)
        diag = np.diag(cov)
        if np.any(diag < 0.0) or not np.all(np.isfinite(diag)):
            return se_out, False
        return np.sqrt(diag), True
    except np.linalg.LinAlgError:
        return se_out, False
