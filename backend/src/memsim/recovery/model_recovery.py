"""Model-recovery experiments, confusion matrices, and inversion matrices."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from memsim.fitting import compare_models
from memsim.models import MODEL_REGISTRY, get_model
from memsim.simulation import TrialDesignConfig, simulate_dataset
from .parameter_recovery import sample_parameter_sets

INCONCLUSIVE_LABEL = "inconclusive"


@dataclass(frozen=True)
class ModelRecoveryResult:
    """Outputs from a full model-recovery confusion-matrix experiment."""

    runs_df: pd.DataFrame
    confusion_matrix: pd.DataFrame
    confusion_proportions: pd.DataFrame
    inversion_matrix: pd.DataFrame
    per_model_summary: pd.DataFrame
    overall_recovery_rate: float
    overall_inconclusive_rate: float
    overall_misclassification_rate: float
    selection_criterion: str
    n_runs_per_model: int
    seed: int


def run_model_recovery(
    design: TrialDesignConfig,
    model_names: Sequence[str] | None = None,
    n_runs_per_model: int = 10,
    param_ranges: Mapping[str, Mapping[str, tuple[float, float]]] | None = None,
    n_folds: int = 4,
    n_restarts: int = 4,
    seed: int = 42,
    min_cv_margin: float = 2.0,
    min_bic_margin: float = 2.0,
) -> ModelRecoveryResult:
    """Run repeated model-recovery simulations across generating models.

    Explicitly tracks correct recovery, misclassifications, and ``inconclusive`` outcomes
    in both confusion and inversion matrices.
    """
    selected_models = tuple(
        get_model(name).name
        for name in (model_names if model_names is not None else MODEL_REGISTRY.keys())
    )
    if len(selected_models) < 2:
        raise ValueError("run_model_recovery requires at least two candidate models.")
    if int(n_runs_per_model) < 1:
        raise ValueError(f"n_runs_per_model must be >= 1, got {n_runs_per_model}.")
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or int(seed) < 0:
        raise ValueError(f"seed must be a non-negative integer, got {seed!r}.")

    design.validate()
    rng = np.random.default_rng(int(seed))
    total_runs = len(selected_models) * int(n_runs_per_model)
    seed_seq = np.random.SeedSequence(int(seed))
    run_seeds = [int(s.generate_state(1, dtype=np.uint32)[0]) for s in seed_seq.spawn(total_runs)]

    rows: list[dict[str, Any]] = []
    seed_cursor = 0
    criterion_used = "cv_log_likelihood" if int(n_folds) >= 2 else "bic"

    for gen_name in selected_models:
        gen_model = get_model(gen_name)
        model_ranges = None if param_ranges is None else param_ranges.get(gen_name)
        param_sets = sample_parameter_sets(
            gen_model,
            n_runs=int(n_runs_per_model),
            rng=rng,
            param_ranges=model_ranges,
        )

        for local_idx, true_p in enumerate(param_sets):
            run_seed = run_seeds[seed_cursor]
            seed_cursor += 1

            sim = simulate_dataset(gen_name, design, params=true_p, seed=run_seed, shuffle=False)
            comp = compare_models(
                sim.trials,
                sim.trials["observed"],
                model_names=selected_models,
                n_folds=n_folds,
                n_restarts=n_restarts,
                seed=run_seed,
                min_cv_margin=min_cv_margin,
                min_bic_margin=min_bic_margin,
            )
            outcome = INCONCLUSIVE_LABEL if comp.is_inconclusive else str(comp.selected_model)
            criterion_used = comp.selection_criterion
            rows.append(
                {
                    "run_id": f"{gen_name}_{local_idx}",
                    "generating_model": gen_name,
                    "outcome": outcome,
                    "selected_model": comp.selected_model,
                    "is_inconclusive": comp.is_inconclusive,
                    "inconclusive_reason": comp.inconclusive_reason,
                    "correct_recovery": outcome == gen_name,
                    "misclassified": (not comp.is_inconclusive) and (outcome != gen_name),
                    "seed": run_seed,
                    "true_parameters": true_p,
                }
            )

    runs_df = pd.DataFrame(rows)
    outcome_cols = list(selected_models) + [INCONCLUSIVE_LABEL]

    confusion = pd.crosstab(
        runs_df["generating_model"],
        runs_df["outcome"],
        dropna=False,
    ).reindex(index=list(selected_models), columns=outcome_cols, fill_value=0)
    confusion.index.name = "generating_model"
    confusion.columns.name = "predicted_outcome"

    row_sums = confusion.sum(axis=1).replace(0, np.nan)
    confusion_props = confusion.div(row_sums, axis=0)

    # Inversion matrix P(generating | predicted_model) over decided model columns.
    decided_cols = list(selected_models)
    decided_counts = confusion[decided_cols]
    col_sums = decided_counts.sum(axis=0).replace(0, np.nan)
    inversion = decided_counts.div(col_sums, axis=1)

    per_model_rows: list[dict[str, Any]] = []
    for gen_name in selected_models:
        sub = runs_df[runs_df["generating_model"] == gen_name]
        per_model_rows.append(
            {
                "generating_model": gen_name,
                "n_runs": len(sub),
                "recovery_rate": float(sub["correct_recovery"].mean()),
                "inconclusive_rate": float(sub["is_inconclusive"].mean()),
                "misclassification_rate": float(sub["misclassified"].mean()),
            }
        )

    return ModelRecoveryResult(
        runs_df=runs_df,
        confusion_matrix=confusion,
        confusion_proportions=confusion_props,
        inversion_matrix=inversion,
        per_model_summary=pd.DataFrame(per_model_rows),
        overall_recovery_rate=float(runs_df["correct_recovery"].mean()),
        overall_inconclusive_rate=float(runs_df["is_inconclusive"].mean()),
        overall_misclassification_rate=float(runs_df["misclassified"].mean()),
        selection_criterion=criterion_used,
        n_runs_per_model=int(n_runs_per_model),
        seed=int(seed),
    )
