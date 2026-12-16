"""Chunking account of LTM support in visual working memory.

Theoretical basis: Thalmann, Souza, & Oberauer (2019); Nassar, Helmers, & Frank (2018);
Ngiam, Brissenden, & Awh (2019). Pre-learned multi-element chunks (chunk_size >= 2)
compress effective WM load while chunk pointers remain bounded by WM capacity K.
"""

from __future__ import annotations

import numpy as np

from .base import (
    BaseWMModel,
    ParameterSpec,
    ValidatedTrials,
    slot_maintenance_probability,
)


class ChunkingModel(BaseWMModel):
    """Chunking process model with parameters (capacity, baseline_fidelity, chunk_efficiency)."""

    name = "chunking"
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
            description="Baseline retrieval fidelity q_0 for unchunked WM items.",
        ),
        ParameterSpec(
            name="chunk_efficiency",
            lower=0.0,
            upper=1.0,
            default=0.5,
            description="Chunk compression efficiency and LTM chunk-retrieval gain gamma.",
        ),
    )

    def _memory_probability(
        self,
        trials: ValidatedTrials,
        params: dict[str, float],
    ) -> np.ndarray:
        capacity = params["capacity"]
        q0 = params["baseline_fidelity"]
        gamma = params["chunk_efficiency"]

        # Compression occurs only when chunk_size >= 2; for chunk_size == 1 this term is 0.
        compression_fraction = gamma * trials.ltm_strength * (1.0 - 1.0 / trials.chunk_size)
        effective_load = np.maximum(
            1.0,
            trials.n_new + trials.n_ltm * (1.0 - compression_fraction),
        )
        w_slot = slot_maintenance_probability(capacity=capacity, effective_load=effective_load)
        q_ltm = q0 + gamma * trials.ltm_strength * (1.0 - q0)
        q_trial = np.where(trials.is_ltm_probe, q_ltm, q0)
        return w_slot * q_trial
