"""Reproducible trial-level simulator for MemSim cognitive process models.

Generates synthetic behavioural datasets from validated model specifications,
using explicit ``numpy.random.Generator`` seeds and recording full provenance
metadata (generating model, parameters, design config, seed, and synthetic flag).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
import pandas as pd

from memsim.models import get_model, validate_trials
from memsim.models.base import ValidatedTrials

_VALID_PROBES = frozenset({"ltm", "new"})


@dataclass(frozen=True)
class TrialDesignConfig:
    """Factorial experimental design configuration for visual WM m-AFC trials."""

    set_sizes: tuple[int, ...] = (2, 4, 6, 8)
    n_ltm_values: tuple[int, ...] = (0, 1, 2, 4)
    ltm_strengths: tuple[float, ...] = (0.0, 0.5, 1.0)
    chunk_sizes: tuple[int, ...] = (1, 2)
    probe_types: tuple[str, ...] = ("ltm", "new")
    n_alternatives: int = 3
    repeats_per_condition: int = 10

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Validate all experimental factor ranges."""
        if not self.set_sizes or any(int(n) < 1 for n in self.set_sizes):
            raise ValueError("set_sizes must be non-empty integers >= 1.")
        if not self.n_ltm_values or any(int(k) < 0 for k in self.n_ltm_values):
            raise ValueError("n_ltm_values must be non-empty integers >= 0.")
        if not self.ltm_strengths or any(
            not np.isfinite(s) or s < 0.0 or s > 1.0 for s in self.ltm_strengths
        ):
            raise ValueError("ltm_strengths must be non-empty finite floats in [0.0, 1.0].")
        if not self.chunk_sizes or any(int(c) < 1 for c in self.chunk_sizes):
            raise ValueError("chunk_sizes must be non-empty integers >= 1.")
        normalized_probes = [str(p).strip().lower() for p in self.probe_types]
        if not normalized_probes or any(p not in _VALID_PROBES for p in normalized_probes):
            raise ValueError("probe_types must be non-empty subset of ('ltm', 'new').")
        if int(self.n_alternatives) < 2:
            raise ValueError("n_alternatives must be >= 2.")
        if int(self.repeats_per_condition) < 1:
            raise ValueError("repeats_per_condition must be >= 1.")

    def to_dict(self) -> dict[str, Any]:
        """Serialize configuration to a plain JSON-friendly dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class SimulationMetadata:
    """Provenance record attached to every simulated synthetic dataset."""

    model_name: str
    parameters: dict[str, float]
    seed: int
    n_trials: int
    design_config: dict[str, Any]
    is_synthetic: bool = True

    def to_dict(self) -> dict[str, Any]:
        """Serialize metadata to a plain dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class SimulationResult:
    """Container pairing synthetic trial-level data with its provenance metadata."""

    trials: pd.DataFrame
    metadata: SimulationMetadata


def _validate_seed(seed: int) -> int:
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or int(seed) < 0:
        raise ValueError(f"seed must be a non-negative integer, got {seed!r}.")
    return int(seed)


def build_trial_table(
    design: TrialDesignConfig,
    rng: np.random.Generator | None = None,
    shuffle: bool = False,
) -> pd.DataFrame:
    """Expand a TrialDesignConfig into valid factorial trial rows.

    Excludes impossible combinations where ``n_ltm > set_size``, ``probe_type == 'ltm'``
    when ``n_ltm == 0``, or ``probe_type == 'new'`` when ``n_ltm == set_size``.
    """
    design.validate()
    rows: list[dict[str, Any]] = []
    for set_size in design.set_sizes:
        n_total = int(set_size)
        for n_ltm_raw in design.n_ltm_values:
            n_ltm = int(n_ltm_raw)
            if n_ltm > n_total:
                continue
            n_new = n_total - n_ltm
            for probe_raw in design.probe_types:
                probe = str(probe_raw).strip().lower()
                if probe == "ltm" and n_ltm == 0:
                    continue
                if probe == "new" and n_new == 0:
                    continue
                for strength in design.ltm_strengths:
                    for chunk_size in design.chunk_sizes:
                        for _ in range(int(design.repeats_per_condition)):
                            rows.append(
                                {
                                    "set_size": n_total,
                                    "n_ltm": n_ltm,
                                    "n_new": n_new,
                                    "ltm_strength": float(strength),
                                    "chunk_size": int(chunk_size),
                                    "probe_type": probe,
                                    "n_alternatives": int(design.n_alternatives),
                                }
                            )

    if not rows:
        raise ValueError(
            "TrialDesignConfig produced zero valid trials; check set_sizes, n_ltm_values, and probe_types."
        )

    df = pd.DataFrame(rows)
    if shuffle:
        if not isinstance(rng, np.random.Generator):
            raise TypeError("rng (numpy.random.Generator) is required when shuffle=True.")
        order = rng.permutation(len(df))
        df = df.iloc[order].reset_index(drop=True)

    df.insert(0, "trial_index", np.arange(len(df), dtype=np.int64))
    return df


def _coerce_trials_dataframe(
    trials_or_design: TrialDesignConfig | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
    rng: np.random.Generator,
    shuffle: bool,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    if isinstance(trials_or_design, TrialDesignConfig):
        df = build_trial_table(trials_or_design, rng=rng, shuffle=shuffle)
        return df, trials_or_design.to_dict()

    validated: ValidatedTrials = validate_trials(trials_or_design)
    df = pd.DataFrame(
        {
            "trial_index": np.arange(validated.n_trials, dtype=np.int64),
            "set_size": validated.set_size.astype(np.int64),
            "n_ltm": validated.n_ltm.astype(np.int64),
            "n_new": validated.n_new.astype(np.int64),
            "ltm_strength": validated.ltm_strength,
            "chunk_size": validated.chunk_size.astype(np.int64),
            "probe_type": np.where(validated.is_ltm_probe, "ltm", "new"),
            "n_alternatives": validated.n_alternatives.astype(np.int64),
        }
    )
    if shuffle:
        order = rng.permutation(len(df))
        df = df.iloc[order].reset_index(drop=True)
        df["trial_index"] = np.arange(len(df), dtype=np.int64)
    return df, {"custom_trials": True, "n_trials": validated.n_trials}


def simulate_dataset(
    model_name: str,
    trials_or_design: TrialDesignConfig | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
    params: Mapping[str, float] | Sequence[float] | np.ndarray | None = None,
    seed: int = 42,
    shuffle: bool = False,
) -> SimulationResult:
    """Simulate a reproducible synthetic trial-level dataset for a candidate model."""
    clean_seed = _validate_seed(seed)
    rng = np.random.default_rng(clean_seed)

    model = get_model(model_name)
    validated_params = (
        model.get_default_parameters()
        if params is None
        else model.validate_parameters(params)
    )

    df, design_meta = _coerce_trials_dataframe(trials_or_design, rng=rng, shuffle=shuffle)
    p_mem = model.predict_memory_probability(df, validated_params)
    p_correct = model.predict_accuracy(df, validated_params)
    observed = model.simulate_trials(df, validated_params, rng)

    out_df = df.copy()
    out_df["generating_model"] = model.name
    out_df["p_mem_true"] = p_mem
    out_df["p_correct_true"] = p_correct
    out_df["observed"] = observed
    out_df["is_synthetic"] = True

    metadata = SimulationMetadata(
        model_name=model.name,
        parameters=validated_params,
        seed=clean_seed,
        n_trials=len(out_df),
        design_config=design_meta,
        is_synthetic=True,
    )
    return SimulationResult(trials=out_df, metadata=metadata)


def simulate_multi_subject(
    model_name: str,
    design: TrialDesignConfig,
    subject_params: Sequence[Mapping[str, float] | Sequence[float] | np.ndarray],
    base_seed: int = 42,
    shuffle: bool = True,
) -> tuple[pd.DataFrame, list[SimulationMetadata]]:
    """Simulate multiple synthetic participants with deterministic per-subject child seeds."""
    if not subject_params:
        raise ValueError("subject_params must contain at least one participant parameter set.")
    clean_seed = _validate_seed(base_seed)

    # Derive deterministic independent integer seeds per participant.
    seed_seq = np.random.SeedSequence(clean_seed)
    child_seeds = [int(s.generate_state(1, dtype=np.uint32)[0]) for s in seed_seq.spawn(len(subject_params))]

    frames: list[pd.DataFrame] = []
    metadata_list: list[SimulationMetadata] = []
    for subj_idx, (params, subj_seed) in enumerate(zip(subject_params, child_seeds)):
        result = simulate_dataset(
            model_name=model_name,
            trials_or_design=design,
            params=params,
            seed=subj_seed,
            shuffle=shuffle,
        )
        subj_df = result.trials.copy()
        subj_df.insert(0, "subject_id", f"sub-{subj_idx + 1:03d}")
        frames.append(subj_df)
        metadata_list.append(result.metadata)

    return pd.concat(frames, ignore_index=True), metadata_list
