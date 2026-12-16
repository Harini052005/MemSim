"""Unit tests for Module 7: reproducible figures, tables, and run manifests."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from memsim.evaluation import evaluate_distinguishability  # noqa: E402
from memsim.recovery import run_model_recovery, run_parameter_recovery  # noqa: E402
from memsim.reporting import (  # noqa: E402
    build_reproducibility_manifest,
    export_dataframe_csv,
    export_recovery_report,
    plot_condition_predictions,
)
from memsim.simulation import TrialDesignConfig, sweep_model_predictions  # noqa: E402


class TestReportingFiguresAndTables(unittest.TestCase):
    def test_condition_prediction_plot_and_manifest(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(2, 4, 6),
            n_ltm_values=(1, 2),
            ltm_strengths=(1.0,),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
        )
        sweep = sweep_model_predictions(design)
        with tempfile.TemporaryDirectory() as tmpdir:
            fig_path = plot_condition_predictions(
                sweep, Path(tmpdir) / "condition_preds.png", probe_type="new", chunk_size=2, ltm_strength=1.0
            )
            self.assertTrue(fig_path.is_file())
            self.assertGreater(fig_path.stat().st_size, 0)

            with self.assertRaises(ValueError):
                plot_condition_predictions(sweep, Path(tmpdir) / "bad.png", chunk_size=99)
            with self.assertRaises(ValueError):
                export_dataframe_csv(pd.DataFrame(), Path(tmpdir) / "empty.csv")

        manifest = build_reproducibility_manifest(seed=42, config={"set_sizes": [2, 4, 6]})
        self.assertEqual(manifest["seed"], 42)
        self.assertTrue(manifest["is_synthetic"])
        self.assertIn("numpy", manifest["packages"])
        self.assertIn("python_version", manifest)

    def test_export_recovery_report_writes_all_artifacts(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(2, 4, 6),
            n_ltm_values=(1, 2),
            ltm_strengths=(0.0, 1.0),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=15,
        )
        param_res = {
            "boosting": run_parameter_recovery("boosting", design, n_runs=3, n_restarts=3, seed=7)
        }
        model_res = run_model_recovery(
            design, n_runs_per_model=2, n_folds=0, n_restarts=2, seed=7
        )
        dist_res = evaluate_distinguishability(design)

        with tempfile.TemporaryDirectory() as tmpdir:
            exported = export_recovery_report(
                output_dir=tmpdir,
                param_results=param_res,
                model_recovery=model_res,
                dist_result=dist_res,
                seed=7,
                config=design.to_dict(),
            )
            self.assertIn("run_manifest", exported)
            self.assertIn("confusion_matrix", exported)
            self.assertIn("model_recovery_fig", exported)
            self.assertIn("distinguishability_fig", exported)
            self.assertIn("param_fig_boosting", exported)
            for path in exported.values():
                self.assertTrue(path.is_file())
                self.assertGreater(path.stat().st_size, 0)

            manifest_data = json.loads(exported["run_manifest"].read_text(encoding="utf-8"))
            self.assertEqual(manifest_data["seed"], 7)


if __name__ == "__main__":
    unittest.main()
