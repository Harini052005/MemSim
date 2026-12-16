"""Unit tests for Module 5: predictive checks and experimental distinguishability."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from memsim.evaluation import (  # noqa: E402
    bernoulli_jsd,
    compare_predictive_checks,
    evaluate_distinguishability,
    run_predictive_check,
)
from memsim.fitting import compare_models  # noqa: E402
from memsim.simulation import TrialDesignConfig, simulate_dataset  # noqa: E402


class TestPredictiveChecks(unittest.TestCase):
    def test_predictive_check_calibration_and_reproducibility(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(2, 4, 6, 8),
            n_ltm_values=(1, 2),
            ltm_strengths=(1.0,),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=35,
        )
        params = {"capacity": 3.2, "baseline_fidelity": 0.78, "boost_gain": 0.6}
        sim = simulate_dataset("boosting", design, params=params, seed=77)

        pc_a = run_predictive_check(
            "boosting", sim.trials, sim.trials["observed"], params=params, n_sim=150, seed=12
        )
        pc_b = run_predictive_check(
            "boosting", sim.trials, sim.trials["observed"], params=params, n_sim=150, seed=12
        )

        pd.testing.assert_frame_equal(pc_a.cell_summary, pc_b.cell_summary)
        self.assertGreaterEqual(pc_a.calibration_coverage, 0.75)
        self.assertTrue(np.isfinite(pc_a.brier_score))
        self.assertTrue(np.isfinite(pc_a.mean_log_loss))
        self.assertLess(pc_a.rmse, 0.1)

    def test_compare_predictive_checks_across_fit_results(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(4, 6),
            n_ltm_values=(2,),
            ltm_strengths=(1.0,),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=20,
        )
        sim = simulate_dataset("offloading", design, seed=15)
        comp = compare_models(sim.trials, sim.trials["observed"], n_folds=0, n_restarts=3, seed=15)
        checks = compare_predictive_checks(sim.trials, sim.trials["observed"], comp.fit_results, n_sim=50)
        self.assertEqual(set(checks.keys()), {"boosting", "chunking", "offloading"})

    def test_predictive_check_validation_errors(self) -> None:
        design = TrialDesignConfig(set_sizes=(4,), n_ltm_values=(2,), repeats_per_condition=5)
        sim = simulate_dataset("boosting", design, seed=1)
        params = [3.0, 0.75, 0.5]
        with self.assertRaises(ValueError):
            run_predictive_check("boosting", sim.trials, sim.trials["observed"], params, n_sim=0)
        with self.assertRaises(ValueError):
            run_predictive_check("boosting", sim.trials, sim.trials["observed"], params, seed=-1)
        with self.assertRaises(ValueError):
            run_predictive_check("boosting", sim.trials, sim.trials["observed"], params, group_by=())
        with self.assertRaises(ValueError):
            run_predictive_check(
                "boosting", sim.trials, sim.trials["observed"], params, group_by=("missing_col",)
            )


class TestDistinguishabilityMetrics(unittest.TestCase):
    def test_bernoulli_jsd_properties(self) -> None:
        self.assertAlmostEqual(float(bernoulli_jsd(0.7, 0.7)), 0.0, places=12)
        self.assertAlmostEqual(
            float(bernoulli_jsd(0.2, 0.8)),
            float(bernoulli_jsd(0.8, 0.2)),
            places=12,
        )
        self.assertGreater(float(bernoulli_jsd(0.0, 1.0)), 0.999)
        with self.assertRaises(ValueError):
            bernoulli_jsd(np.nan, 0.5)

    def test_distinguishability_identifies_overlapping_and_separating_conditions(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(2, 6, 8),
            n_ltm_values=(1, 3, 4),
            ltm_strengths=(0.0, 1.0),
            chunk_sizes=(1, 2),
            probe_types=("ltm", "new"),
        )
        matched = {
            "boosting": [3.0, 0.75, 0.8],
            "chunking": [3.0, 0.75, 0.8],
            "offloading": [3.0, 0.75, 0.8],
        }
        res = evaluate_distinguishability(design, model_params=matched)

        self.assertEqual(res.criterion_name, "bernoulli_jsd_and_abs_diff")
        self.assertFalse(res.overlapping_conditions.empty)
        self.assertFalse(res.separating_conditions.empty)
        self.assertTrue(len(res.limitations) >= 3)
        self.assertEqual(len(res.pairwise_summary), 3)

        # Every ltm_strength == 0.0 condition must fall into overlapping_conditions.
        zero_ltm = res.condition_table[res.condition_table["ltm_strength"] == 0.0]
        self.assertTrue((zero_ltm["separability_status"] == "overlapping").all())

    def test_distinguishability_validation_errors(self) -> None:
        design = TrialDesignConfig(set_sizes=(4,), n_ltm_values=(2,))
        with self.assertRaises(ValueError):
            evaluate_distinguishability(design, model_names=["boosting"])
        with self.assertRaises(ValueError):
            evaluate_distinguishability(design, overlap_diff_threshold=-0.1)


if __name__ == "__main__":
    unittest.main()
