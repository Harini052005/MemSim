"""Unit tests for Module 6: dataset schemas, PII checks, and gated loaders."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from memsim.data import (  # noqa: E402
    DatasetProvenance,
    TrialDataset,
    load_simulation_as_dataset,
    load_trial_dataset_csv,
    save_trial_dataset,
    validate_trial_dataset_frame,
)
from memsim.simulation import TrialDesignConfig, simulate_dataset  # noqa: E402


class TestDatasetProvenanceAndValidation(unittest.TestCase):
    def test_empirical_gate_blocks_unverified_datasets(self) -> None:
        with self.assertRaises(ValueError):
            DatasetProvenance(
                dataset_id="ds006979",
                source_type="empirical",
                citation="Ramzaoui & Beck (2024)",
                licence="CC0",
                audit_status="unverified",
            )

        approved = DatasetProvenance(
            dataset_id="approved_study",
            source_type="empirical",
            citation="Verified Study (2026)",
            licence="CC-BY-4.0",
            audit_status="approved_in_audit",
        )
        self.assertEqual(approved.audit_status, "approved_in_audit")

    def test_rejects_pii_columns_and_missing_observed(self) -> None:
        df = pd.DataFrame(
            {
                "set_size": [4, 6],
                "n_ltm": [2, 2],
                "ltm_strength": [1.0, 1.0],
                "chunk_size": [2, 2],
                "probe_type": ["ltm", "new"],
                "n_alternatives": [3, 3],
                "observed": [1, 0],
                "email": ["a@example.com", "b@example.com"],
            }
        )
        with self.assertRaises(ValueError):
            validate_trial_dataset_frame(df)

        no_obs = df.drop(columns=["email", "observed"])
        with self.assertRaises(ValueError):
            validate_trial_dataset_frame(no_obs, require_observed=True)
        clean_df, obs = validate_trial_dataset_frame(no_obs, require_observed=False)
        self.assertIsNone(obs)
        self.assertEqual(len(clean_df), 2)


class TestDatasetLoadersAndRoundTrip(unittest.TestCase):
    def test_simulation_adapter_and_csv_round_trip(self) -> None:
        design = TrialDesignConfig(
            set_sizes=(4, 6),
            n_ltm_values=(2,),
            ltm_strengths=(1.0,),
            chunk_sizes=(2,),
            probe_types=("ltm", "new"),
            repeats_per_condition=5,
        )
        sim = simulate_dataset("boosting", design, seed=42)
        ds = load_simulation_as_dataset(sim)
        self.assertTrue(ds.is_synthetic)
        self.assertEqual(ds.provenance.seed, 42)
        self.assertIsNotNone(ds.observed)

        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "synthetic_trials.csv"
            saved_csv, saved_meta = save_trial_dataset(ds, csv_path)
            self.assertTrue(saved_csv.is_file())
            self.assertTrue(saved_meta.is_file())

            loaded = load_trial_dataset_csv(saved_csv)
            self.assertTrue(loaded.is_synthetic)
            self.assertEqual(loaded.provenance, ds.provenance)
            np.testing.assert_array_equal(loaded.observed, ds.observed)

    def test_loader_rejects_missing_files_and_unverified_empirical_sidecar(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            missing_csv = Path(tmpdir) / "does_not_exist.csv"
            with self.assertRaises(FileNotFoundError):
                load_trial_dataset_csv(missing_csv)

            # Create CSV without sidecar -> must raise FileNotFoundError
            csv_path = Path(tmpdir) / "trials.csv"
            pd.DataFrame(
                {
                    "set_size": [4],
                    "n_ltm": [2],
                    "ltm_strength": [1.0],
                    "chunk_size": [2],
                    "probe_type": ["ltm"],
                    "n_alternatives": [3],
                    "observed": [1],
                }
            ).to_csv(csv_path, index=False)
            with self.assertRaises(FileNotFoundError):
                load_trial_dataset_csv(csv_path)

            # Create unverified empirical sidecar -> must raise ValueError
            meta_path = csv_path.with_suffix(".meta.json")
            meta_path.write_text(
                json.dumps(
                    {
                        "dataset_id": "unverified_emp",
                        "source_type": "empirical",
                        "citation": "Unknown",
                        "licence": "Unknown",
                        "audit_status": "unverified",
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_trial_dataset_csv(csv_path)


if __name__ == "__main__":
    unittest.main()
