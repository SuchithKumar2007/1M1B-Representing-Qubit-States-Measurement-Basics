"""Chart and circuit-diagram helpers for the Qubit Lab project.

This file turns ExperimentResult objects into Matplotlib figures:
    * histogram_figure()              -> measurement counts for one experiment
    * probability_comparison_figure() -> ideal probabilities for all experiments
    * circuit_figure()                -> Qiskit's graphic circuit diagram

The figures use a dark navy style so they fit the Streamlit dashboard.
"""

from __future__ import annotations

import io
from pathlib import Path

import matplotlib

# Agg is a file-only backend. It works on computers without a display and is
# safe inside a web server such as Streamlit.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np

from quantum_experiments import EXPERIMENT_KEYS, ExperimentResult, RepeatMeasurementResult

# Colours shared by all charts.
COLORS = {
    "background": "#080F24",
    "text": "#E6EEFB",
    "muted": "#93A7C6",
    "grid": "#1C2B4A",
    "axis": "#31446A",
    "zero": "#22D3EE",  # electric cyan for outcome |0⟩
    "one": "#8B5CF6",  # violet for outcome |1⟩
    "zero_edge": "#A5F3FC",
    "one_edge": "#DDD6FE",
}

COMPARISON_LABELS = {
    "initial": "Initial |0⟩",
    "x_gate": "Pauli-X gate",
    "h_gate": "Hadamard gate",
}

# Style used by Qiskit's Matplotlib circuit drawer. Only keys supported by
# Qiskit are used here. Gate colours are set with the nested "displaycolor"
# dictionary, where each entry is [face colour, text colour].
CIRCUIT_STYLE = {
    "name": "iqp",
    "backgroundcolor": COLORS["background"],
    "linecolor": "#7DD3FC",
    "textcolor": COLORS["text"],
    "gatetextcolor": "#F8FAFC",
    "subtextcolor": "#A5B7D4",
    "creglinecolor": "#64748B",
    "gatefacecolor": "#14213F",
    "barrierfacecolor": "#334969",
    "fontsize": 13,
    "subfontsize": 9,
    "displaycolor": {
        "x": ["#6D28D9", "#FFFFFF"],  # violet for Pauli-X
        "h": ["#0E7490", "#FFFFFF"],  # teal-cyan for Hadamard
        "ry": ["#0284C7", "#FFFFFF"],  # sky blue for RY rotation
        "reset": ["#475569", "#FFFFFF"],  # slate for reset
        "measure": ["#312E81", "#FFFFFF"],  # indigo for measurement
        "barrier": ["#334969", "#E2E8F0"],
    },
}


def _use_dark_plot_style() -> None:
    """Set Matplotlib defaults for the dark dashboard theme."""
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "text.color": COLORS["text"],
            "axes.labelcolor": COLORS["muted"],
            "axes.facecolor": COLORS["background"],
            "figure.facecolor": COLORS["background"],
            "figure.edgecolor": COLORS["background"],
            "savefig.facecolor": COLORS["background"],
            "savefig.edgecolor": COLORS["background"],
            "xtick.color": COLORS["muted"],
            "ytick.color": COLORS["muted"],
        }
    )


_use_dark_plot_style()


def _style_axes(ax, ylabel: str | None = None) -> None:
    """Apply a clean, minimal look to a chart's axes."""
    ax.set_facecolor(COLORS["background"])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(COLORS["axis"])
    ax.spines["bottom"].set_linewidth(1.0)
    ax.tick_params(axis="both", length=0, pad=8, labelsize=9.5)
    ax.yaxis.grid(True, color=COLORS["grid"], linewidth=0.8, alpha=0.75)
    ax.set_axisbelow(True)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=9.5, labelpad=9)


def _add_chart_heading(fig, title: str, subtitle: str) -> None:
    """Place a left-aligned title and a right-aligned subtitle on a figure."""
    fig.text(
        0.018,
        0.962,
        title,
        ha="left",
        va="top",
        fontsize=13.5,
        fontweight="bold",
        color=COLORS["text"],
    )
    fig.text(
        0.982,
        0.966,
        subtitle,
        ha="right",
        va="top",
        fontsize=8.5,
        color=COLORS["muted"],
    )


def figure_to_png(fig, dpi: int = 170) -> bytes:
    """Convert a Matplotlib figure to PNG bytes and close the figure."""
    buffer = io.BytesIO()
    fig.savefig(
        buffer,
        format="png",
        dpi=dpi,
        bbox_inches="tight",
        pad_inches=0.16,
        facecolor=fig.get_facecolor(),
    )
    plt.close(fig)
    return buffer.getvalue()


def save_figure(fig, path: str | Path, dpi: int = 180) -> Path:
    """Save a Matplotlib figure to a file and close it."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        path,
        dpi=dpi,
        bbox_inches="tight",
        pad_inches=0.16,
        facecolor=fig.get_facecolor(),
    )
    plt.close(fig)
    return path


def histogram_figure(result: ExperimentResult):
    """Create a bar chart of measured counts for outcomes 0 and 1."""
    fig, ax = plt.subplots(figsize=(7.4, 4.25))

    counts = [result.counts["0"], result.counts["1"]]
    total = sum(counts)
    percents = [count / total * 100 if total else 0.0 for count in counts]

    # Two bars: cyan for 0 and violet for 1.
    bars = ax.bar(
        [0, 1],
        counts,
        width=0.5,
        color=[COLORS["zero"], COLORS["one"]],
        edgecolor=[COLORS["zero_edge"], COLORS["one_edge"]],
        linewidth=1.2,
        zorder=3,
    )
    # Add a faint wide "glow" bar behind each bar for the futuristic look.
    ax.bar(
        [0, 1],
        counts,
        width=0.68,
        color=[COLORS["zero"], COLORS["one"]],
        alpha=0.10,
        linewidth=0,
        zorder=2,
    )

    _style_axes(ax, ylabel="Number of shots")
    ax.set_xlim(-0.62, 1.62)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["|0⟩  (outcome 0)", "|1⟩  (outcome 1)"], fontsize=10.5)
    for tick in ax.get_xticklabels():
        tick.set_color(COLORS["text"])

    highest = max(counts) if counts else 0
    ax.set_ylim(0, max(highest * 1.28, 10))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{int(value):,}"))

    # Write the count and percentage above each bar.
    for bar, count, percent in zip(bars, counts, percents):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(highest, 1) * 0.035,
            f"{count:,} counts\n({percent:.1f}%)",
            ha="center",
            va="bottom",
            color=COLORS["text"],
            fontsize=10.5,
            fontweight="bold",
            linespacing=1.35,
        )

    _add_chart_heading(
        fig,
        f"{result.title} · {result.shots:,} shots",
        "Qiskit Aer simulator",
    )
    fig.subplots_adjust(left=0.105, right=0.975, top=0.80, bottom=0.16)
    return fig


def probability_comparison_figure(results: dict[str, ExperimentResult]):
    """Create grouped bars that compare P(0) and P(1) for all experiments."""
    fig, ax = plt.subplots(figsize=(8.8, 4.3))

    keys = list(EXPERIMENT_KEYS)
    p_zero = [results[key].probabilities["0"] * 100 for key in keys]
    p_one = [results[key].probabilities["1"] * 100 for key in keys]
    positions = np.arange(len(keys))
    width = 0.33

    ax.axhline(50, color=COLORS["axis"], linewidth=1.0, linestyle=(0, (4, 4)), zorder=1)

    bars_zero = ax.bar(
        positions - width / 2,
        p_zero,
        width,
        label="P(|0⟩)",
        color=COLORS["zero"],
        edgecolor=COLORS["zero_edge"],
        linewidth=1.0,
        zorder=3,
    )
    bars_one = ax.bar(
        positions + width / 2,
        p_one,
        width,
        label="P(|1⟩)",
        color=COLORS["one"],
        edgecolor=COLORS["one_edge"],
        linewidth=1.0,
        zorder=3,
    )

    _style_axes(ax, ylabel="Probability before measurement")
    ax.set_ylim(0, 118)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xticks(positions)
    ax.set_xticklabels([COMPARISON_LABELS[key] for key in keys], fontsize=10.5)
    for tick in ax.get_xticklabels():
        tick.set_color(COLORS["text"])

    # Write percentage labels above every bar.
    for bars, values in ((bars_zero, p_zero), (bars_one, p_one)):
        for bar, value in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value + 2.2,
                f"{value:.0f}%",
                ha="center",
                va="bottom",
                color=COLORS["text"],
                fontsize=10,
                fontweight="bold",
            )

    legend = ax.legend(
        loc="upper right",
        ncol=2,
        frameon=False,
        fontsize=9.5,
        handlelength=1.2,
        columnspacing=1.2,
        borderaxespad=0.2,
    )
    for text in legend.get_texts():
        text.set_color(COLORS["text"])

    _add_chart_heading(
        fig,
        "Probability comparison",
        "Ideal statevector probabilities · before measurement",
    )
    fig.subplots_adjust(left=0.105, right=0.975, top=0.80, bottom=0.16)
    return fig


def circuit_figure(circuit):
    """Draw a Qiskit circuit with Qiskit's Matplotlib circuit drawer."""
    fig = circuit.draw(output="mpl", style=CIRCUIT_STYLE, fold=-1)
    fig.patch.set_facecolor(COLORS["background"])
    for ax in fig.axes:
        ax.set_facecolor(COLORS["background"])
    fig.set_size_inches(7.4, 2.35)
    fig.subplots_adjust(left=0.035, right=0.965, top=0.88, bottom=0.12)
    return fig


def reset_vs_no_reset_figure(
    no_reset: RepeatMeasurementResult,
    with_reset: RepeatMeasurementResult,
):
    """Compare two-measurement counts without vs. with reset + re-applying H."""
    fig, ax = plt.subplots(figsize=(8.8, 4.35))

    outcomes = ["00", "01", "10", "11"]
    no_reset_vals = [no_reset.counts[k] for k in outcomes]
    with_reset_vals = [with_reset.counts[k] for k in outcomes]
    positions = np.arange(len(outcomes))
    width = 0.34

    bars_a = ax.bar(
        positions - width / 2,
        no_reset_vals,
        width,
        label="No reset (H → M → M)",
        color=COLORS["zero"],
        edgecolor=COLORS["zero_edge"],
        linewidth=1.0,
        zorder=3,
    )
    bars_b = ax.bar(
        positions + width / 2,
        with_reset_vals,
        width,
        label="Reset + re-apply H (H → M → reset → H → M)",
        color=COLORS["one"],
        edgecolor=COLORS["one_edge"],
        linewidth=1.0,
        zorder=3,
    )

    _style_axes(ax, ylabel="Number of shots")
    highest = max(no_reset_vals + with_reset_vals + [1])
    ax.set_ylim(0, highest * 1.32)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    ax.set_xticks(positions)
    ax.set_xticklabels([f'"{k}"' for k in outcomes], fontsize=10.5)
    for tick in ax.get_xticklabels():
        tick.set_color(COLORS["text"])

    for bars, values in ((bars_a, no_reset_vals), (bars_b, with_reset_vals)):
        for bar, value in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value + highest * 0.025,
                f"{value:,}",
                ha="center",
                va="bottom",
                color=COLORS["text"],
                fontsize=9.5,
                fontweight="bold",
            )

    legend = ax.legend(
        loc="upper right",
        frameon=False,
        fontsize=9.2,
        handlelength=1.2,
    )
    for text in legend.get_texts():
        text.set_color(COLORS["text"])

    _add_chart_heading(
        fig,
        f"Reset vs. no-reset repeat · {no_reset.shots:,} shots each",
        "Mismatches: 0 without reset · ~50% with reset + H",
    )
    fig.subplots_adjust(left=0.105, right=0.975, top=0.79, bottom=0.16)
    return fig


def weighted_coin_sweep_figure(rows: list[dict[str, float]]):
    """Plot ideal |α|², |β|² curves vs. measured RY(θ) shot frequencies."""
    fig, ax = plt.subplots(figsize=(8.8, 4.35))

    smooth_deg = np.linspace(0, 180, 361)
    smooth_rad = np.radians(smooth_deg)
    ideal_p0_curve = np.cos(smooth_rad / 2) ** 2 * 100
    ideal_p1_curve = np.sin(smooth_rad / 2) ** 2 * 100

    ax.plot(
        smooth_deg,
        ideal_p0_curve,
        color=COLORS["zero"],
        linewidth=2.0,
        label="Theory P(|0⟩) = cos²(θ/2)",
        zorder=2,
    )
    ax.plot(
        smooth_deg,
        ideal_p1_curve,
        color=COLORS["one"],
        linewidth=2.0,
        label="Theory P(|1⟩) = sin²(θ/2)",
        zorder=2,
    )

    angles = [r["angle_deg"] for r in rows]
    meas_p0 = [r["measured_p0"] * 100 for r in rows]
    meas_p1 = [r["measured_p1"] * 100 for r in rows]

    ax.scatter(
        angles,
        meas_p0,
        color=COLORS["zero_edge"],
        edgecolor=COLORS["background"],
        s=58,
        zorder=4,
        label="Aer shot freq |0⟩",
    )
    ax.scatter(
        angles,
        meas_p1,
        color=COLORS["one_edge"],
        edgecolor=COLORS["background"],
        s=58,
        zorder=4,
        label="Aer shot freq |1⟩",
    )

    _style_axes(ax, ylabel="Probability / frequency (%)")
    ax.set_xlabel("RY rotation angle θ (degrees)", fontsize=9.5, labelpad=8)
    ax.set_xlim(-6, 186)
    ax.set_xticks(angles)
    ax.set_xticklabels([f"{int(a)}°" for a in angles], fontsize=9.5)
    for tick in ax.get_xticklabels():
        tick.set_color(COLORS["text"])
    ax.set_ylim(-5, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])

    legend = ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=2,
        frameon=False,
        fontsize=8.8,
        columnspacing=1.6,
    )
    for text in legend.get_texts():
        text.set_color(COLORS["text"])

    _add_chart_heading(
        fig,
        "Weighted coin via RY(θ) · Born rule check",
        "Squared amplitudes vs. Qiskit Aer shot frequencies",
    )
    fig.subplots_adjust(left=0.105, right=0.975, top=0.77, bottom=0.17)
    return fig
