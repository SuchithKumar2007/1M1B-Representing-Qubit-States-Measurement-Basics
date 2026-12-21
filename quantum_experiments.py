"""Quantum circuit experiments for the Qubit Lab project.

Builds real Qiskit circuits and runs them on the local Qiskit Aer simulator:
    1. initial       : prepare |0> and do nothing else
    2. x_gate        : apply Pauli-X gate to |0>
    3. h_gate        : apply Hadamard gate to |0>
    4. repeat        : H -> measure -> measure (collapse demo)
    5. reset_repeat  : H -> measure -> reset -> H -> measure (Mini-Project 1)
    6. weighted_coin : RY(theta) rotation & angle sweep (Mini-Project 2)
"""

from __future__ import annotations

import sys
from dataclasses import dataclass

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

EXPERIMENT_KEYS = ("initial", "x_gate", "h_gate")
DEFAULT_SHOTS = 1024

EXPERIMENT_TITLES = {
    "initial": "Initial Qubit |0⟩",
    "x_gate": "Pauli-X Gate",
    "h_gate": "Hadamard Gate",
}

SYMBOLIC_STATES = {
    "initial": "|0⟩",
    "x_gate": "|1⟩",
    "h_gate": "(|0⟩ + |1⟩) / √2",
}


@dataclass
class ExperimentResult:
    key: str
    title: str
    gate_name: str
    shots: int
    statevector: np.ndarray
    probabilities: dict[str, float]
    counts: dict[str, int]
    circuit: QuantumCircuit
    symbolic_state: str

    @property
    def total_counts(self) -> int:
        return sum(self.counts.values())

    def measured_probabilities(self) -> dict[str, float]:
        total = self.total_counts
        if total == 0:
            return {"0": 0.0, "1": 0.0}
        return {key: self.counts[key] / total for key in ("0", "1")}

    def state_label(self) -> str:
        return format_statevector(self.statevector)


def _validate_experiment(experiment: str) -> None:
    if experiment not in EXPERIMENT_KEYS:
        options = ", ".join(EXPERIMENT_KEYS)
        raise ValueError(f"Unknown experiment '{experiment}'. Choose one of: {options}.")


def _validate_shots(shots: int) -> int:
    if isinstance(shots, bool) or not isinstance(shots, (int, np.integer)):
        raise ValueError("shots must be a positive whole number.")
    shots = int(shots)
    if shots <= 0:
        raise ValueError("shots must be greater than zero.")
    return shots


def _apply_gate(circuit: QuantumCircuit, experiment: str) -> None:
    if experiment == "x_gate":
        circuit.x(0)
    elif experiment == "h_gate":
        circuit.h(0)


def build_circuit(experiment: str) -> QuantumCircuit:
    _validate_experiment(experiment)
    circuit = QuantumCircuit(1, 1, name=f"{experiment}_measured")
    _apply_gate(circuit, experiment)
    circuit.barrier()
    circuit.measure(0, 0)
    return circuit


def _build_state_circuit(experiment: str) -> QuantumCircuit:
    circuit = QuantumCircuit(1, name=f"{experiment}_state")
    _apply_gate(circuit, experiment)
    circuit.save_statevector()
    return circuit


def _get_completed_result(job, description: str):
    result = job.result()
    if not result.success:
        raise RuntimeError(f"{description} failed with status '{result.status}'.")
    return result


def _statevector_from_aer(experiment: str) -> np.ndarray:
    simulator = AerSimulator(method="statevector")
    state_circuit = _build_state_circuit(experiment)
    compiled_circuit = transpile(state_circuit, simulator)
    job = simulator.run(compiled_circuit, shots=1)
    result = _get_completed_result(job, "Statevector simulation")
    statevector = np.asarray(result.data(0)["statevector"], dtype=complex)
    if statevector.shape != (2,):
        raise RuntimeError(f"Expected a 2-entry statevector, got shape {statevector.shape}.")
    return statevector


def _counts_from_aer(circuit: QuantumCircuit, shots: int) -> dict[str, int]:
    simulator = AerSimulator()
    compiled_circuit = transpile(circuit, simulator)
    job = simulator.run(compiled_circuit, shots=shots)
    result = _get_completed_result(job, "Measurement simulation")
    raw_counts = result.get_counts()
    counts = {"0": 0, "1": 0}
    for bitstring, count in raw_counts.items():
        clean_bitstring = bitstring.replace(" ", "")
        outcome = clean_bitstring[-1]
        if outcome not in counts:
            raise RuntimeError(f"Unexpected measurement outcome '{bitstring}'.")
        counts[outcome] += int(count)
    if sum(counts.values()) != shots:
        raise RuntimeError("The simulator did not return the requested number of shots.")
    return counts


@dataclass
class RepeatMeasurementResult:
    shots: int
    counts: dict[str, int]
    circuit: QuantumCircuit

    @property
    def total_counts(self) -> int:
        return sum(self.counts.values())

    @property
    def mismatches(self) -> int:
        return self.counts["01"] + self.counts["10"]


def build_repeat_measurement_circuit() -> QuantumCircuit:
    circuit = QuantumCircuit(1, 2, name="h_measure_twice")
    circuit.h(0)
    circuit.barrier()
    circuit.measure(0, 0)
    circuit.barrier()
    circuit.measure(0, 1)
    return circuit


def run_repeat_measurement(shots: int = DEFAULT_SHOTS) -> RepeatMeasurementResult:
    shots = _validate_shots(shots)
    circuit = build_repeat_measurement_circuit()
    simulator = AerSimulator()
    result = _get_completed_result(
        simulator.run(transpile(circuit, simulator), shots=shots),
        "Repeat-measurement simulation",
    )
    raw_counts = result.get_counts()
    counts = {"00": 0, "11": 0, "01": 0, "10": 0}
    for bitstring, count in raw_counts.items():
        pair = bitstring.replace(" ", "")[-2:]
        if pair not in counts:
            raise RuntimeError(f"Unexpected measurement pair '{bitstring}'.")
        counts[pair] += int(count)
    if sum(counts.values()) != shots:
        raise RuntimeError("The simulator did not return the requested number of shots.")
    return RepeatMeasurementResult(shots=shots, counts=counts, circuit=circuit)


def build_reset_repeat_circuit() -> QuantumCircuit:
    circuit = QuantumCircuit(1, 2, name="h_reset_repeat")
    circuit.h(0)
    circuit.barrier()
    circuit.measure(0, 0)
    circuit.barrier()
    circuit.reset(0)
    circuit.h(0)
    circuit.barrier()
    circuit.measure(0, 1)
    return circuit


def run_reset_repeat_measurement(shots: int = DEFAULT_SHOTS) -> RepeatMeasurementResult:
    shots = _validate_shots(shots)
    circuit = build_reset_repeat_circuit()
    simulator = AerSimulator()
    result = _get_completed_result(
        simulator.run(transpile(circuit, simulator), shots=shots),
        "Reset-repeat measurement simulation",
    )
    raw_counts = result.get_counts()
    counts = {"00": 0, "11": 0, "01": 0, "10": 0}
    for bitstring, count in raw_counts.items():
        pair = bitstring.replace(" ", "")[-2:]
        if pair not in counts:
            raise RuntimeError(f"Unexpected measurement pair '{bitstring}'.")
        counts[pair] += int(count)
    if sum(counts.values()) != shots:
        raise RuntimeError("The simulator did not return the requested number of shots.")
    return RepeatMeasurementResult(shots=shots, counts=counts, circuit=circuit)


def build_weighted_coin_circuit(theta: float) -> QuantumCircuit:
    circuit = QuantumCircuit(1, 1, name="ry_weighted_coin")
    circuit.ry(float(theta), 0)
    circuit.barrier()
    circuit.measure(0, 0)
    return circuit


def run_weighted_coin(theta: float, shots: int = DEFAULT_SHOTS) -> ExperimentResult:
    shots = _validate_shots(shots)
    theta = float(theta)
    simulator = AerSimulator(method="statevector")
    state_circuit = QuantumCircuit(1, name="ry_weighted_coin_state")
    state_circuit.ry(theta, 0)
    state_circuit.save_statevector()
    state_result = _get_completed_result(
        simulator.run(transpile(state_circuit, simulator), shots=1),
        "Weighted-coin statevector simulation",
    )
    statevector = np.asarray(state_result.data(0)["statevector"], dtype=complex)
    probabilities_array = np.abs(statevector) ** 2
    probabilities_array = probabilities_array / probabilities_array.sum()
    circuit = build_weighted_coin_circuit(theta)
    counts = _counts_from_aer(circuit, shots)
    angle_deg = np.degrees(theta)
    return ExperimentResult(
        key="ry_gate",
        title=f"Weighted Coin · RY({angle_deg:.0f}°)",
        gate_name=f"RY({theta:.2f} rad / {angle_deg:.0f}°)",
        shots=shots,
        statevector=statevector,
        probabilities={"0": float(probabilities_array[0]), "1": float(probabilities_array[1])},
        counts=counts,
        circuit=circuit,
        symbolic_state=f"cos({angle_deg / 2:.0f}°)|0⟩ + sin({angle_deg / 2:.0f}°)|1⟩",
    )


def sweep_weighted_coin(
    angles_deg: list[float] | tuple[float, ...] = (0, 30, 60, 90, 120, 150, 180),
    shots: int = DEFAULT_SHOTS,
) -> list[dict[str, float]]:
    rows: list[dict[str, float]] = []
    for deg in angles_deg:
        theta = float(np.radians(deg))
        res = run_weighted_coin(theta, shots=shots)
        measured = res.measured_probabilities()
        rows.append(
            {
                "angle_deg": float(deg),
                "theta_rad": theta,
                "ideal_p0": res.probabilities["0"],
                "ideal_p1": res.probabilities["1"],
                "measured_p0": measured["0"],
                "measured_p1": measured["1"],
                "counts_0": float(res.counts["0"]),
                "counts_1": float(res.counts["1"]),
            }
        )
    return rows


def format_statevector(statevector: np.ndarray) -> str:
    terms: list[str] = []
    for index, amplitude in enumerate(statevector):
        amplitude = complex(amplitude)
        if abs(amplitude) < 1e-9:
            continue
        if abs(amplitude.imag) < 1e-9:
            text = f"{amplitude.real:.2f}"
        else:
            text = f"({amplitude.real:.2f}{amplitude.imag:+.2f}j)"
        terms.append(f"{text}|{index}⟩")
    if not terms:
        return "0.00|0⟩ + 0.00|1⟩"
    return " + ".join(terms).replace("+ -", "- ")


def run_experiment(experiment: str, shots: int = DEFAULT_SHOTS) -> ExperimentResult:
    _validate_experiment(experiment)
    shots = _validate_shots(shots)
    statevector = _statevector_from_aer(experiment)
    probabilities_array = np.abs(statevector) ** 2
    probabilities_array = probabilities_array / probabilities_array.sum()
    circuit = build_circuit(experiment)
    counts = _counts_from_aer(circuit, shots)
    gate_name = {"initial": "No gate", "x_gate": "Pauli-X (X)", "h_gate": "Hadamard (H)"}[experiment]
    return ExperimentResult(
        key=experiment,
        title=EXPERIMENT_TITLES[experiment],
        gate_name=gate_name,
        shots=shots,
        statevector=statevector,
        probabilities={"0": float(probabilities_array[0]), "1": float(probabilities_array[1])},
        counts=counts,
        circuit=circuit,
        symbolic_state=SYMBOLIC_STATES[experiment],
    )


def run_all_experiments(shots: int = DEFAULT_SHOTS) -> dict[str, ExperimentResult]:
    return {key: run_experiment(key, shots) for key in EXPERIMENT_KEYS}


def _print_result(result: ExperimentResult) -> None:
    line = "=" * 64
    print(line)
    print(f"{result.title}  ({result.gate_name})")
    print(line)
    print(result.circuit.draw(output="text"))
    print(f"State from Aer          : {result.state_label()}")
    print(f"Symbolic state          : {result.symbolic_state}")
    print(f"P(|0⟩) from statevector : {result.probabilities['0'] * 100:.1f}%")
    print(f"P(|1⟩) from statevector : {result.probabilities['1'] * 100:.1f}%")
    print(f"Shots                   : {result.shots}")
    print(f"Counts for 0            : {result.counts['0']}")
    print(f"Counts for 1            : {result.counts['1']}")
    print("Simulator               : Qiskit Aer (local ideal simulator)")
    print()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    results = run_all_experiments(DEFAULT_SHOTS)
    print("\nQUBIT LAB - REAL QISKIT AER SIMULATION RESULTS")
    print("These are simulated results, not results from real quantum hardware.\n")
    for result in results.values():
        _print_result(result)
    repeat = run_repeat_measurement(DEFAULT_SHOTS)
    print("=" * 64)
    print("Measure twice without re-preparing  (H, measure, measure)")
    print("=" * 64)
    print(repeat.circuit.draw(output="text"))
    print(f"Measured 00={repeat.counts['00']} 11={repeat.counts['11']} mismatches={repeat.mismatches}")
    reset_repeat = run_reset_repeat_measurement(DEFAULT_SHOTS)
    print("=" * 64)
    print("Measure twice WITH reset + re-applying H")
    print("=" * 64)
    print(reset_repeat.circuit.draw(output="text"))
    print(
        f"Measured 00={reset_repeat.counts['00']} 01={reset_repeat.counts['01']} "
        f"10={reset_repeat.counts['10']} 11={reset_repeat.counts['11']} mismatches={reset_repeat.mismatches}"
    )
    _print_result(run_weighted_coin(np.pi / 3, DEFAULT_SHOTS))


if __name__ == "__main__":
    main()
