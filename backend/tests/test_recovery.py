"""Unit tests for Module 4: parameter recovery and model recovery pipelines."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from memsim.models import get_model  # noqa: E402
from memsim.recovery import (  # noqa: E402
    INCONCLUSIVE_LABEL,
    run_model_recovery,
    run_parameter_recovery,
    sample_parameter_sets,
)
from memsim.simulation import TrialDesignConfig  # noqa: E402


class TestParameterSamplingAndRecovery(unittest.TestCase):
    def test_sample_parameter_sets_respects_bounds_and_validation(self) -> None:
        model = get_model("boosting")
        rng = np.random.default_rng(1)
        samples = sample_parameter_sets(
            model,
            n_runs=5,
            rng=rng,
            param_ranges={"capacity": (2.0, 4.0)},
        )
        self.assertEqual(len(samples), 5)
        for sample in samples:
            self.assertTrue(2.0 <= sample["capacity"] <= 4.0)

        with self.assertRaises(ValueError):
            sample_parameter_sets(model, n_runs=0, rng=rng)
        with self.assertRaises(ValueError):
            sample_parameter_sets(model, n_runs=3, rng=rng, param_ranges={"bad_param": (0.0, 1.0)})
        with self.assertRaises(ValueError):
            sample_parameter_sets(model, n_runs=3, rng=rng, param_ranges={"capacity": (0.5, 4.0)})

    def test_parameter_recovery_reproducible_and_tracks_metrics(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(2, 4, 6, 8),
            n_ltm_values=(1, 2, 4),
            ltm_strengths=(0.5, 1.0),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=25,
        )
        ranges = {
            "capacity": (2.0, 5.0),
            "baseline_fidelity": (0.60, 0.85),
            "boost_gain": (0.30, 0.85),
        }
        res_a = run_parameter_recovery(
            "boosting", design, n_runs=4, param_ranges=ranges, n_restarts=4, seed=42
        )
        res_b = run_parameter_recovery(
            "boosting", design, n_runs=4, param_ranges=ranges, n_restarts=4, seed=42
        )

        pd.testing.assert_frame_equal(res_a.runs_df, res_b.runs_df)
        pd.testing.assert_frame_equal(res_a.summary_df, res_b.summary_df)
        self.assertEqual(res_a.n_runs, 4)
        self.assertGreater(res_a.convergence_rate, 0.5)
        self.assertEqual(set(res_a.summary_df["parameter"]), {"capacity", "baseline_fidelity", "boost_gain"})
        self.assertEqual(res_a.estimate_correlation_matrix.shape, (3, 3))

    def test_parameter_recovery_validation_errors(self) -> None:
        design = TrialDesignConfig(set_sizes=(4,), n_ltm_values=(2,))
        with self.assertRaises(ValueError):
            run_parameter_recovery("boosting", design, seed=-1)
        with self.assertRaises(ValueError):
            run_parameter_recovery("boosting", design, true_param_sets=[])


class TestModelRecovery(unittest.TestCase):
    def test_model_recovery_confusion_and_inversion_matrices(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(2, 4, 6, 8),
            n_ltm_values=(1, 2, 4),
            ltm_strengths=(1.0,),
            chunk_sizes=(1, 2),
            probe_types=("ltm", "new"),
            repeats_per_condition=35,
        )
        ranges = {
            "boosting": {"capacity": (2.5, 4.0), "baseline_fidelity": (0.65, 0.80), "boost_gain": (0.55, 0.85)},
            "chunking": {"capacity": (2.5, 4.0), "baseline_fidelity": (0.65, 0.80), "chunk_efficiency": (0.55, 0.85)},
            "offloading": {"capacity": (2.5, 4.0), "baseline_fidelity": (0.65, 0.80), "offload_prob": (0.55, 0.85)},
        }
        res_a = run_model_recovery(
            design,
            n_runs_per_model=2,
            param_ranges=ranges,
            n_folds=0,
            n_restarts=3,
            seed=101,
            min_bic_margin=1.0,
        )
        res_b = run_model_recovery(
            design,
            n_runs_per_model=2,
            param_ranges=ranges,
            n_folds=0,
            n_restarts=3,
            seed=101,
            min_bic_margin=1.0,
        )

        pd.testing.assert_frame_equal(res_a.confusion_matrix, res_b.confusion_matrix)
        self.assertEqual(res_a.confusion_matrix.shape, (3, 4))
        self.assertIn(INCONCLUSIVE_LABEL, res_a.confusion_matrix.columns)
        self.assertEqual(int(res_a.confusion_matrix.to_numpy().sum()), 6)
        self.assertEqual(res_a.inversion_matrix.shape, (3, 3))
        self.assertAlmostEqual(
            res_a.overall_recovery_rate
            + res_a.overall_inconclusive_rate
            + res_a.overall_misclassification_rate,
            1.0,
            places=12,
        )
        self.assertGreater(res_a.overall_recovery_rate, 0.5)

    def test_model_recovery_reports_inconclusive_on_indistinguishable_design(self) -> None:
        # When ltm_strength == 0.0, all generating models produce identical behaviour.
        design = TrialDesignConfig(
            set_sizes=(2, 4),
            n_ltm_values=(1,),
            ltm_strengths=(0.0,),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=10,
        )
        res = run_model_recovery(
            design,
            n_runs_per_model=2,
            n_folds=0,
            n_restarts=2,
            seed=12,
            min_bic_margin=2.0,
        )
        self.assertAlmostEqual(res.overall_inconclusive_rate, 1.0)
        self.assertAlmostEqual(res.overall_recovery_rate, 0.0)
        self.assertTrue(np.isnan(res.inversion_matrix.to_numpy()).all())

    def test_model_recovery_validation_errors(self) -> None:
        design = TrialDesignConfig(set_sizes=(4,), n_ltm_values=(2,))
        with self.assertRaises(ValueError):
            run_model_recovery(design, model_names=["boosting"])
        with self.assertRaises(ValueError):
            run_model_recovery(design, n_runs_per_model=0)
        with self.assertRaises(ValueError):
            run_model_recovery(design, seed=-5)


if __name__ == "__main__":
    unittest.main()
