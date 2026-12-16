"""Integration tests for Module 8: FastAPI endpoints and validation contracts."""

from __future__ import annotations

import shutil
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from memsim.api import create_app


class TestMemSimAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(create_app())
        cls.backend_root = Path(__file__).resolve().parents[1]

    def test_health_and_models_endpoints(self) -> None:
        res_health = self.client.get("/api/v1/health")
        self.assertEqual(res_health.status_code, 200)
        body = res_health.json()
        self.assertEqual(body["status"], "ok")
        self.assertEqual(set(body["models"]), {"boosting", "chunking", "offloading"})

        res_models = self.client.get("/api/v1/models")
        self.assertEqual(res_models.status_code, 200)
        models = res_models.json()["models"]
        self.assertEqual(len(models), 3)
        for m in models:
            self.assertEqual(len(m["parameters"]), 3)

    def test_simulate_sweep_and_compare_endpoints(self) -> None:
        sim_payload = {
            "model_name": "offloading",
            "design": {
                "set_sizes": [2, 6],
                "n_ltm_values": [1, 3],
                "ltm_strengths": [1.0],
                "chunk_sizes": [2],
                "probe_types": ["ltm", "new"],
                "n_alternatives": 3,
                "repeats_per_condition": 15,
            },
            "seed": 42,
        }
        res_sim = self.client.post("/api/v1/simulate", json=sim_payload)
        self.assertEqual(res_sim.status_code, 200)
        sim_data = res_sim.json()
        self.assertTrue(sim_data["metadata"]["is_synthetic"])
        self.assertGreater(len(sim_data["trials"]), 0)

        res_sweep = self.client.post(
            "/api/v1/sweep",
            json={"design": sim_payload["design"]},
        )
        self.assertEqual(res_sweep.status_code, 200)
        self.assertTrue(res_sweep.json()["is_synthetic"])
        self.assertGreater(len(res_sweep.json()["condition_spread"]), 0)

        # Feed simulated trials into /compare
        trials = sim_data["trials"]
        observed = [row["observed"] for row in trials]
        res_cmp = self.client.post(
            "/api/v1/compare",
            json={
                "trials": trials,
                "observed": observed,
                "n_folds": 0,
                "n_restarts": 3,
                "seed": 42,
            },
        )
        self.assertEqual(res_cmp.status_code, 200)
        cmp_data = res_cmp.json()
        self.assertIn("summary_table", cmp_data)
        self.assertIn("is_inconclusive", cmp_data)
        self.assertIn("predictive_checks", cmp_data)

    def test_recovery_distinguishability_and_manifest_endpoints(self) -> None:
        small_design = {
            "set_sizes": [2, 6],
            "n_ltm_values": [1, 2],
            "ltm_strengths": [0.0, 1.0],
            "chunk_sizes": [2],
            "probe_types": ["ltm", "new"],
            "n_alternatives": 3,
            "repeats_per_condition": 10,
        }

        res_prec = self.client.post(
            "/api/v1/recovery/parameters",
            json={"model_name": "boosting", "design": small_design, "n_runs": 2, "n_restarts": 2},
        )
        self.assertEqual(res_prec.status_code, 200)
        self.assertEqual(res_prec.json()["n_runs"], 2)

        res_mrec = self.client.post(
            "/api/v1/recovery/models",
            json={"design": small_design, "n_runs_per_model": 1, "n_folds": 0, "n_restarts": 2},
        )
        self.assertEqual(res_mrec.status_code, 200)
        self.assertEqual(len(res_mrec.json()["confusion_matrix"]), 3)

        res_dist = self.client.post(
            "/api/v1/distinguishability",
            json={"design": small_design},
        )
        self.assertEqual(res_dist.status_code, 200)
        dist_data = res_dist.json()
        self.assertEqual(dist_data["criterion_name"], "bernoulli_jsd_and_abs_diff")
        self.assertGreaterEqual(len(dist_data["limitations"]), 3)

        res_man = self.client.post("/api/v1/reproducibility/manifest?seed=42")
        self.assertEqual(res_man.status_code, 200)
        self.assertEqual(res_man.json()["manifest"]["seed"], 42)

    def test_export_report_and_security_and_validation_guards(self) -> None:
        # Invalid model returns 400
        res_bad_model = self.client.post(
            "/api/v1/simulate",
            json={"model_name": "unknown_model"},
        )
        self.assertEqual(res_bad_model.status_code, 400)

        # Unverified empirical provenance returns 400
        res_emp = self.client.post(
            "/api/v1/compare",
            json={
                "trials": [
                    {
                        "set_size": 4,
                        "n_ltm": 2,
                        "ltm_strength": 1.0,
                        "chunk_size": 2,
                        "probe_type": "ltm",
                        "n_alternatives": 3,
                    }
                ],
                "observed": [1],
                "n_folds": 0,
                "provenance": {
                    "dataset_id": "ds006979",
                    "source_type": "empirical",
                    "citation": "Ramzaoui & Beck",
                    "licence": "CC0",
                    "audit_status": "unverified",
                },
            },
        )
        self.assertEqual(res_emp.status_code, 400)

        # Path traversal in export endpoint returns 400
        res_traversal = self.client.post(
            "/api/v1/report/export",
            json={"output_subdir": "../escape"},
        )
        self.assertEqual(res_traversal.status_code, 400)

        # Valid export succeeds and cleans up test output dir
        export_subdir = "_test_api_export"
        target_dir = self.backend_root / "outputs" / export_subdir
        try:
            res_exp = self.client.post(
                "/api/v1/report/export",
                json={
                    "output_subdir": export_subdir,
                    "n_runs_model": 1,
                    "design": {
                        "set_sizes": [2, 6],
                        "n_ltm_values": [1],
                        "ltm_strengths": [0.0, 1.0],
                        "chunk_sizes": [2],
                        "probe_types": ["ltm", "new"],
                        "repeats_per_condition": 8,
                    },
                },
            )
            self.assertEqual(res_exp.status_code, 200)
            self.assertIn("run_manifest", res_exp.json()["artifacts"])
            self.assertTrue((target_dir / "run_manifest.json").is_file())
        finally:
            if target_dir.exists():
                shutil.rmtree(target_dir)


if __name__ == "__main__":
    unittest.main()
