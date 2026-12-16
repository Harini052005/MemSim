"""Repeated parameter-recovery experiments and identifiability diagnostics."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

from memsim.fitting import fit_model
from memsim.models import BaseWMModel, get_model
from memsim.simulation import TrialDesignConfig, simulate_dataset


@dataclass(frozen=True)
class ParameterRecoveryResult:
    """Outputs and diagnostics from a repeated parameter-recovery experiment."""

    model_name: str
    runs_df: pd.DataFrame
    summary_df: pd.DataFrame
    estimate_correlation_matrix: pd.DataFrame
    convergence_rate: float
    any_boundary_hit_rate: float
    n_runs: int
    seed: int


def sample_parameter_sets(
    model: BaseWMModel,
    n_runs: int,
    rng: np.random.Generator,
    param_ranges: Mapping[str, tuple[float, float]] | None = None,
    interior_margin: float = 0.05,
) -> list[dict[str, float]]:
    """Sample valid parameter sets within model bounds (or custom sub-ranges)."""
    if int(n_runs) < 1:
        raise ValueError(f"n_runs must be >= 1, got {n_runs}.")
    if not (0.0 <= interior_margin < 0.45):
        raise ValueError("interior_margin must lie in [0.0, 0.45).")

    bounds_map = dict(zip(model.parameter_names(), model.get_bounds()))
    resolved_ranges: dict[str, tuple[float, float]] = {}

    if param_ranges is not None:
        unknown = sorted(set(param_ranges.keys()) - set(bounds_map.keys()))
        if unknown:
            raise ValueError(f"Unknown parameter range keys for '{model.name}': {unknown}.")

    for name, (low, high) in bounds_map.items():
        if param_ranges is not None and name in param_ranges:
            r_low, r_high = float(param_ranges[name][0]), float(param_ranges[name][1])
            if not (np.isfinite(r_low) and np.isfinite(r_high)) or r_low > r_high:
                raise ValueError(f"Invalid range ({r_low}, {r_high}) for '{name}'.")
            if r_low < low or r_high > high:
                raise ValueError(
                    f"Custom range ({r_low}, {r_high}) for '{name}' exceeds model bounds [{low}, {high}]."
                )
            resolved_ranges[name] = (r_low, r_high)
        else:
            span = high - low
            pad = interior_margin * span
            resolved_ranges[name] = (low + pad, high - pad)

    samples: list[dict[str, float]] = []
    for _ in range(int(n_runs)):
        sample = {
            name: float(rng.uniform(r_low, r_high))
            for name, (r_low, r_high) in resolved_ranges.items()
        }
        samples.append(model.validate_parameters(sample))
    return samples


def _safe_correlation(x: np.ndarray, y: np.ndarray, kind: str) -> float:
    if x.size < 2 or np.std(x) <= 1e-12 or np.std(y) <= 1e-12:
        return float("nan")
    if kind == "pearson":
        val, _ = pearsonr(x, y)
    else:
        val, _ = spearmanr(x, y)
    return float(val)


def run_parameter_recovery(
    model_name: str,
    design: TrialDesignConfig,
    n_runs: int = 20,
    param_ranges: Mapping[str, tuple[float, float]] | None = None,
    true_param_sets: Sequence[Mapping[str, float]] | None = None,
    n_restarts: int = 5,
    seed: int = 42,
    converged_only_metrics: bool = True,
) -> ParameterRecoveryResult:
    """Run repeated synthetic simulations and evaluate parameter recovery metrics.

    Reports per-run estimates, bias, MAE, RMSE, Pearson/Spearman correlations,
    estimate trade-off correlation matrix, convergence rate, and boundary-hit rate.
    """
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or int(seed) < 0:
        raise ValueError(f"seed must be a non-negative integer, got {seed!r}.")

    model = get_model(model_name)
    design.validate()
    rng = np.random.default_rng(int(seed))

    if true_param_sets is not None:
        if not true_param_sets:
            raise ValueError("true_param_sets must not be empty.")
        param_list = [model.validate_parameters(p) for p in true_param_sets]
    else:
        param_list = sample_parameter_sets(model, n_runs=n_runs, rng=rng, param_ranges=param_ranges)

    seed_seq = np.random.SeedSequence(int(seed))
    run_seeds = [int(s.generate_state(1, dtype=np.uint32)[0]) for s in seed_seq.spawn(len(param_list))]

    param_names = model.parameter_names()
    rows: list[dict[str, Any]] = []
    for run_idx, (true_p, run_seed) in enumerate(zip(param_list, run_seeds)):
        sim = simulate_dataset(model.name, design, params=true_p, seed=run_seed, shuffle=False)
        fit = fit_model(
            model.name,
            sim.trials,
            sim.trials["observed"],
            n_restarts=n_restarts,
            seed=run_seed,
        )
        row: dict[str, Any] = {
            "run_id": run_idx,
            "model": model.name,
            "seed": run_seed,
            "n_trials": sim.metadata.n_trials,
            "converged": fit.converged,
            "has_boundary_hit": len(fit.boundary_hits) > 0,
            "boundary_hits": ", ".join(fit.boundary_hits),
            "hessian_invertible": fit.hessian_invertible,
            "log_likelihood": fit.log_likelihood,
        }
        for name in param_names:
            t_val = true_p[name]
            e_val = fit.parameters[name]
            row[f"true_{name}"] = t_val
            row[f"est_{name}"] = e_val
            row[f"error_{name}"] = e_val - t_val
        rows.append(row)

    runs_df = pd.DataFrame(rows)
    if converged_only_metrics and runs_df["converged"].any():
        eval_df = runs_df[runs_df["converged"]]
    else:
        eval_df = runs_df

    summary_rows: list[dict[str, Any]] = []
    for name in param_names:
        true_arr = eval_df[f"true_{name}"].to_numpy(dtype=np.float64)
        est_arr = eval_df[f"est_{name}"].to_numpy(dtype=np.float64)
        err_arr = est_arr - true_arr
        boundary_count = int(
            runs_df["boundary_hits"].str.contains(rf"\b{name}@", regex=True).sum()
        )
        summary_rows.append(
            {
                "parameter": name,
                "n_runs": len(runs_df),
                "n_evaluated": len(eval_df),
                "convergence_rate": float(runs_df["converged"].mean()),
                "boundary_hit_rate": boundary_count / float(len(runs_df)),
                "bias": float(np.mean(err_arr)),
                "mae": float(np.mean(np.abs(err_arr))),
                "rmse": float(np.sqrt(np.mean(err_arr**2))),
                "pearson_r": _safe_correlation(true_arr, est_arr, "pearson"),
                "spearman_r": _safe_correlation(true_arr, est_arr, "spearman"),
            }
        )

    est_cols = [f"est_{name}" for name in param_names]
    if len(eval_df) >= 2:
        corr_matrix = eval_df[est_cols].corr(method="pearson")
        corr_matrix.index = list(param_names)
        corr_matrix.columns = list(param_names)
    else:
        corr_matrix = pd.DataFrame(
            np.nan, index=list(param_names), columns=list(param_names), dtype=np.float64
        )

    return ParameterRecoveryResult(
        model_name=model.name,
        runs_df=runs_df,
        summary_df=pd.DataFrame(summary_rows),
        estimate_correlation_matrix=corr_matrix,
        convergence_rate=float(runs_df["converged"].mean()),
        any_boundary_hit_rate=float(runs_df["has_boundary_hit"].mean()),
        n_runs=len(runs_df),
        seed=int(seed),
    )
