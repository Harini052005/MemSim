"""Offloading account of LTM support in visual working memory.

Theoretical basis: Bartsch & Shepherdson (2023); Yılmaz, Ataseven, Kruijne, Akyürek,
& Günseli (2026). LTM-supported items can be offloaded into a passive-yet-accessible
state, bypassing active WM storage regardless of chunk size.
"""

from __future__ import annotations

import numpy as np

from .base import (
    BaseWMModel,
    ParameterSpec,
    ValidatedTrials,
    slot_maintenance_probability,
)


class OffloadingModel(BaseWMModel):
    """Offloading process model with parameters (capacity, baseline_fidelity, offload_prob)."""

    name = "offloading"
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
            description="Baseline retrieval fidelity q_0 for items held in active WM.",
        ),
        ParameterSpec(
            name="offload_prob",
            lower=0.0,
            upper=1.0,
            default=0.5,
            description="Probability omega that an LTM-supported item is offloaded from active WM.",
        ),
    )

    def _memory_probability(
        self,
        trials: ValidatedTrials,
        params: dict[str, float],
    ) -> np.ndarray:
        capacity = params["capacity"]
        q0 = params["baseline_fidelity"]
        omega = params["offload_prob"]

        p_offload = omega * trials.ltm_strength
        active_load = trials.n_new + (1.0 - p_offload) * trials.n_ltm
        w_slot = slot_maintenance_probability(capacity=capacity, effective_load=active_load)

        wm_fallback = w_slot * q0
        p_mem_ltm = p_offload + (1.0 - p_offload) * wm_fallback
        return np.where(trials.is_ltm_probe, p_mem_ltm, wm_fallback)
