"""Reproducible end-to-end MemSim example: recovery + distinguishability report.

Run from ``backend/`` with:
    python examples/basic_model_recovery.py
"""

from __future__ import annotations

import sys
from pathlib import Path

_BACKEND_DIR = Path(__file__).resolve().parents[1]
_SRC_DIR = _BACKEND_DIR / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from memsim.evaluation import evaluate_distinguishability  # noqa: E402
from memsim.recovery import run_model_recovery, run_parameter_recovery  # noqa: E402
from memsim.reporting import export_recovery_report  # noqa: E402
from memsim.simulation import TrialDesignConfig  # noqa: E402


def main() -> None:
    seed = 42
    design = TrialDesignConfig(
        set_sizes=(2, 4, 6, 8),
        n_ltm_values=(1, 2, 4),
        ltm_strengths=(0.0, 0.5, 1.0),
        chunk_sizes=(1, 2),
        probe_types=("ltm", "new"),
        n_alternatives=3,
        repeats_per_condition=20,
    )

    param_res = {
        "boosting": run_parameter_recovery("boosting", design, n_runs=6, n_restarts=4, seed=seed)
    }
    model_res = run_model_recovery(
        design, n_runs_per_model=4, n_folds=0, n_restarts=3, seed=seed
    )
    dist_res = evaluate_distinguishability(design)

    out_dir = _BACKEND_DIR / "outputs" / "example_basic_model_recovery"
    exported = export_recovery_report(
        output_dir=out_dir,
        param_results=param_res,
        model_recovery=model_res,
        dist_result=dist_res,
        seed=seed,
        config=design.to_dict(),
    )
    print(f"Exported {len(exported)} reproducible artifacts to: {out_dir}")
    print("Model recovery confusion matrix:")
    print(model_res.confusion_matrix)


if __name__ == "__main__":
    main()
