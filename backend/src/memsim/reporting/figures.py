"""Reproducible Matplotlib figure generators for MemSim outputs."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Headless backend for reproducible, non-interactive rendering.

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from memsim.evaluation import DistinguishabilityResult
from memsim.recovery import ModelRecoveryResult, ParameterRecoveryResult

PALETTE = {
    "accent": "#F4BAA3",
    "background": "#F4F0E2",
    "secondary": "#A6C8E2",
    "primary": "#619DC6",
    "text": "#1E293B",
}

MODEL_COLORS = {
    "boosting": PALETTE["primary"],
    "chunking": PALETTE["accent"],
    "offloading": "#2F6B94",
}


def _save_figure(fig: plt.Figure, output_path: str | Path) -> Path:
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return target


def plot_condition_predictions(
    sweep_df: pd.DataFrame,
    output_path: str | Path,
    probe_type: str = "new",
    chunk_size: int = 2,
    ltm_strength: float = 1.0,
    title: str | None = None,
) -> Path:
    """Plot predicted m-AFC accuracy across set sizes for a condition slice."""
    if sweep_df.empty:
        raise ValueError("sweep_df must not be empty.")

    mask = (
        (sweep_df["probe_type"] == probe_type)
        & (sweep_df["chunk_size"] == chunk_size)
        & (np.isclose(sweep_df["ltm_strength"], ltm_strength))
    )
    sub = sweep_df[mask].sort_values(by=["set_size", "n_ltm"])
    if sub.empty:
        raise ValueError(
            f"No rows match probe_type={probe_type!r}, chunk_size={chunk_size}, ltm_strength={ltm_strength}."
        )

    # Aggregate mean over n_ltm per set_size when multiple n_ltm levels exist.
    agg = sub.groupby(["model", "set_size"], as_index=False)["p_correct"].mean()

    fig, ax = plt.subplots(figsize=(7.2, 4.5), facecolor=PALETTE["background"])
    ax.set_facecolor("#FFFFFF")

    for model_name, grp in agg.groupby("model", sort=True):
        ax.plot(
            grp["set_size"],
            grp["p_correct"],
            marker="o",
            linewidth=2.2,
            label=str(model_name).capitalize(),
            color=MODEL_COLORS.get(str(model_name), PALETTE["primary"]),
        )

    ax.set_xlabel("Memory Array Set Size (N)", color=PALETTE["text"])
    ax.set_ylabel("Predicted Accuracy", color=PALETTE["text"])
    ax.set_ylim(0.0, 1.05)
    ax.grid(True, linestyle="--", alpha=0.35, color=PALETTE["secondary"])
    ax.legend(frameon=True)
    resolved_title = title or (
        f"Predicted Accuracy ({probe_type.upper()} probe, chunk_size={chunk_size}, s={ltm_strength})"
    )
    ax.set_title(f"{resolved_title}\n[Synthetic Model Output]", color=PALETTE["text"], fontsize=11)
    return _save_figure(fig, output_path)


def plot_parameter_recovery(
    recovery_result: ParameterRecoveryResult,
    output_path: str | Path,
) -> Path:
    """Plot true vs. estimated scatter panels with y=x identity line and summary stats."""
    df = recovery_result.runs_df
    summary = recovery_result.summary_df.set_index("parameter")
    params = list(summary.index)
    if df.empty or not params:
        raise ValueError("ParameterRecoveryResult must contain non-empty runs_df and summary_df.")

    fig, axes = plt.subplots(
        1,
        len(params),
        figsize=(4.5 * len(params), 4.2),
        facecolor=PALETTE["background"],
    )
    if len(params) == 1:
        axes = [axes]

    for ax, param in zip(axes, params):
        ax.set_facecolor("#FFFFFF")
        x = df[f"true_{param}"].to_numpy(dtype=np.float64)
        y = df[f"est_{param}"].to_numpy(dtype=np.float64)
        low = float(min(np.min(x), np.min(y)))
        high = float(max(np.max(x), np.max(y)))

        ax.plot([low, high], [low, high], linestyle="--", color=PALETTE["accent"], linewidth=1.8)
        ax.scatter(x, y, color=PALETTE["primary"], edgecolors=PALETTE["text"], alpha=0.85)
        r_val = summary.loc[param, "pearson_r"]
        rmse_val = summary.loc[param, "rmse"]
        ax.set_title(
            f"{param}\nr={r_val:.2f}, RMSE={rmse_val:.3f}",
            color=PALETTE["text"],
            fontsize=10,
        )
        ax.set_xlabel("True Value", color=PALETTE["text"])
        ax.set_ylabel("Estimated Value", color=PALETTE["text"])
        ax.grid(True, linestyle="--", alpha=0.3, color=PALETTE["secondary"])

    fig.suptitle(
        f"Parameter Recovery: {recovery_result.model_name.capitalize()} "
        f"(n={recovery_result.n_runs}, Synthetic)",
        color=PALETTE["text"],
        fontsize=12,
    )
    fig.tight_layout()
    return _save_figure(fig, output_path)


def plot_model_confusion_matrix(
    recovery_result: ModelRecoveryResult,
    output_path: str | Path,
    use_proportions: bool = True,
) -> Path:
    """Plot generating-by-predicted confusion heatmap including 'inconclusive' outcomes."""
    matrix_df = (
        recovery_result.confusion_proportions
        if use_proportions
        else recovery_result.confusion_matrix
    )
    if matrix_df.empty:
        raise ValueError("Confusion matrix is empty.")

    data = matrix_df.to_numpy(dtype=np.float64)
    fig, ax = plt.subplots(figsize=(6.8, 4.6), facecolor=PALETTE["background"])
    im = ax.imshow(data, cmap="Blues", vmin=0.0, vmax=(1.0 if use_proportions else np.max(data)))

    ax.set_xticks(np.arange(matrix_df.shape[1]))
    ax.set_yticks(np.arange(matrix_df.shape[0]))
    ax.set_xticklabels([str(c) for c in matrix_df.columns], color=PALETTE["text"])
    ax.set_yticklabels([str(i) for i in matrix_df.index], color=PALETTE["text"])
    ax.set_xlabel("Recovered Outcome", color=PALETTE["text"])
    ax.set_ylabel("Generating Model", color=PALETTE["text"])

    threshold = 0.5 * (1.0 if use_proportions else float(np.max(data)))
    for i in range(matrix_df.shape[0]):
        for j in range(matrix_df.shape[1]):
            val = data[i, j]
            txt = f"{val:.2f}" if use_proportions else f"{int(val)}"
            ax.text(
                j,
                i,
                txt,
                ha="center",
                va="center",
                color=("#FFFFFF" if val > threshold else PALETTE["text"]),
                fontweight="bold",
            )

    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title(
        f"Model Recovery Matrix ({recovery_result.selection_criterion})\n"
        f"[Synthetic Benchmark, n={recovery_result.n_runs_per_model}/model]",
        color=PALETTE["text"],
        fontsize=11,
    )
    return _save_figure(fig, output_path)


def plot_distinguishability_summary(
    dist_result: DistinguishabilityResult,
    output_path: str | Path,
    top_n: int = 15,
) -> Path:
    """Plot min pairwise JSD (bits) across the top-N conditions from a condition sweep."""
    df = dist_result.condition_table.head(int(top_n)).copy()
    if df.empty:
        raise ValueError("Distinguishability condition_table is empty.")

    labels = [
        f"N={int(r['set_size'])}, LTM={int(r['n_ltm'])}, c={int(r['chunk_size'])}, "
        f"s={r['ltm_strength']:.1f}, {r['probe_type']}"
        for _, r in df.iterrows()
    ]
    values = df["min_pairwise_jsd"].to_numpy(dtype=np.float64)
    colors = [
        PALETTE["primary"] if s == "all_models_separable" else PALETTE["accent"]
        for s in df["separability_status"]
    ]

    fig, ax = plt.subplots(figsize=(8.0, max(4.0, 0.35 * len(df))), facecolor=PALETTE["background"])
    ax.set_facecolor("#FFFFFF")
    y_pos = np.arange(len(df))
    ax.barh(y_pos, values, color=colors, edgecolor=PALETTE["text"], linewidth=0.6)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8.5, color=PALETTE["text"])
    ax.invert_yaxis()
    ax.set_xlabel("Minimum Pairwise Bernoulli JSD (bits)", color=PALETTE["text"])
    ax.set_title(
        "Experimental Distinguishability Across Conditions\n[Synthetic Model Predictions Only]",
        color=PALETTE["text"],
        fontsize=11,
    )
    ax.grid(True, axis="x", linestyle="--", alpha=0.35, color=PALETTE["secondary"])
    return _save_figure(fig, output_path)
