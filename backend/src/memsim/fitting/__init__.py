"""Model likelihoods, multi-start optimization, and model comparison."""

from __future__ import annotations

from .comparison import ModelComparisonResult, compare_models, cross_validate_model
from .likelihoods import (
    compute_information_criteria,
    estimate_parameter_se,
    negative_log_likelihood,
)
from .optimise import FitResult, fit_model

__all__ = [
    "FitResult",
    "ModelComparisonResult",
    "compare_models",
    "compute_information_criteria",
    "cross_validate_model",
    "estimate_parameter_se",
    "fit_model",
    "negative_log_likelihood",
]
