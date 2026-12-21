"""Quantum circuit experiments for the Qubit Lab project.

This file contains the "quantum engine" of the application. It builds real
Qiskit circuits and runs them on the local Qiskit Aer simulator.

Three single-qubit experiments are included:
    1. initial  : prepare |0> and do nothing else
    2. x_gate   : apply the Pauli-X gate to |0>
    3. h_gate   : apply the Hadamard gate to |0>

Every experiment returns two kinds of results:
    * statevector probabilities: the exact ideal probabilities before measurement
    * measurement counts: results from running the circuit for a number of shots

No real quantum hardware is used. All numbers come from the Aer simulator.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# Names used by the application and the comparison page.
EXPERIMENT_KEYS = ("initial", "x_gate", "h_gate")
DEFAULT_SHOTS = 1024

# Human-readable titles for each experiment.
EXPERIMENT_TITLES = {
    "initial": "Initial Qubit |0⟩",
    "x_gate": "Pauli-X Gate",
    "h_gate": "Hadamard Gate",
}

# The symbolic state we expect after each circuit. The numeric statevector is
# always computed by Qiskit Aer; this label is only for clear display.
SYMBOLIC_STATES = {
    "initial": "|0⟩",
    "x_gate": "|1⟩",
    "h_gate": "(|0⟩ + |1⟩) / √2",
}


@dataclass
class ExperimentResult:
    """All results from one quantum experiment.

    Attributes:
        key: Experiment name ("initial", "x_gate" or "h_gate").
        title: Friendly title for the experiment.
        gate_name: Gate used by the circuit, or "No gate" for the initial state.
        shots: Number of times the measured circuit was executed.
        statevector: Complex amplitudes measured from the Aer statevector.
        probabilities: Ideal probabilities for outcomes "0" and "1".
        counts: Simulated measurement counts for outcomes "0" and "1".
        circuit: The measured Qiskit circuit (gate + barrier + measurement).
        symbolic_state: Readable symbolic form of the expected final state.
    """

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
        """Total number of recorded measurement outcomes."""
        return sum(self.counts.values())

    def measured_probabilities(self) -> dict[str, float]:
        """Return the measured percentages as fractions between 0 and 1."""
        total = self.total_counts
        if total == 0:
            return {"0": 0.0, "1": 0.0}
        return {key: self.counts[key] / total for key in ("0", "1")}

    def state_label(self) -> str:
        """Return the numeric state in ket form, for example '1.00|0⟩ + 0.00|1⟩'."""
        return format_statevector(self.statevector)


def _validate_experiment(experiment: str) -> None:
    """Stop with a clear error when an unknown experiment name is requested."""
    if experiment not in EXPERIMENT_KEYS:
        options = ", ".join(EXPERIMENT_KEYS)
        raise ValueError(f"Unknown experiment '{experiment}'. Choose one of: {options}.")


def _validate_shots(shots: int) -> int:
    """Check that the number of shots is a positive whole number."""
    if isinstance(shots, bool) or not isinstance(shots, (int, np.integer)):
        raise ValueError("shots must be a positive whole number.")
    shots = int(shots)
    if shots <= 0:
        raise ValueError("shots must be greater than zero.")
    return shots


def _apply_gate(circuit: QuantumCircuit, experiment: str) -> None:
    """Add the gate for an experiment to a circuit."""
    if experiment == "x_gate":
        circuit.x(0)  # Pauli-X: |0⟩ becomes |1⟩
    elif experiment == "h_gate":
        circuit.h(0)  # Hadamard: |0⟩ becomes (|0⟩ + |1⟩) / √2
    # The "initial" experiment has no gate. The qubit starts in |0⟩.


def build_circuit(experiment: str) -> QuantumCircuit:
    """Build the measured one-qubit circuit for an experiment.

    The circuit has one qubit and one classical bit:
        qubit 0  ---[optional X or H]--- barrier --- measure ---> classical bit 0
    """
    _validate_experiment(experiment)
    circuit = QuantumCircuit(1, 1, name=f"{experiment}_measured")
    _apply_gate(circuit, experiment)
    circuit.barrier()
    circuit.measure(0, 0)
    return circuit


def _build_state_circuit(experiment: str) -> QuantumCircuit:
    """Build a circuit that saves the statevector before any measurement.

    Measurement collapses a superposition, so we read the statevector from a
    separate circuit that has no measurement gate.
    """
    circuit = QuantumCircuit(1, name=f"{experiment}_state")
    _apply_gate(circuit, experiment)
    # Importing AerSimulator adds save_statevector() to QuantumCircuit.
    circuit.save_statevector()
    return circuit


def _get_completed_result(job, description: str):
    """Run an Aer job and raise a clear error if it did not complete."""
    result = job.result()
    if not result.success:
        raise RuntimeError(f"{description} failed with status '{result.status}'.")
    return result


def _statevector_from_aer(experiment: str) -> np.ndarray:
    """Simulate the state-preparation circuit and return its statevector."""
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
    """Run the measured circuit on Aer and return counts for outcomes 0 and 1."""
    simulator = AerSimulator()
    compiled_circuit = transpile(circuit, simulator)
    job = simulator.run(compiled_circuit, shots=shots)

    result = _get_completed_result(job, "Measurement simulation")
    raw_counts = result.get_counts()

    counts = {"0": 0, "1": 0}
    for bitstring, count in raw_counts.items():
        clean_bitstring = bitstring.replace(" ", "")
        outcome = clean_bitstring[-1]  # The only classical bit is the last bit.
        if outcome not in counts:
            raise RuntimeError(f"Unexpected measurement outcome '{bitstring}'.")
        counts[outcome] += int(count)

    if sum(counts.values()) != shots:
        raise RuntimeError("The simulator did not return the requested number of shots.")
    return counts


@dataclass
class RepeatMeasurementResult:
    """Results from measuring the same collapsed qubit a second time.

    The circuit applies H once and then measures the same qubit twice. After
    the first measurement the superposition is gone, so the second measurement
    should always return the same bit. Counts use two-bit strings:
    "00" and "11" are matching pairs, "01" and "10" are mismatches.
    """

    shots: int
    counts: dict[str, int]
    circuit: QuantumCircuit

    @property
    def total_counts(self) -> int:
        """Total number of recorded measurement pairs."""
        return sum(self.counts.values())

    @property
    def mismatches(self) -> int:
        """Number of shots where the second measurement differed from the first."""
        return self.counts["01"] + self.counts["10"]


def build_repeat_measurement_circuit() -> QuantumCircuit:
    """Build a circuit that measures the qubit twice without re-applying H.

    Circuit layout:
        qubit 0  --H-- measure(0, 0) -- measure(0, 1)
    """
    circuit = QuantumCircuit(1, 2, name="h_measure_twice")
    circuit.h(0)
    circuit.barrier()
    circuit.measure(0, 0)  # First measurement collapses the superposition.
    circuit.barrier()
    circuit.measure(0, 1)  # Second measurement reads the collapsed qubit.
    return circuit


def run_repeat_measurement(shots: int = DEFAULT_SHOTS) -> RepeatMeasurementResult:
    """Run the measure-twice circuit on Qiskit Aer and return the pair counts."""
    shots = _validate_shots(shots)
    circuit = build_repeat_measurement_circuit()
    simulator = AerSimulator()
    compiled_circuit = transpile(circuit, simulator)
    job = simulator.run(compiled_circuit, shots=shots)

    result = _get_completed_result(job, "Repeat-measurement simulation")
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
    """Build a circuit that resets and re-applies H between two measurements.

    Circuit layout:
        qubit 0  --H-- measure(0, 0) -- reset(0) -- H -- measure(0, 1)
    """
    circuit = QuantumCircuit(1, 2, name="h_reset_repeat")
    circuit.h(0)
    circuit.barrier()
    circuit.measure(0, 0)  # First measurement collapses the first superposition.
    circuit.barrier()
    circuit.reset(0)       # Reset qubit back to |0⟩.
    circuit.h(0)           # Re-prepare equal superposition before measuring again.
    circuit.barrier()
    circuit.measure(0, 1)  # Second measurement is independent of the first.
    return circuit


def run_reset_repeat_measurement(shots: int = DEFAULT_SHOTS) -> RepeatMeasurementResult:
    """Run the reset + re-apply-H repeat-measurement circuit on Qiskit Aer."""
    shots = _validate_shots(shots)
    circuit = build_reset_repeat_circuit()
    simulator = AerSimulator()
    compiled_circuit = transpile(circuit, simulator)
    job = simulator.run(compiled_circuit, shots=shots)

    result = _get_completed_result(job, "Reset-repeat measurement simulation")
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
    """Build a 1-qubit weighted-coin circuit using an RY(theta) rotation gate.

    Applying RY(theta) to |0⟩ prepares:
        cos(theta / 2)|0⟩ + sin(theta / 2)|1⟩
    so P(|0⟩) = cos²(theta / 2) and P(|1⟩) = sin²(theta / 2).
    """
    circuit = QuantumCircuit(1, 1, name="ry_weighted_coin")
    circuit.ry(float(theta), 0)
    circuit.barrier()
    circuit.measure(0, 0)
    return circuit


def run_weighted_coin(theta: float, shots: int = DEFAULT_SHOTS) -> ExperimentResult:
    """Run the RY(theta) weighted-coin mini-project on Qiskit Aer."""
    shots = _validate_shots(shots)
    theta = float(theta)

    # Statevector before measurement.
    simulator = AerSimulator(method="statevector")
    state_circuit = QuantumCircuit(1, name="ry_weighted_coin_state")
    state_circuit.ry(theta, 0)
    state_circuit.save_statevector()
    compiled_state = transpile(state_circuit, simulator)
    state_result = _get_completed_result(
        simulator.run(compiled_state, shots=1),
        "Weighted-coin statevector simulation",
    )
    statevector = np.asarray(state_result.data(0)["statevector"], dtype=complex)
    probabilities_array = np.abs(statevector) ** 2
    probabilities_array = probabilities_array / probabilities_array.sum()

    # Measured circuit counts.
    circuit = build_weighted_coin_circuit(theta)
    counts = _counts_from_aer(circuit, shots)

    angle_deg = np.degrees(theta)
    return ExperimentResult(
        key="ry_gate",
        title=f"Weighted Coin · RY({angle_deg:.0f}°)",
        gate_name=f"RY({theta:.2f} rad / {angle_deg:.0f}°)",
        shots=shots,
        statevector=statevector,
        probabilities={
            "0": float(probabilities_array[0]),
            "1": float(probabilities_array[1]),
        },
        counts=counts,
        circuit=circuit,
        symbolic_state=f"cos({angle_deg / 2:.0f}°)|0⟩ + sin({angle_deg / 2:.0f}°)|1⟩",
    )


def sweep_weighted_coin(
    angles_deg: list[float] | tuple[float, ...] = (0, 30, 60, 90, 120, 150, 180),
    shots: int = DEFAULT_SHOTS,
) -> list[dict[str, float]]:
    """Compare ideal RY(theta) squared amplitudes against measured shot frequencies."""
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
    """Turn a one-qubit statevector into a simple readable expression.

    Example: [0.707+0j, 0.707+0j] becomes "0.71|0⟩ + 0.71|1⟩".
    """
    terms: list[str] = []
    for index, amplitude in enumerate(statevector):
        amplitude = complex(amplitude)
        if abs(amplitude) < 1e-9:  # Skip near-zero terms.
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
    """Run one experiment on Qiskit Aer and return a complete result object.

    Args:
        experiment: One of "initial", "x_gate" or "h_gate".
        shots: Number of measurement shots. Must be a positive whole number.

    Returns:
        An ExperimentResult with the statevector, probabilities and shot counts.

    Raises:
        ValueError: For an unknown experiment name or an invalid shot count.
        RuntimeError: If the Aer simulator does not complete successfully.
    """
    _validate_experiment(experiment)
    shots = _validate_shots(shots)

    # 1. Get the quantum state before measurement from the statevector circuit.
    statevector = _statevector_from_aer(experiment)

    # 2. Born rule: probability of an outcome is the squared amplitude.
    probabilities_array = np.abs(statevector) ** 2
    probabilities_array = probabilities_array / probabilities_array.sum()

    # 3. Build and run the measured circuit to collect shot counts.
    circuit = build_circuit(experiment)
    counts = _counts_from_aer(circuit, shots)

    gate_name = {
        "initial": "No gate",
        "x_gate": "Pauli-X (X)",
        "h_gate": "Hadamard (H)",
    }[experiment]

    return ExperimentResult(
        key=experiment,
        title=EXPERIMENT_TITLES[experiment],
        gate_name=gate_name,
        shots=shots,
        statevector=statevector,
        probabilities={
            "0": float(probabilities_array[0]),
            "1": float(probabilities_array[1]),
        },
        counts=counts,
        circuit=circuit,
        symbolic_state=SYMBOLIC_STATES[experiment],
    )


def run_all_experiments(shots: int = DEFAULT_SHOTS) -> dict[str, ExperimentResult]:
    """Run all three experiments and return them in a dictionary keyed by name."""
    return {key: run_experiment(key, shots) for key in EXPERIMENT_KEYS}


def _print_result(result: ExperimentResult) -> None:
    """Print a result in a simple format for terminal use."""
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
    """Run all experiments and print their results in the terminal."""
    # Make Unicode ket symbols safe on Windows terminals with older encodings.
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
    print(f"Shots                   : {repeat.shots}")
    print(f"Measured 00             : {repeat.counts['00']}")
    print(f"Measured 11             : {repeat.counts['11']}")
    print(f"Mismatched shots (01/10): {repeat.mismatches}")
    print("Simulator               : Qiskit Aer (local ideal simulator)")
    print()

    reset_repeat = run_reset_repeat_measurement(DEFAULT_SHOTS)
    print("=" * 64)
    print("Measure twice WITH reset + re-applying H")
    print("=" * 64)
    print(reset_repeat.circuit.draw(output="text"))
    print(f"Shots                   : {reset_repeat.shots}")
    print(f"Measured 00 / 01 / 10 / 11 : "
          f"{reset_repeat.counts['00']} / {reset_repeat.counts['01']} / "
          f"{reset_repeat.counts['10']} / {reset_repeat.counts['11']}")
    print(f"Mismatched shots (01/10): {reset_repeat.mismatches}")
    print("Simulator               : Qiskit Aer (local ideal simulator)")
    print()

    weighted = run_weighted_coin(np.pi / 3, DEFAULT_SHOTS)
    _print_result(weighted)


if __name__ == "__main__":
    main()
