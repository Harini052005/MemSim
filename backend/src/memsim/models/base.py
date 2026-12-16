"""Shared base interface, parameter specs, and trial validation for MemSim models.

Implements the shared m-AFC visual working memory model contract specified in
``docs/model_specification.md``. Concrete subclasses only need to define their
parameter specs and ``_memory_probability`` equation.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd

_PROB_EPSILON = 1e-12
_VALID_PROBE_TYPES = frozenset({"ltm", "new"})


@dataclass(frozen=True)
class ParameterSpec:
    """Definition and bounds for a single model parameter.

    Attributes:
        name: Canonical parameter identifier.
        lower: Inclusive lower bound in natural parameter space.
        upper: Inclusive upper bound in natural parameter space.
        default: Sensible default value within ``[lower, upper]``.
        description: Scientific meaning and units.
    """

    name: str
    lower: float
    upper: float
    default: float
    description: str

    def __post_init__(self) -> None:
        if not np.isfinite(self.lower) or not np.isfinite(self.upper):
            raise ValueError(f"Bounds for '{self.name}' must be finite.")
        if self.lower >= self.upper:
            raise ValueError(
                f"Lower bound ({self.lower}) must be strictly less than upper bound ({self.upper}) for '{self.name}'."
            )
        if not (self.lower <= self.default <= self.upper):
            raise ValueError(
                f"Default ({self.default}) for '{self.name}' must lie within [{self.lower}, {self.upper}]."
            )


@dataclass(frozen=True)
class ValidatedTrials:
    """Validated, vectorized trial-level inputs for visual WM m-AFC models.

    All arrays share shape ``(n_trials,)``.
    """

    set_size: np.ndarray
    n_ltm: np.ndarray
    n_new: np.ndarray
    ltm_strength: np.ndarray
    chunk_size: np.ndarray
    is_ltm_probe: np.ndarray
    n_alternatives: np.ndarray

    @property
    def n_trials(self) -> int:
        """Return the number of trials."""
        return int(self.set_size.shape[0])


def _extract_column(
    trials: ValidatedTrials | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
    key: str,
) -> np.ndarray:
    """Extract a 1-D NumPy array column from a DataFrame or mapping."""
    if isinstance(trials, pd.DataFrame):
        if key not in trials.columns:
            raise ValueError(f"Missing required trial column '{key}'.")
        arr = trials[key].to_numpy()
    elif isinstance(trials, Mapping):
        if key not in trials:
            raise ValueError(f"Missing required trial field '{key}'.")
        arr = np.asarray(trials[key])
    else:
        raise TypeError(
            "trials must be a ValidatedTrials, pandas.DataFrame, or mapping of trial columns."
        )

    if arr.ndim != 1:
        raise ValueError(f"Trial field '{key}' must be 1-D, got shape {arr.shape}.")
    return arr


def _parse_int_array(raw: np.ndarray, name: str, min_value: int) -> np.ndarray:
    """Validate and convert an array of integer-valued trial quantities."""
    try:
        numeric = raw.astype(np.float64)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Trial field '{name}' must be numeric.") from exc

    if not np.all(np.isfinite(numeric)):
        raise ValueError(f"Trial field '{name}' contains NaN or infinite values.")
    if not np.all(np.floor(numeric) == numeric):
        raise ValueError(f"Trial field '{name}' must contain whole integers.")

    ints = numeric.astype(np.int64)
    if np.any(ints < min_value):
        raise ValueError(f"Trial field '{name}' must be >= {min_value}.")
    return ints


def _parse_probe_types(raw: np.ndarray) -> np.ndarray:
    """Convert probe_type labels ('ltm'/'new') into a boolean mask (True for 'ltm')."""
    normalized = [str(item).strip().lower() for item in raw.tolist()]
    invalid = sorted({val for val in normalized if val not in _VALID_PROBE_TYPES})
    if invalid:
        raise ValueError(
            f"probe_type values must be 'ltm' or 'new'; got invalid values: {invalid}."
        )
    return np.array([val == "ltm" for val in normalized], dtype=bool)


def validate_trials(
    trials: ValidatedTrials | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
) -> ValidatedTrials:
    """Validate trial-level inputs and return normalized NumPy arrays.

    Required trial fields:
        - ``set_size``: total array items N_t >= 1 (int)
        - ``n_ltm``: LTM-supported items 0 <= N_ltm <= N_t (int)
        - ``ltm_strength``: LTM strength s_t in [0.0, 1.0] (float)
        - ``chunk_size``: nominal chunk size c_t >= 1 (int)
        - ``probe_type``: 'ltm' or 'new'
        - ``n_alternatives``: m-AFC options m_t >= 2 (int)
    """
    if isinstance(trials, ValidatedTrials):
        return trials

    raw_set_size = _extract_column(trials, "set_size")
    raw_n_ltm = _extract_column(trials, "n_ltm")
    raw_strength = _extract_column(trials, "ltm_strength")
    raw_chunk_size = _extract_column(trials, "chunk_size")
    raw_probe = _extract_column(trials, "probe_type")
    raw_alts = _extract_column(trials, "n_alternatives")

    lengths = {
        raw_set_size.shape[0],
        raw_n_ltm.shape[0],
        raw_strength.shape[0],
        raw_chunk_size.shape[0],
        raw_probe.shape[0],
        raw_alts.shape[0],
    }
    if len(lengths) != 1:
        raise ValueError("All trial fields must have identical lengths.")
    if next(iter(lengths)) == 0:
        raise ValueError("trials must contain at least one trial.")

    set_size = _parse_int_array(raw_set_size, "set_size", min_value=1)
    n_ltm = _parse_int_array(raw_n_ltm, "n_ltm", min_value=0)
    if np.any(n_ltm > set_size):
        raise ValueError("n_ltm cannot exceed set_size on any trial.")

    try:
        ltm_strength = raw_strength.astype(np.float64)
    except (TypeError, ValueError) as exc:
        raise ValueError("Trial field 'ltm_strength' must be numeric.") from exc
    if not np.all(np.isfinite(ltm_strength)):
        raise ValueError("Trial field 'ltm_strength' contains NaN or infinite values.")
    if np.any((ltm_strength < 0.0) | (ltm_strength > 1.0)):
        raise ValueError("Trial field 'ltm_strength' must lie within [0.0, 1.0].")

    chunk_size = _parse_int_array(raw_chunk_size, "chunk_size", min_value=1)
    is_ltm_probe = _parse_probe_types(raw_probe)
    if np.any(is_ltm_probe & (n_ltm == 0)):
        raise ValueError("Cannot probe 'ltm' on a trial where n_ltm == 0.")
    if np.any((~is_ltm_probe) & (n_ltm == set_size)):
        raise ValueError("Cannot probe 'new' on a trial where n_ltm == set_size.")

    n_alternatives = _parse_int_array(raw_alts, "n_alternatives", min_value=2)

    return ValidatedTrials(
        set_size=set_size.astype(np.float64),
        n_ltm=n_ltm.astype(np.float64),
        n_new=(set_size - n_ltm).astype(np.float64),
        ltm_strength=ltm_strength,
        chunk_size=chunk_size.astype(np.float64),
        is_ltm_probe=is_ltm_probe,
        n_alternatives=n_alternatives.astype(np.float64),
    )


def validate_observed_responses(
    observed: Sequence[int] | np.ndarray | pd.Series,
    expected_length: int,
) -> np.ndarray:
    """Validate binary trial accuracy responses (0 or 1) matching expected_length."""
    arr = np.asarray(observed)
    if arr.ndim != 1 or arr.shape[0] != expected_length:
        raise ValueError(
            f"observed responses must be 1-D with length {expected_length}, got shape {arr.shape}."
        )
    try:
        numeric = arr.astype(np.float64)
    except (TypeError, ValueError) as exc:
        raise ValueError("observed responses must be numeric (0 or 1).") from exc

    if not np.all(np.isfinite(numeric)):
        raise ValueError("observed responses contain NaN or infinite values.")
    if not np.all((numeric == 0.0) | (numeric == 1.0)):
        raise ValueError("observed responses must contain only 0 or 1.")
    return numeric.astype(np.int64)


def slot_maintenance_probability(capacity: float, effective_load: np.ndarray) -> np.ndarray:
    """Compute discrete-capacity slot maintenance probability min(1, K / max(1, N_eff))."""
    safe_load = np.maximum(1.0, effective_load)
    return np.minimum(1.0, capacity / safe_load)


class BaseWMModel(ABC):
    """Abstract base class for competing WM-LTM m-AFC behavioural process models."""

    name: str = ""
    parameter_specs: tuple[ParameterSpec, ...] = ()

    @classmethod
    def parameter_names(cls) -> tuple[str, ...]:
        """Return ordered parameter names."""
        return tuple(spec.name for spec in cls.parameter_specs)

    @classmethod
    def get_bounds(cls) -> list[tuple[float, float]]:
        """Return ordered ``[(lower, upper), ...]`` bounds for optimizers."""
        return [(spec.lower, spec.upper) for spec in cls.parameter_specs]

    @classmethod
    def get_default_parameters(cls) -> dict[str, float]:
        """Return a dictionary of default parameter values."""
        return {spec.name: spec.default for spec in cls.parameter_specs}

    @classmethod
    def validate_parameters(
        cls,
        params: Mapping[str, float] | Sequence[float] | np.ndarray,
    ) -> dict[str, float]:
        """Validate parameter names, finiteness, and bounds; return canonical dict."""
        spec_names = cls.parameter_names()
        if isinstance(params, Mapping):
            provided = set(params.keys())
            expected = set(spec_names)
            if provided != expected:
                missing = sorted(expected - provided)
                extra = sorted(provided - expected)
                raise ValueError(
                    f"Parameter mismatch for {cls.name}: missing={missing}, unexpected={extra}."
                )
            ordered_dict = {name: float(params[name]) for name in spec_names}
        elif isinstance(params, (Sequence, np.ndarray)) and not isinstance(params, (str, bytes)):
            vec = np.asarray(params, dtype=np.float64)
            if vec.ndim != 1 or vec.shape[0] != len(spec_names):
                raise ValueError(
                    f"Parameter vector for {cls.name} must have length {len(spec_names)}, got {vec.shape}."
                )
            ordered_dict = {name: float(val) for name, val in zip(spec_names, vec)}
        else:
            raise TypeError("params must be a mapping or 1-D sequence/array of floats.")

        for spec in cls.parameter_specs:
            val = ordered_dict[spec.name]
            if not np.isfinite(val):
                raise ValueError(f"Parameter '{spec.name}' for {cls.name} must be finite, got {val}.")
            if not (spec.lower <= val <= spec.upper):
                raise ValueError(
                    f"Parameter '{spec.name}'={val} out of bounds [{spec.lower}, {spec.upper}] for {cls.name}."
                )
        return ordered_dict

    @classmethod
    def to_vector(cls, params: Mapping[str, float] | Sequence[float] | np.ndarray) -> np.ndarray:
        """Validate and convert parameters into an ordered 1-D NumPy array."""
        validated = cls.validate_parameters(params)
        return np.array([validated[name] for name in cls.parameter_names()], dtype=np.float64)

    @classmethod
    def from_vector(cls, vector: Sequence[float] | np.ndarray) -> dict[str, float]:
        """Validate an ordered parameter vector and return a parameter dictionary."""
        return cls.validate_parameters(vector)

    @abstractmethod
    def _memory_probability(
        self,
        trials: ValidatedTrials,
        params: dict[str, float],
    ) -> np.ndarray:
        """Return effective memory retrieval probability P_mem in [0, 1] per trial."""

    def predict_memory_probability(
        self,
        trials: ValidatedTrials | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
        params: Mapping[str, float] | Sequence[float] | np.ndarray,
    ) -> np.ndarray:
        """Validate inputs and compute latent memory retrieval probability P_mem per trial."""
        validated_trials = validate_trials(trials)
        validated_params = self.validate_parameters(params)
        p_mem = self._memory_probability(validated_trials, validated_params)
        return np.clip(p_mem, 0.0, 1.0)

    def predict_accuracy(
        self,
        trials: ValidatedTrials | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
        params: Mapping[str, float] | Sequence[float] | np.ndarray,
    ) -> np.ndarray:
        """Compute predicted m-AFC trial accuracy p_t = 1/m + (1 - 1/m) * P_mem."""
        validated_trials = validate_trials(trials)
        p_mem = self.predict_memory_probability(validated_trials, params)
        chance = 1.0 / validated_trials.n_alternatives
        p_correct = chance + (1.0 - chance) * p_mem
        return np.clip(p_correct, 0.0, 1.0)

    def trial_log_likelihood(
        self,
        trials: ValidatedTrials | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
        observed: Sequence[int] | np.ndarray | pd.Series,
        params: Mapping[str, float] | Sequence[float] | np.ndarray,
    ) -> np.ndarray:
        """Compute Bernoulli log-likelihood per trial for observed binary accuracy."""
        validated_trials = validate_trials(trials)
        y = validate_observed_responses(observed, expected_length=validated_trials.n_trials)
        p_correct = np.clip(
            self.predict_accuracy(validated_trials, params),
            _PROB_EPSILON,
            1.0 - _PROB_EPSILON,
        )
        return y * np.log(p_correct) + (1.0 - y) * np.log(1.0 - p_correct)

    def log_likelihood(
        self,
        trials: ValidatedTrials | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
        observed: Sequence[int] | np.ndarray | pd.Series,
        params: Mapping[str, float] | Sequence[float] | np.ndarray,
    ) -> float:
        """Compute total Bernoulli log-likelihood summed across all trials."""
        return float(np.sum(self.trial_log_likelihood(trials, observed, params)))

    def simulate_trials(
        self,
        trials: ValidatedTrials | pd.DataFrame | Mapping[str, Sequence[object] | np.ndarray],
        params: Mapping[str, float] | Sequence[float] | np.ndarray,
        rng: np.random.Generator,
    ) -> np.ndarray:
        """Simulate deterministic trial-level binary accuracy (0/1) using a NumPy Generator."""
        if not isinstance(rng, np.random.Generator):
            raise TypeError("rng must be a numpy.random.Generator instance for reproducibility.")
        p_correct = self.predict_accuracy(trials, params)
        return (rng.random(p_correct.shape[0]) < p_correct).astype(np.int64)
