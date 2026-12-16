"""Unit tests for Module 2: MemSim trial simulator and experimental condition sweeps."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from memsim.simulation import (  # noqa: E402
    TrialDesignConfig,
    build_trial_table,
    simulate_dataset,
    simulate_multi_subject,
    summarize_prediction_spread,
    sweep_model_predictions,
)


class TestTrialDesignAndBuilder(unittest.TestCase):
    def test_invalid_design_config_raises(self) -> None:
        with self.assertRaises(ValueError):
            TrialDesignConfig(set_sizes=())
        with self.assertRaises(ValueError):
            TrialDesignConfig(set_sizes=(0, 4))
        with self.assertRaises(ValueError):
            TrialDesignConfig(n_ltm_values=(-1, 2))
        with self.assertRaises(ValueError):
            TrialDesignConfig(ltm_strengths=(0.0, 1.5))
        with self.assertRaises(ValueError):
            TrialDesignConfig(chunk_sizes=(0,))
        with self.assertRaises(ValueError):
            TrialDesignConfig(probe_types=("invalid",))
        with self.assertRaises(ValueError):
            TrialDesignConfig(n_alternatives=1)
        with self.assertRaises(ValueError):
            TrialDesignConfig(repeats_per_condition=0)

    def test_build_trial_table_excludes_impossible_cells(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(2, 4),
            n_ltm_values=(0, 2, 4),
            ltm_strengths=(1.0,),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=1,
        )
        df = build_trial_table(design)
        self.assertTrue((df["n_ltm"] <= df["set_size"]).all())
        self.assertFalse(((df["n_ltm"] == 0) & (df["probe_type"] == "ltm")).any())
        self.assertFalse(((df["n_ltm"] == df["set_size"]) & (df["probe_type"] == "new")).any())
        # Valid cells: (2,0,'new'), (2,2,'ltm'), (4,0,'new'), (4,2,'ltm'), (4,2,'new'), (4,4,'ltm') -> 6
        self.assertEqual(len(df), 6)

    def test_empty_valid_cells_raises(self) -> None:
        impossible_design = TrialDesignConfig(
            set_sizes=(2,),
            n_ltm_values=(0,),
            probe_types=("ltm",),
        )
        with self.assertRaises(ValueError):
            build_trial_table(impossible_design)

    def test_shuffle_requires_generator(self) -> None:
        design = TrialDesignConfig(set_sizes=(4,), n_ltm_values=(2,), repeats_per_condition=2)
        with self.assertRaises(TypeError):
            build_trial_table(design, rng=None, shuffle=True)


class TestSimulatorReproducibilityAndCalibration(unittest.TestCase):
    def test_simulate_dataset_is_deterministic_with_seed(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(4, 6),
            n_ltm_values=(2,),
            ltm_strengths=(0.5, 1.0),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=5,
        )
        params = {"capacity": 3.0, "baseline_fidelity": 0.75, "boost_gain": 0.6}
        res_a = simulate_dataset("boosting", design, params=params, seed=123, shuffle=True)
        res_b = simulate_dataset("boosting", design, params=params, seed=123, shuffle=True)
        res_c = simulate_dataset("boosting", design, params=params, seed=999, shuffle=True)

        pd.testing.assert_frame_equal(res_a.trials, res_b.trials)
        self.assertEqual(res_a.metadata.to_dict(), res_b.metadata.to_dict())
        self.assertTrue(res_a.metadata.is_synthetic)
        self.assertEqual(res_a.metadata.model_name, "boosting")
        self.assertEqual(res_a.metadata.seed, 123)
        self.assertEqual(res_a.metadata.parameters, params)
        self.assertFalse(res_a.trials["observed"].equals(res_c.trials["observed"]))

    def test_invalid_seed_raises(self) -> None:
        design = TrialDesignConfig(set_sizes=(4,), n_ltm_values=(2,), repeats_per_condition=1)
        with self.assertRaises(ValueError):
            simulate_dataset("boosting", design, seed=-1)
        with self.assertRaises(ValueError):
            simulate_dataset("boosting", design, seed=True)  # type: ignore[arg-type]

    def test_custom_trials_dataframe_simulation(self) -> None:
        custom = pd.DataFrame(
            {
                "set_size": [4, 6],
                "n_ltm": [2, 3],
                "ltm_strength": [1.0, 0.8],
                "chunk_size": [2, 2],
                "probe_type": ["ltm", "new"],
                "n_alternatives": [3, 3],
            }
        )
        res = simulate_dataset("offloading", custom, seed=7)
        self.assertEqual(len(res.trials), 2)
        self.assertTrue(res.metadata.design_config["custom_trials"])

    def test_empirical_mean_matches_predicted_probability(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(6,),
            n_ltm_values=(3,),
            ltm_strengths=(1.0,),
            chunk_sizes=(2,),
            probe_types=("ltm",),
            n_alternatives=3,
            repeats_per_condition=3000,
        )
        res = simulate_dataset("chunking", design, params=[3.0, 0.7, 0.6], seed=2026)
        empirical = float(res.trials["observed"].mean())
        predicted = float(res.trials["p_correct_true"].iloc[0])
        self.assertAlmostEqual(empirical, predicted, delta=0.025)

    def test_multi_subject_simulation_reproducibility(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(4, 6),
            n_ltm_values=(2,),
            ltm_strengths=(1.0,),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=3,
        )
        subjects = [
            {"capacity": 2.5, "baseline_fidelity": 0.7, "offload_prob": 0.4},
            {"capacity": 4.0, "baseline_fidelity": 0.85, "offload_prob": 0.8},
        ]
        df_a, meta_a = simulate_multi_subject("offloading", design, subjects, base_seed=55)
        df_b, meta_b = simulate_multi_subject("offloading", design, subjects, base_seed=55)
        pd.testing.assert_frame_equal(df_a, df_b)
        self.assertEqual(len(meta_a), 2)
        self.assertEqual([m.seed for m in meta_a], [m.seed for m in meta_b])
        self.assertEqual(df_a["subject_id"].unique().tolist(), ["sub-001", "sub-002"])

        with self.assertRaises(ValueError):
            simulate_multi_subject("offloading", design, [])


class TestDesignSweep(unittest.TestCase):
    def test_sweep_identifies_overlap_and_separation(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(2, 6),
            n_ltm_values=(1, 3),
            ltm_strengths=(0.0, 1.0),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=5,
        )
        matched = {
            "boosting": [3.0, 0.75, 0.8],
            "chunking": [3.0, 0.75, 0.8],
            "offloading": [3.0, 0.75, 0.8],
        }
        sweep = sweep_model_predictions(design, model_params=matched)
        spread = summarize_prediction_spread(sweep)

        # When ltm_strength == 0.0, all three models predict identical accuracy.
        zero_ltm = spread[spread["ltm_strength"] == 0.0]
        np.testing.assert_allclose(zero_ltm["max_pairwise_diff"], 0.0)

        # At set_size=6, n_ltm=3, ltm_strength=1.0, models diverge on novel spillover & load.
        high_load = spread[(spread["set_size"] == 6) & (spread["n_ltm"] == 3) & (spread["ltm_strength"] == 1.0)]
        self.assertTrue((high_load["max_pairwise_diff"] > 0.05).all())

    def test_sweep_validation(self) -> None:
        design = TrialDesignConfig(set_sizes=(4,), n_ltm_values=(2,))
        with self.assertRaises(ValueError):
            sweep_model_predictions(design, model_names=[])
        with self.assertRaises(ValueError):
            summarize_prediction_spread(pd.DataFrame())
        with self.assertRaises(ValueError):
            summarize_prediction_spread(pd.DataFrame({"set_size": [4]}))


if __name__ == "__main__":
    unittest.main()
