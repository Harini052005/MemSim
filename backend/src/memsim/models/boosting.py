"""Boosting account of LTM support in visual working memory.

Theoretical basis: Rodríguez, Shepherdson, & Bartsch (2026); Bartsch & Shepherdson (2023).
LTM enhances retrieval fidelity of matching items without reducing active WM load.
"""

from __future__ import annotations

import numpy as np

from .base import (
    BaseWMModel,
    ParameterSpec,
    ValidatedTrials,
    slot_maintenance_probability,
)


class BoostingModel(BaseWMModel):
    """Boosting process model with parameters (capacity, baseline_fidelity, boost_gain)."""

    name = "boosting"
    parameter_specs = (
        ParameterSpec(
            name="capacity",
            lower=1.0,
            upper=8.0,
            default=3.5,
            description="Active working-memory capacity K in item slots.",
        ),
        ParameterSpec(
            name="baseline_fidelity",
            lower=0.05,
            upper=0.99,
            default=0.75,
            description="Baseline retrieval fidelity q_0 for an item maintained without LTM boost.",
        ),
        ParameterSpec(
            name="boost_gain",
            lower=0.0,
            upper=1.0,
            default=0.5,
            description="Proportional LTM boost beta applied to LTM-supported item fidelity.",
        ),
    )

    def _memory_probability(
        self,
        trials: ValidatedTrials,
        params: dict[str, float],
    ) -> np.ndarray:
        capacity = params["capacity"]
        q0 = params["baseline_fidelity"]
        beta = params["boost_gain"]

        # Under boosting, all N_t items remain in active WM (no load reduction).
        w_slot = slot_maintenance_probability(capacity=capacity, effective_load=trials.set_size)
        q_ltm = q0 + beta * trials.ltm_strength * (1.0 - q0)
        q_trial = np.where(trials.is_ltm_probe, q_ltm, q0)
        return w_slot * q_trial
