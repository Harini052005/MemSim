"""Unit tests for Module 3: likelihoods, multi-start MLE optimizer, and model comparison."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from memsim.fitting import (  # noqa: E402
    compare_models,
    compute_information_criteria,
    fit_model,
    negative_log_likelihood,
)
from memsim.models import get_model  # noqa: E402
from memsim.simulation import TrialDesignConfig, simulate_dataset  # noqa: E402


class TestLikelihoodHelpers(unittest.TestCase):
    def test_information_criteria_math_and_validation(self) -> None:
        ic = compute_information_criteria(log_likelihood=-100.0, n_params=3, n_trials=200)
        self.assertAlmostEqual(ic["aic"], 206.0)
        self.assertAlmostEqual(ic["bic"], 3.0 * np.log(200.0) + 200.0)
        self.assertTrue(np.isfinite(ic["aicc"]))

        small = compute_information_criteria(log_likelihood=-5.0, n_params=3, n_trials=4)
        self.assertTrue(np.isnan(small["aicc"]))

        with self.assertRaises(ValueError):
            compute_information_criteria(log_likelihood=np.nan, n_params=3, n_trials=10)
        with self.assertRaises(ValueError):
            compute_information_criteria(log_likelihood=-10.0, n_params=0, n_trials=10)
        with self.assertRaises(ValueError):
            compute_information_criteria(log_likelihood=-10.0, n_params=3, n_trials=0)

    def test_negative_log_likelihood_matches_model(self) -> None:
        design = TrialDesignConfig(set_sizes=(4,), n_ltm_values=(2,), repeats_per_condition=5)
        sim = simulate_dataset("boosting", design, seed=11)
        model = get_model("boosting")
        params = model.get_default_parameters()
        self.assertAlmostEqual(
            negative_log_likelihood(model, sim.trials, sim.trials["observed"], params),
            -model.log_likelihood(sim.trials, sim.trials["observed"], params),
        )


class TestOptimizerAndDiagnostics(unittest.TestCase):
    def test_fit_model_recovers_parameters_and_is_deterministic(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(2, 4, 6, 8),
            n_ltm_values=(1, 2, 4),
            ltm_strengths=(0.5, 1.0),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            n_alternatives=3,
            repeats_per_condition=40,
        )
        true_params = {"capacity": 3.2, "baseline_fidelity": 0.72, "boost_gain": 0.65}
        sim = simulate_dataset("boosting", design, params=true_params, seed=101)

        fit_a = fit_model("boosting", sim.trials, sim.trials["observed"], n_restarts=5, seed=7)
        fit_b = fit_model("boosting", sim.trials, sim.trials["observed"], n_restarts=5, seed=7)

        self.assertTrue(fit_a.converged)
        self.assertEqual(fit_a.parameters, fit_b.parameters)
        self.assertAlmostEqual(fit_a.parameters["capacity"], true_params["capacity"], delta=0.5)
        self.assertAlmostEqual(
            fit_a.parameters["baseline_fidelity"], true_params["baseline_fidelity"], delta=0.08
        )
        self.assertAlmostEqual(fit_a.parameters["boost_gain"], true_params["boost_gain"], delta=0.15)
        self.assertTrue(fit_a.hessian_invertible)
        self.assertTrue(all(np.isfinite(v) for v in fit_a.parameter_se.values()))

    def test_boundary_hit_emits_diagnostic_warning(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(4, 6),
            n_ltm_values=(2,),
            ltm_strengths=(1.0,),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=60,
        )
        sim = simulate_dataset(
            "boosting",
            design,
            params={"capacity": 3.0, "baseline_fidelity": 0.75, "boost_gain": 0.0},
            seed=21,
        )
        fit = fit_model("boosting", sim.trials, sim.trials["observed"], n_restarts=4, seed=5)
        # If estimate hits lower bound 0.0, boundary_hits & warnings should transparently record it.
        if fit.parameters["boost_gain"] <= 1e-5:
            self.assertTrue(any("boost_gain" in hit for hit in fit.boundary_hits))
            self.assertFalse(fit.hessian_invertible)
            self.assertTrue(len(fit.warnings) > 0)

    def test_invalid_optimizer_arguments_raise(self) -> None:
        design = TrialDesignConfig(set_sizes=(4,), n_ltm_values=(2,), repeats_per_condition=3)
        sim = simulate_dataset("boosting", design, seed=1)
        with self.assertRaises(ValueError):
            fit_model("boosting", sim.trials, sim.trials["observed"], n_restarts=0)
        with self.assertRaises(ValueError):
            fit_model("boosting", sim.trials, sim.trials["observed"], seed=-2)


class TestModelComparison(unittest.TestCase):
    def test_compare_models_identifies_separable_generating_model(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(2, 4, 6, 8),
            n_ltm_values=(1, 2, 4),
            ltm_strengths=(1.0,),
            chunk_sizes=(1, 2),
            probe_types=("ltm", "new"),
            n_alternatives=3,
            repeats_per_condition=50,
        )
        sim = simulate_dataset(
            "offloading",
            design,
            params={"capacity": 3.0, "baseline_fidelity": 0.75, "offload_prob": 0.85},
            seed=303,
        )
        comp = compare_models(
            sim.trials,
            sim.trials["observed"],
            n_folds=4,
            n_restarts=4,
            seed=42,
            min_cv_margin=2.0,
        )
        self.assertFalse(comp.is_inconclusive)
        self.assertEqual(comp.selected_model, "offloading")
        self.assertEqual(comp.selection_criterion, "cv_log_likelihood")
        self.assertAlmostEqual(float(comp.summary_table["aic_weight"].sum()), 1.0, places=6)
        self.assertAlmostEqual(float(comp.summary_table["bic_weight"].sum()), 1.0, places=6)

    def test_compare_models_flags_inconclusive_on_indistinguishable_data(self) -> None:
        # When ltm_strength == 0.0 everywhere, all three models predict identical probabilities.
        design = TrialDesignConfig(
            set_sizes=(2, 4),
            n_ltm_values=(1,),
            ltm_strengths=(0.0,),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=15,
        )
        sim = simulate_dataset("boosting", design, seed=88)
        comp = compare_models(
            sim.trials,
            sim.trials["observed"],
            n_folds=3,
            n_restarts=3,
            seed=10,
            min_cv_margin=2.0,
        )
        self.assertTrue(comp.is_inconclusive)
        self.assertIsNone(comp.selected_model)
        self.assertIsNotNone(comp.inconclusive_reason)

    def test_compare_models_without_cv_uses_bic_and_validates_inputs(self) -> None:
        design = TrialDesignConfig(set_sizes=(4,), n_ltm_values=(2,), repeats_per_condition=10)
        sim = simulate_dataset("boosting", design, seed=9)
        comp = compare_models(sim.trials, sim.trials["observed"], n_folds=0, n_restarts=3, seed=9)
        self.assertEqual(comp.selection_criterion, "bic")

        with self.assertRaises(ValueError):
            compare_models(sim.trials, sim.trials["observed"], model_names=["boosting"])
        with self.assertRaises(ValueError):
            compare_models(sim.trials, sim.trials["observed"], n_folds=1)
        with self.assertRaises(ValueError):
            compare_models(sim.trials, sim.trials["observed"], min_cv_margin=-0.5)


if __name__ == "__main__":
    unittest.main()
