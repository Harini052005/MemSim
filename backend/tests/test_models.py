"""Unit tests for Module 1: MemSim cognitive process models and input validation."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

# Allow running directly via `python -m unittest` even before editable install.
_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from memsim.models import (  # noqa: E402
    MODEL_REGISTRY,
    BoostingModel,
    ChunkingModel,
    OffloadingModel,
    get_model,
    validate_trials,
)


def _sample_trials() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "set_size": [2, 4, 6, 6, 8],
            "n_ltm": [1, 2, 2, 4, 4],
            "ltm_strength": [1.0, 1.0, 0.8, 0.8, 1.0],
            "chunk_size": [2, 2, 2, 2, 2],
            "probe_type": ["ltm", "new", "ltm", "new", "ltm"],
            "n_alternatives": [3, 3, 3, 2, 3],
        }
    )


class TestModelRegistryAndParameters(unittest.TestCase):
    def test_all_models_registered_with_equal_parameter_count(self) -> None:
        self.assertEqual(set(MODEL_REGISTRY.keys()), {"boosting", "chunking", "offloading"})
        for name in MODEL_REGISTRY:
            model = get_model(name)
            self.assertEqual(len(model.parameter_specs), 3)
            defaults = model.get_default_parameters()
            validated = model.validate_parameters(defaults)
            self.assertEqual(validated, defaults)
            vec = model.to_vector(defaults)
            self.assertEqual(model.from_vector(vec), defaults)

    def test_unknown_model_raises(self) -> None:
        with self.assertRaises(ValueError):
            get_model("nonexistent")

    def test_parameter_validation_rejects_invalid_inputs(self) -> None:
        model = BoostingModel()
        with self.assertRaises(ValueError):
            model.validate_parameters({"capacity": 0.5, "baseline_fidelity": 0.7, "boost_gain": 0.5})
        with self.assertRaises(ValueError):
            model.validate_parameters({"capacity": 9.0, "baseline_fidelity": 0.7, "boost_gain": 0.5})
        with self.assertRaises(ValueError):
            model.validate_parameters({"capacity": 3.0, "baseline_fidelity": 0.01, "boost_gain": 0.5})
        with self.assertRaises(ValueError):
            model.validate_parameters({"capacity": 3.0, "baseline_fidelity": 0.7, "boost_gain": 1.2})
        with self.assertRaises(ValueError):
            model.validate_parameters({"capacity": np.nan, "baseline_fidelity": 0.7, "boost_gain": 0.5})
        with self.assertRaises(ValueError):
            model.validate_parameters({"capacity": 3.0, "baseline_fidelity": 0.7})
        with self.assertRaises(ValueError):
            model.validate_parameters([3.0, 0.7])
        with self.assertRaises(TypeError):
            model.validate_parameters("invalid")  # type: ignore[arg-type]


class TestTrialValidation(unittest.TestCase):
    def test_valid_trials_dataframe_and_mapping(self) -> None:
        df = _sample_trials()
        vt_df = validate_trials(df)
        vt_dict = validate_trials(df.to_dict(orient="list"))
        self.assertEqual(vt_df.n_trials, 5)
        np.testing.assert_array_equal(vt_df.n_new, np.array([1.0, 2.0, 4.0, 2.0, 4.0]))
        np.testing.assert_array_equal(vt_df.set_size, vt_dict.set_size)

    def test_rejects_malformed_trials(self) -> None:
        base = _sample_trials().to_dict(orient="list")

        missing = dict(base)
        missing.pop("chunk_size")
        with self.assertRaises(ValueError):
            validate_trials(missing)

        empty = {k: [] for k in base}
        with self.assertRaises(ValueError):
            validate_trials(empty)

        mismatch = dict(base)
        mismatch["set_size"] = [2, 4]
        with self.assertRaises(ValueError):
            validate_trials(mismatch)

        bad_ltm = dict(base)
        bad_ltm["n_ltm"] = [3, 2, 2, 4, 4]  # exceeds set_size[0]=2
        with self.assertRaises(ValueError):
            validate_trials(bad_ltm)

        bad_strength = dict(base)
        bad_strength["ltm_strength"] = [1.5, 1.0, 0.8, 0.8, 1.0]
        with self.assertRaises(ValueError):
            validate_trials(bad_strength)

        bad_chunk = dict(base)
        bad_chunk["chunk_size"] = [0, 2, 2, 2, 2]
        with self.assertRaises(ValueError):
            validate_trials(bad_chunk)

        bad_alts = dict(base)
        bad_alts["n_alternatives"] = [1, 3, 3, 2, 3]
        with self.assertRaises(ValueError):
            validate_trials(bad_alts)

        bad_probe = dict(base)
        bad_probe["probe_type"] = ["unknown", "new", "ltm", "new", "ltm"]
        with self.assertRaises(ValueError):
            validate_trials(bad_probe)

        impossible_ltm_probe = {
            "set_size": [4],
            "n_ltm": [0],
            "ltm_strength": [1.0],
            "chunk_size": [2],
            "probe_type": ["ltm"],
            "n_alternatives": [3],
        }
        with self.assertRaises(ValueError):
            validate_trials(impossible_ltm_probe)

        impossible_new_probe = {
            "set_size": [4],
            "n_ltm": [4],
            "ltm_strength": [1.0],
            "chunk_size": [2],
            "probe_type": ["new"],
            "n_alternatives": [3],
        }
        with self.assertRaises(ValueError):
            validate_trials(impossible_new_probe)


class TestCognitiveMechanismPredictions(unittest.TestCase):
    def test_baseline_equivalence_when_ltm_effect_is_zero(self) -> None:
        trials = _sample_trials()
        params_zero = {
            "boosting": {"capacity": 3.0, "baseline_fidelity": 0.8, "boost_gain": 0.0},
            "chunking": {"capacity": 3.0, "baseline_fidelity": 0.8, "chunk_efficiency": 0.0},
            "offloading": {"capacity": 3.0, "baseline_fidelity": 0.8, "offload_prob": 0.0},
        }
        preds = {name: get_model(name).predict_accuracy(trials, p) for name, p in params_zero.items()}
        np.testing.assert_allclose(preds["boosting"], preds["chunking"])
        np.testing.assert_allclose(preds["boosting"], preds["offloading"])

        # Also identical across all models when ltm_strength == 0 even with positive gains.
        no_ltm_trials = trials.copy()
        no_ltm_trials["ltm_strength"] = 0.0
        preds_no_ltm = [
            get_model(name).predict_accuracy(no_ltm_trials, [3.0, 0.8, 0.9])
            for name in ("boosting", "chunking", "offloading")
        ]
        np.testing.assert_allclose(preds_no_ltm[0], preds_no_ltm[1])
        np.testing.assert_allclose(preds_no_ltm[0], preds_no_ltm[2])

    def test_boosting_has_no_spillover_to_novel_items(self) -> None:
        model = BoostingModel()
        trials = pd.DataFrame(
            {
                "set_size": [6, 6],
                "n_ltm": [1, 5],
                "ltm_strength": [1.0, 1.0],
                "chunk_size": [2, 2],
                "probe_type": ["new", "new"],
                "n_alternatives": [3, 3],
            }
        )
        acc = model.predict_accuracy(trials, {"capacity": 3.0, "baseline_fidelity": 0.8, "boost_gain": 0.9})
        self.assertAlmostEqual(acc[0], acc[1], places=12)

    def test_chunking_matches_boosting_at_chunk_size_1_and_spills_over_at_chunk_size_2(self) -> None:
        boosting = BoostingModel()
        chunking = ChunkingModel()

        trials_c1 = _sample_trials()
        trials_c1["chunk_size"] = 1
        params = [3.0, 0.75, 0.7]
        np.testing.assert_allclose(
            boosting.predict_accuracy(trials_c1, params),
            chunking.predict_accuracy(trials_c1, params),
        )

        # At chunk_size = 2 and set_size = 6 > capacity = 3, more LTM items must help novel probes.
        trials_c2 = pd.DataFrame(
            {
                "set_size": [6, 6],
                "n_ltm": [1, 4],
                "ltm_strength": [1.0, 1.0],
                "chunk_size": [2, 2],
                "probe_type": ["new", "new"],
                "n_alternatives": [3, 3],
            }
        )
        acc_c2 = chunking.predict_accuracy(trials_c2, params)
        self.assertGreater(acc_c2[1], acc_c2[0])

    def test_offloading_spills_over_at_chunk_size_1_and_buffers_ltm_load(self) -> None:
        offloading = OffloadingModel()
        params = {"capacity": 3.0, "baseline_fidelity": 0.75, "offload_prob": 0.8}

        trials_novel = pd.DataFrame(
            {
                "set_size": [6, 6],
                "n_ltm": [1, 4],
                "ltm_strength": [1.0, 1.0],
                "chunk_size": [1, 1],
                "probe_type": ["new", "new"],
                "n_alternatives": [3, 3],
            }
        )
        acc_novel = offloading.predict_accuracy(trials_novel, params)
        self.assertGreater(acc_novel[1], acc_novel[0])

        # Under full offloading (omega=1, s=1), LTM accuracy stays 1.0 even at set_size=8.
        trials_overload = pd.DataFrame(
            {
                "set_size": [4, 8],
                "n_ltm": [2, 4],
                "ltm_strength": [1.0, 1.0],
                "chunk_size": [1, 1],
                "probe_type": ["ltm", "ltm"],
                "n_alternatives": [3, 3],
            }
        )
        acc_overload = offloading.predict_accuracy(
            trials_overload, {"capacity": 3.0, "baseline_fidelity": 0.7, "offload_prob": 1.0}
        )
        np.testing.assert_allclose(acc_overload, np.array([1.0, 1.0]))


class TestLikelihoodAndSimulation(unittest.TestCase):
    def test_predictions_bounded_and_likelihood_matches_sum(self) -> None:
        trials = _sample_trials()
        observed = np.array([1, 0, 1, 1, 0])
        for name in MODEL_REGISTRY:
            model = get_model(name)
            params = model.get_default_parameters()
            p_pred = model.predict_accuracy(trials, params)
            chance = 1.0 / trials["n_alternatives"].to_numpy()
            self.assertTrue(np.all(p_pred >= chance - 1e-12))
            self.assertTrue(np.all(p_pred <= 1.0))

            ll_per_trial = model.trial_log_likelihood(trials, observed, params)
            ll_total = model.log_likelihood(trials, observed, params)
            self.assertTrue(np.all(np.isfinite(ll_per_trial)))
            self.assertAlmostEqual(ll_total, float(np.sum(ll_per_trial)), places=12)

    def test_invalid_observed_responses_raise(self) -> None:
        model = BoostingModel()
        trials = _sample_trials()
        params = model.get_default_parameters()
        with self.assertRaises(ValueError):
            model.log_likelihood(trials, [1, 0], params)
        with self.assertRaises(ValueError):
            model.log_likelihood(trials, [1, 2, 0, 1, 0], params)

    def test_simulation_reproducibility_with_numpy_generator(self) -> None:
        trials = _sample_trials()
        for name in MODEL_REGISTRY:
            model = get_model(name)
            params = model.get_default_parameters()
            sim_a = model.simulate_trials(trials, params, np.random.default_rng(42))
            sim_b = model.simulate_trials(trials, params, np.random.default_rng(42))
            np.testing.assert_array_equal(sim_a, sim_b)
            self.assertTrue(np.all((sim_a == 0) | (sim_a == 1)))

            with self.assertRaises(TypeError):
                model.simulate_trials(trials, params, 42)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
