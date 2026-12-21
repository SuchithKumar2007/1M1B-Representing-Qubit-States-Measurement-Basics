"""Generate sample result charts and a text summary for the screenshots folder.

Run this file from the project folder:
    python generate_screenshots.py

It runs the real Qiskit Aer experiments (all 3 core steps + both Project 4
mini-projects) and saves:
    * histograms for the initial state, Pauli-X and Hadamard experiments
    * a probability comparison chart
    * circuit diagrams
    * Reset vs. No-Reset repeat measurement circuits & comparison chart
    * Weighted Coin via RY(theta) circuit, histogram & angle-sweep chart
    * a text file with the exact simulated counts from this run

Measurement counts are random. Every run gives slightly different numbers,
but the overall pattern stays the same.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from quantum_experiments import (
    DEFAULT_SHOTS,
    EXPERIMENT_KEYS,
    ExperimentResult,
    RepeatMeasurementResult,
    run_all_experiments,
    run_repeat_measurement,
    run_reset_repeat_measurement,
    run_weighted_coin,
    sweep_weighted_coin,
)
from quantum_visuals import (
    circuit_figure,
    histogram_figure,
    probability_comparison_figure,
    reset_vs_no_reset_figure,
    save_figure,
    weighted_coin_sweep_figure,
)

OUTPUT_DIR = Path(__file__).resolve().parent / "screenshots"


def _summary_text(
    results: dict[str, ExperimentResult],
    no_reset: RepeatMeasurementResult,
    with_reset: RepeatMeasurementResult,
    weighted_coin: ExperimentResult,
    sweep_rows: list[dict[str, float]],
) -> str:
    """Build a plain-text summary of a simulation run."""
    lines = [
        "QUBIT LAB - SAMPLE SIMULATION OUTPUT",
        "=" * 58,
        "Source: Qiskit Aer local ideal simulator (NOT real quantum hardware).",
        f"Default shots per experiment: {DEFAULT_SHOTS:,}",
        "Counts change on every new run because measurement is random.",
        "",
    ]
    for result in results.values():
        lines.extend(
            [
                f"{result.title} ({result.gate_name})",
                "-" * 58,
                f"  Numeric state from Aer : {result.state_label()}",
                f"  Symbolic state         : {result.symbolic_state}",
                f"  P(|0>) from statevector: {result.probabilities['0'] * 100:.1f}%",
                f"  P(|1>) from statevector: {result.probabilities['1'] * 100:.1f}%",
                f"  Measured count for 0   : {result.counts['0']}",
                f"  Measured count for 1   : {result.counts['1']}",
                f"  Total shots            : {result.shots}",
                "",
            ]
        )

    lines.extend(
        [
            "Mini-Project: Reset vs. No-Reset Repeat Measurement",
            "-" * 58,
            f"  No reset (H -> M -> M)                : "
            f"00={no_reset.counts['00']}, 01={no_reset.counts['01']}, "
            f"10={no_reset.counts['10']}, 11={no_reset.counts['11']} "
            f"(mismatches={no_reset.mismatches})",
            f"  With reset + H (H -> M -> rst -> H -> M): "
            f"00={with_reset.counts['00']}, 01={with_reset.counts['01']}, "
            f"10={with_reset.counts['10']}, 11={with_reset.counts['11']} "
            f"(mismatches={with_reset.mismatches})",
            "",
            f"{weighted_coin.title} ({weighted_coin.gate_name})",
            "-" * 58,
            f"  Numeric state from Aer : {weighted_coin.state_label()}",
            f"  Symbolic state         : {weighted_coin.symbolic_state}",
            f"  P(|0>) from statevector: {weighted_coin.probabilities['0'] * 100:.1f}%",
            f"  P(|1>) from statevector: {weighted_coin.probabilities['1'] * 100:.1f}%",
            f"  Measured count for 0   : {weighted_coin.counts['0']}",
            f"  Measured count for 1   : {weighted_coin.counts['1']}",
            f"  Total shots            : {weighted_coin.shots}",
            "",
            "Weighted Coin Angle Sweep (RY(theta) Born Rule Check)",
            "-" * 58,
            "  Angle  | Ideal P(0) | Shot P(0) | Ideal P(1) | Shot P(1)",
        ]
    )
    for row in sweep_rows:
        lines.append(
            f"  {row['angle_deg']:>5.0f}° | "
            f"{row['ideal_p0'] * 100:>9.1f}% | "
            f"{row['measured_p0'] * 100:>8.1f}% | "
            f"{row['ideal_p1'] * 100:>9.1f}% | "
            f"{row['measured_p1'] * 100:>8.1f}%"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    """Run all experiments and save their charts and summary."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = run_all_experiments(DEFAULT_SHOTS)
    no_reset = run_repeat_measurement(DEFAULT_SHOTS)
    with_reset = run_reset_repeat_measurement(DEFAULT_SHOTS)
    weighted_coin = run_weighted_coin(np.pi / 3, DEFAULT_SHOTS)
    sweep_rows = sweep_weighted_coin(shots=DEFAULT_SHOTS)

    histogram_files = {
        "initial": "01_initial_state_histogram.png",
        "x_gate": "02_pauli_x_histogram.png",
        "h_gate": "03_hadamard_histogram.png",
    }
    circuit_files = {
        "initial": "05_circuit_initial.png",
        "x_gate": "06_circuit_pauli_x.png",
        "h_gate": "07_circuit_hadamard.png",
    }

    # Core histograms (measurement counts from 1024 shots).
    for key in EXPERIMENT_KEYS:
        save_figure(histogram_figure(results[key]), OUTPUT_DIR / histogram_files[key])

    # Comparison chart (ideal probabilities before measurement).
    save_figure(
        probability_comparison_figure(results),
        OUTPUT_DIR / "04_probability_comparison.png",
    )

    # Core circuit diagrams drawn by Qiskit.
    for key in EXPERIMENT_KEYS:
        save_figure(circuit_figure(results[key].circuit), OUTPUT_DIR / circuit_files[key])

    # Mini-project 1: Reset vs. No-Reset repeat measurement.
    save_figure(circuit_figure(no_reset.circuit), OUTPUT_DIR / "08_circuit_repeat_no_reset.png")
    save_figure(circuit_figure(with_reset.circuit), OUTPUT_DIR / "09_circuit_reset_repeat.png")
    save_figure(
        reset_vs_no_reset_figure(no_reset, with_reset),
        OUTPUT_DIR / "10_reset_vs_no_reset.png",
    )

    # Mini-project 2: Weighted Coin via RY(theta).
    save_figure(circuit_figure(weighted_coin.circuit), OUTPUT_DIR / "11_circuit_ry_weighted_coin.png")
    save_figure(histogram_figure(weighted_coin), OUTPUT_DIR / "12_weighted_coin_histogram.png")
    save_figure(
        weighted_coin_sweep_figure(sweep_rows),
        OUTPUT_DIR / "13_weighted_coin_sweep.png",
    )

    # Exact numbers from this sample run.
    summary_text = _summary_text(results, no_reset, with_reset, weighted_coin, sweep_rows)
    summary_path = OUTPUT_DIR / "sample_results.txt"
    summary_path.write_text(summary_text, encoding="utf-8")

    # Also print the numbers so the terminal user can see the real output.
    print(summary_text)
    print(f"Saved charts and sample_results.txt in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
