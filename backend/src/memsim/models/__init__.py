"""Cognitive process models (boosting, chunking, offloading) for MemSim."""

from __future__ import annotations

from .base import (
    BaseWMModel,
    ParameterSpec,
    ValidatedTrials,
    slot_maintenance_probability,
    validate_observed_responses,
    validate_trials,
)
from .boosting import BoostingModel
from .chunking import ChunkingModel
from .offloading import OffloadingModel

MODEL_REGISTRY: dict[str, type[BaseWMModel]] = {
    BoostingModel.name: BoostingModel,
    ChunkingModel.name: ChunkingModel,
    OffloadingModel.name: OffloadingModel,
}


def get_model(name: str) -> BaseWMModel:
    """Instantiate a candidate model by canonical name ('boosting', 'chunking', 'offloading')."""
    key = name.strip().lower()
    if key not in MODEL_REGISTRY:
        valid = ", ".join(sorted(MODEL_REGISTRY))
        raise ValueError(f"Unknown model '{name}'. Valid options: {valid}.")
    return MODEL_REGISTRY[key]()


__all__ = [
    "BaseWMModel",
    "BoostingModel",
    "ChunkingModel",
    "MODEL_REGISTRY",
    "OffloadingModel",
    "ParameterSpec",
    "ValidatedTrials",
    "get_model",
    "slot_maintenance_probability",
    "validate_observed_responses",
    "validate_trials",
]
