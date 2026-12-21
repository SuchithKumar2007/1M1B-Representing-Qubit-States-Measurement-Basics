# Internship Project Report

## Representing Qubit States and Measurement Basics

| Item | Details |
|------|---------|
| **Project title** | Representing Qubit States and Measurement Basics |
| **Project level** | Beginner |
| **Domain** | Quantum Computing |
| **Technologies** | Python 3.10+, Qiskit, Qiskit Aer, NumPy, Matplotlib, Streamlit |
| **Application type** | Interactive web application with a dark dashboard interface |
| **Simulation source** | Local Qiskit Aer simulator only. No real quantum hardware is used. |
| **Internship** | Quantum Computing Virtual Internship |

---

## Abstract

Quantum computers store information in qubits. A qubit can be in state `|0⟩`, state `|1⟩`, or a superposition of both. This project builds an interactive beginner-level application that shows these ideas with real Qiskit circuits and the Qiskit Aer simulator. The app runs three one-qubit experiments: an initial `|0⟩` state, a Pauli-X bit flip, and a Hadamard gate that creates an equal superposition. It also provides a measurement lab and a comparison page.

The application shows the quantum state before measurement, the ideal probabilities from the Born rule, and measured counts from 1,024 shots. It draws the Qiskit circuit, a measurement histogram, and comparison charts, and explains every experiment with five simple questions. All numbers come from the local simulator. The project does not use paid services or real quantum hardware.

---

## 1. Project Introduction

A classical bit is always 0 or 1. A qubit behaves differently. It can hold a blend of 0 and 1, called a **superposition**, until it is measured. Quantum gates change the qubit state. Measurement gives one classical result and removes the superposition.

These ideas are easy to state but hard to picture at first. A beginner often asks:

- If a qubit is in a superposition, why does measurement return only 0 or 1?
- How can applying a gate to `|0⟩` give a 50% chance of each outcome?
- Why do the measured counts change each time the program runs?
- Where does the 50% probability come from?

This project answers these questions with a small, hands-on lab. The user runs one qubit through three simple circuits and watches the state, probabilities and measured counts. The interface uses a dark navy theme with cyan, electric blue and violet highlights so that the results are easy to see and the learning flow is clear.

---

## 2. Problem Statement

Quantum computing has a steep learning curve. Textbooks use vectors, matrices and probability rules, while real quantum hardware is not freely available to every beginner. A student needs a safe, simple and free way to see how qubit states, gates, superposition and measurement work together.

The problem this project addresses is:

> How can a beginner-level, free and interactive application show the difference between a definite qubit state (`|0⟩` or `|1⟩`) and a superposition, using real quantum circuits and real simulator results instead of pre-written or fake numbers?

The project solves this problem with a guided dashboard that uses Qiskit circuits and Qiskit Aer simulation, shows statevector probabilities and shot counts, draws circuit diagrams, and explains each step in simple English.

---

## 3. Project Overview

### 3.1 Objectives

1. Create a single qubit in the initial state `|0⟩` and show its state and measurement probability.
2. Apply the Pauli-X gate and show the change from `|0⟩` to `|1⟩`.
3. Apply the Hadamard gate and show an equal superposition.
4. Run measurement shots and show counts for 0 and 1 in a histogram.
5. Explain that measurement collapses a superposition into one classical outcome.
6. Compare the three experiments with cards, a chart and a table.
7. Use a clear, modern, dark interface that works on desktop and smaller screens.
8. Use only free and open-source software and verify that the app runs correctly on Windows.

### 3.2 Main Features

| Page | Feature | What it shows |
|------|---------|---------------|
| Overview | Learning path | Project summary, three experiment cards and four key ideas |
| 01 · Initial Qubit | Initial state | Statevector `1.00|0⟩`, `P(|0⟩) = 100%`, `P(|1⟩) = 0%`, counts and histogram |
| 02 · Pauli-X Gate | Bit flip | Statevector `1.00|1⟩`, `P(|0⟩) = 0%`, `P(|1⟩) = 100%`, counts and histogram |
| 03 · Hadamard Gate | Superposition | Statevector `0.71|0⟩ + 0.71|1⟩`, 50% / 50% ideal probabilities |
| 04 · Measurement Lab | Measurement and collapse | Before/after collapse cards, H + measurement circuit, counts and histogram, plus a **measure twice without re-preparing** test |
| 05 · Compare Results | Comparison | Summary cards with probability bars, comparison chart, results table, key idea and circuits |

Each experiment page contains:

- A blue **Run** button that executes the circuit again on Qiskit Aer.
- Result cards for the state, ideal probabilities and measured counts.
- A flow strip that shows the state change.
- A Qiskit circuit diagram.
- A measurement histogram with counts and percentages.
- Five beginner explanation cards: what is a qubit, what gate is used, what the gate does, what output is expected, and what the result means.

The sidebar lets the user pick 128, 256, 512, 1024, 2048 or 4096 shots. The default is 1,024. The sidebar also explains that the app uses a simulator only.

### 3.3 User Interface Design

- **Background:** black and dark navy with soft radial cyan, blue and violet glows.
- **Highlights:** electric blue, cyan and violet for headings, buttons, charts and badges.
- **Layout:** fixed sidebar navigation and a wide dashboard content area built with Streamlit columns and CSS grids.
- **Cards:** rounded dark cards with thin cyan borders, soft shadows and accent lines.
- **Charts:** Matplotlib histograms and a grouped bar chart drawn in the same dark style.
- **Circuits:** Qiskit's Matplotlib circuit drawer uses cyan, violet and indigo gates on a dark background.
- **Responsive design:** columns and card grids stack on narrow screens. Long button labels wrap on small widths. The sidebar collapses automatically on phone-sized screens.

---

## 4. Quantum Computing Concepts Used

### 4.1 Qubit and Dirac Notation

A classical bit has one value: 0 or 1. A qubit has a state that can be written as:

```text
|ψ⟩ = α|0⟩ + β|1⟩
```

Here `α` and `β` are complex numbers called **amplitudes**. `|0⟩` and `|1⟩` are the two basis states that we can read out in a measurement. The notation `|...⟩` is called Dirac or ket notation.

### 4.2 Statevector and Normalization

For one qubit, Qiskit stores the state as a column vector with two entries:

```text
|ψ⟩ = [ α ]      where α is the amplitude of |0⟩
      [ β ]            β is the amplitude of |1⟩
```

The probabilities must add up to 1, so the amplitudes follow the normalization rule:

```text
|α|² + |β|² = 1
```

In this project, Qiskit Aer returns the statevector of an unmeasured circuit. The app prints its numeric form, for example `1.00|0⟩`, `1.00|1⟩` or `0.71|0⟩ + 0.71|1⟩`.

### 4.3 Born Rule

The probability of an outcome is the squared size of its amplitude:

```text
P(0) = |α|²          P(1) = |β|²
```

For the Hadamard state, `α = β = 1/√2 ≈ 0.707`. Squaring 0.707 gives about 0.5, which is 50%. These are the **ideal probabilities before measurement** shown in the result cards and comparison chart.

### 4.4 Pauli-X Gate

The Pauli-X gate is the quantum NOT gate. Its matrix is:

```text
X = [ 0  1 ]
    [ 1  0 ]
```

It swaps the two basis states:

```text
X|0⟩ = |1⟩          X|1⟩ = |0⟩
```

In the app, the Pauli-X experiment takes `|0⟩` to `|1⟩`. Measurement then returns 1 in every shot.

### 4.5 Hadamard Gate and Superposition

The Hadamard gate is:

```text
H = (1/√2) [ 1   1 ]
           [ 1  -1 ]
```

When H acts on `|0⟩`:

```text
H|0⟩ = (|0⟩ + |1⟩) / √2
```

The qubit is now in an **equal superposition**. Both outcomes have amplitude `1/√2` and probability 1/2. Before measurement, the qubit is not "secretly 0" or "secretly 1". The superposition is a different quantum state.

### 4.6 Quantum Measurement and Collapse

A measurement in the computational basis asks one question: is the qubit in `|0⟩` or `|1⟩`? The answer is one classical bit. For the state `(|0⟩ + |1⟩)/√2`:

- A single shot gives 0 with probability 50% and 1 with probability 50%.
- After that shot, the superposition has collapsed to the observed state.
- A second measurement of the same collapsed qubit would repeat the same result unless we prepare the state again.

In the circuit, every shot prepares the state again, applies the gate again, and then measures. That is why the counts over many shots follow the 50/50 probability.

The **Measurement Lab** page tests this directly. A second circuit applies H once and then measures the same qubit twice (`measure(0, 0)` then `measure(0, 1)`). Aer returns only the pairs `00` and `11`, with 0 mismatched shots (`01` or `10`), because the second measurement reads the already-collapsed qubit. The 50/50 split across pairs still matches the H probabilities, because each shot starts from a new superposition.

### 4.7 Shots and Random Sampling

Real and simulated quantum measurements are probabilistic. If we run the circuit once, we get only one bit. To see the probability pattern, we repeat the circuit many times. Each repetition is a **shot**.

With 1,024 shots and a 50% probability, the expected count for each outcome is:

```text
Expected count = 1024 × 0.5 = 512
```

The standard deviation for fair coin-like sampling is `√(n × p × (1 − p)) = √(1024 × 0.25) = 16`. Differences of about 10 to 30 counts from 512 are normal. More shots give a more stable percentage. This project uses Qiskit Aer's random sampling for each shot, so the counts change on every run.

### 4.8 Quantum Circuit Model

A circuit has wires for qubits and double wires for classical bits. The three measured circuits in this project contain:

1. One qubit initialized to `|0⟩`.
2. An optional gate: none, `X` or `H`.
3. A barrier, used only as a visual separator.
4. A measurement symbol that copies the qubit result into one classical bit.

The statevector is read from a separate circuit without measurement, because measurement would collapse the state and remove the superposition.

---

## 5. Tools and Technologies

| Tool / Library | Version tested | Role in the project |
|----------------|----------------|---------------------|
| Python | 3.13.14 (64-bit) | Programming language. The project requires Python 3.10 or newer. |
| Qiskit | 2.6.3 | Creates real quantum circuits, applies gates, adds measurements, transpiles circuits and draws circuit diagrams. |
| Qiskit Aer | 0.18.4 | Local ideal simulator. Produces statevectors with `save_statevector()` and measurement counts with repeated shots. |
| NumPy | 2.5.5 | Stores the statevector and calculates `|amplitude|²`. Also helps with chart positions. |
| Matplotlib | 3.11.2 | Draws histograms and the probability comparison chart. The `Agg` backend is used so the app works without a display. |
| Streamlit | 1.68.0 | Builds the interactive web interface, sidebar navigation, buttons, slider, images, session state and themed dashboard. |
| pylatexenc | 2.11 | Helper required by Qiskit's Matplotlib circuit drawer for clean gate labels. |
| HTML and CSS | — | Custom Streamlit styling for the dark futuristic design and responsive cards. |
| VS Code and browser | — | Used to edit, run and test the application on Windows. |

All libraries are free and open source. No paid API, cloud quantum service or real quantum hardware is used.

**Simulator note:** Qiskit Aer is a classical program that simulates quantum circuits on a normal computer. It follows quantum rules and produces real simulated results, but it is not a quantum computer. The app labels every result as simulated.

---

## 6. Methodology

The project was built in these stages:

1. **Requirement analysis:** List the three core experiments, the measurement feature, the comparison page, the educational explanations and the technical constraints.
2. **Learning-flow design:** Organize the app as Overview → Initial Qubit → Pauli-X → Hadamard → Measurement Lab → Compare Results.
3. **Quantum engine:** Build `quantum_experiments.py` to construct Qiskit circuits and run them on Qiskit Aer. Keep simulation logic separate from interface code.
4. **Visual layer:** Build `quantum_visuals.py` to turn results into dark-themed Matplotlib charts and Qiskit circuit diagrams.
5. **Application interface:** Build `app.py` with sidebar navigation, experiment cards, run buttons, shot slider, result cards, charts, circuit panels and lesson cards. Add custom CSS for the dark futuristic look.
6. **Installation:** Create a Python virtual environment and install the libraries from `requirements.txt`.
7. **Testing and fixes:** Run the engine from the terminal, generate all charts, run a headless Streamlit check across every page and button, and test the running app in a browser at desktop, tablet and phone widths. Fix the issues found.
8. **Documentation:** Save screenshots and sample outputs, then write this report and the README.

### Data flow

```text
Experiment name + shots
        │
        ▼
build circuit with Qiskit  ──►  measured circuit  ──►  AerSimulator.run(shots)  ──►  counts for 0 and 1
        │
        └──►  unmeasured circuit with save_statevector()  ──►  AerSimulator(method="statevector")  ──►  statevector
                                                                                                   │
                                                                                                   ▼
                                                                                  P(0) = |α|², P(1) = |β|²
        │
        ▼
ExperimentResult  ──►  Streamlit cards, histograms, comparison chart, circuit diagrams and lesson text
```

The rule followed throughout development was: **no hard-coded measurement results**. Probabilities and counts are always calculated from a new or stored Qiskit Aer run.

---

## 7. Source Code Explanation

### 7.1 `quantum_experiments.py` — Quantum Engine

This file contains all quantum circuit logic. Its main parts are:

| Function / class | Purpose |
|------------------|---------|
| `EXPERIMENT_KEYS` | Lists the experiments: `"initial"`, `"x_gate"` and `"h_gate"`. |
| `ExperimentResult` | Dataclass that stores the experiment key, title, gate name, shots, statevector, probabilities, counts, circuit and symbolic state. |
| `_validate_experiment()` and `_validate_shots()` | Stop with a clear error for an unknown experiment or an invalid shot count. |
| `_apply_gate()` | Adds the X or H gate. The initial experiment adds no gate. |
| `build_circuit()` | Builds a circuit with one qubit and one classical bit, applies the gate, adds a barrier and measures the qubit. |
| `_build_state_circuit()` | Builds a separate unmeasured circuit and calls `save_statevector()`. |
| `_statevector_from_aer()` | Transpiles and runs the state circuit on `AerSimulator(method="statevector")`, then returns the two amplitudes. |
| `_counts_from_aer()` | Runs the measured circuit on `AerSimulator()` for the chosen number of shots and returns counts for outcomes 0 and 1. |
| `format_statevector()` | Converts amplitudes into a readable expression such as `0.71|0⟩ + 0.71|1⟩`. |
| `run_experiment()` | Joins all steps: validate, get statevector, apply the Born rule, run measured circuit, and return an `ExperimentResult`. |
| `RepeatMeasurementResult` | Dataclass for the measure-twice test: shots, pair counts (`00`, `11`, `01`, `10`) and the circuit. Also gives `mismatches`. |
| `build_repeat_measurement_circuit()` | Builds a one-qubit, two-classical-bit circuit: `H`, barrier, `measure(0, 0)`, barrier, `measure(0, 1)`. |
| `run_repeat_measurement()` | Runs that circuit on `AerSimulator()` for the chosen shots and returns the pair counts. |
| `run_all_experiments()` | Runs all three experiments and returns a dictionary. |
| `main()` | Command-line mode: runs all experiments and prints circuits, states, probabilities and counts. |

A simplified view of the core logic:

```python
# 1. State before measurement (no measurement gate in this circuit)
statevector = aer_statevector_simulation(experiment)

# 2. Ideal probabilities from the Born rule
probabilities = abs(statevector) ** 2
probabilities = probabilities / probabilities.sum()

# 3. Measured counts from repeated shots
circuit = build_circuit(experiment)          # gate + barrier + measure(0, 0)
counts = aer_measurement_simulation(circuit, shots)
```

The statevector circuit and measured circuit are deliberately separate. `save_statevector()` records the quantum state before measurement, while the measured circuit provides the classical counts. This keeps the superposition intact for probability calculations.

The module also checks that the statevector has two entries and that the counts add up to the requested number of shots. If Aer does not complete successfully, a `RuntimeError` is raised with a clear message.

### 7.2 `quantum_visuals.py` — Charts and Circuit Diagrams

This file handles all drawing:

| Function | Purpose |
|----------|---------|
| `histogram_figure(result)` | Draws two bars for outcomes 0 and 1. Labels show the count and measured percentage. Cyan is used for 0 and violet for 1. |
| `probability_comparison_figure(results)` | Draws grouped bars for `P(|0⟩)` and `P(|1⟩)` across the three experiments, with a dashed 50% line. |
| `circuit_figure(circuit)` | Uses Qiskit's Matplotlib circuit drawer with a custom dark style. Gate colours are set with Qiskit's `displaycolor` option. |
| `figure_to_png(fig)` | Converts a figure to PNG bytes for Streamlit and closes the figure. |
| `save_figure(fig, path)` | Saves a figure to the `screenshots` folder for reports and documentation. |

Matplotlib uses the `Agg` backend, which is safe on a computer without a display and inside the Streamlit server. The code closes every figure after use to avoid memory build-up. Chart axes remove unnecessary borders, use faint horizontal grid lines and place readable value labels above every bar.

### 7.3 `app.py` — Interactive Application

`app.py` is the main Streamlit program. Its structure is:

1. **Dependency guard:** Imports from `quantum_experiments` and `quantum_visuals` inside a `try/except ImportError`. If a library is missing, the app shows a setup page with the install commands instead of crashing.
2. **Page setup:** `st.set_page_config()` sets the title, icon, wide layout and expanded sidebar.
3. **Content metadata:** `EXPERIMENT_META` stores titles, intros, gate descriptions, accent colours and expected values. `LESSONS` stores five explanation cards for each experiment.
4. **Custom CSS:** A long style block defines the dark background, sidebar radio styling, gradient buttons, cards, panels, flow strips, probability bars, comparison table, callouts, lesson cards and responsive breakpoints.
5. **Result handling:** `stored_results()` keeps results in `st.session_state`. `get_result_or_run()` returns a stored result, or runs the circuit on Qiskit Aer when the result is missing or when a Run button is clicked.
6. **Experiment pages:** `render_experiment_page()` renders the header, Run button, result cards, flow strip, circuit panel, histogram panel and lesson cards.
7. **Measurement page:** `render_measurement_page()` uses the Hadamard result, adds before/after collapse cards, and updates the same H result when the user runs it again. Below the histogram, `render_repeat_measurement_section()` shows the **Measure the same qubit twice** button, the circuit diagram, the `00` and `11` counts and the mismatch count. This result has its own session-state key, `repeat_result`.
8. **Comparison page:** `render_compare_page()` has a **Run all 3 experiments** button, three summary cards with probability bars, the comparison chart, the results table, a key-idea callout and an expander with all three circuit diagrams.
9. **Sidebar:** `sidebar()` draws the brand header, radio navigation, shot slider, shot hint, simulator-only note and footer.

Results are stored in session state so that simply moving between pages does not re-run the circuits or change the Hadamard counts. A new simulation happens only when a Run button is pressed or when a result is needed for the first time.

Error handling in `app.py` includes:

- Friendly full-page setup instructions for missing packages.
- `try/except` around every simulation run, with a short message and technical details inside an expander.
- A text circuit fallback if Qiskit's graphic circuit drawer cannot draw.
- A warning with technical details if a chart cannot be drawn, while the number cards remain visible.
- Shot count validation in the quantum engine.

### 7.4 `generate_screenshots.py` — Sample Output Generator

This helper script runs all three experiments with 1,024 shots and saves:

- `01_initial_state_histogram.png`, `02_pauli_x_histogram.png`, `03_hadamard_histogram.png`
- `04_probability_comparison.png`
- `05_circuit_initial.png`, `06_circuit_pauli_x.png`, `07_circuit_hadamard.png`
- `sample_results.txt`, containing the exact numbers from that run

It can be run again at any time. The chart generation uses the same functions as the app, so the saved images match the live results.

### 7.5 Other Files

- **`generate_presentation.py`** builds `project_presentation.pptx` with the 12 sections required by the submission guidelines. It uses the screenshots from the `screenshots` folder and needs the optional package `python-pptx`, which is not needed to run the app.
- **`requirements.txt`** lists the required libraries with compatible version ranges. `streamlit>=1.63` is used because the app uses the `width="stretch"` and `wrap=True` button options.
- **`.streamlit/config.toml`** sets the dark theme colours, headless server mode and disables usage-statistics collection.
- **`screenshots/`** stores saved charts, circuit diagrams, app screenshots and the sample output text.
- **`README.md`** gives Windows installation steps, usage instructions and troubleshooting.

---

## 8. Results and Outputs

### 8.1 Sample Simulation Results

The following numbers are copied from `screenshots/sample_results.txt`, produced by `generate_screenshots.py` using 1,024 shots per experiment. They are **Qiskit Aer simulated results**, not real quantum hardware results.

| Experiment | Gate | Statevector from Aer | P(0) before measurement | P(1) before measurement | Measured 0 | Measured 1 | Total shots |
|------------|------|----------------------|--------------------------|--------------------------|------------|------------|-------------|
| Initial qubit | No gate | `1.00|0⟩` | 100.0% | 0.0% | 1,024 | 0 | 1,024 |
| Pauli-X | Pauli-X (X) | `1.00|1⟩` | 0.0% | 100.0% | 0 | 1,024 | 1,024 |
| Hadamard | Hadamard (H) | `0.71|0⟩ + 0.71|1⟩` | 50.0% | 50.0% | 532 | 492 | 1,024 |

Measured percentages for the Hadamard run are 52.0% for 0 and 48.0% for 1. The ideal probabilities are exactly 50% and 50%. The difference between 512 and the measured counts (532 and 492) is due to random sampling over a limited number of shots.

### 8.1.1 Measure-Twice Results (Post-Measurement State)

The measure-twice circuit (`H`, measure, measure) was run on Qiskit Aer with 1,024 shots. The results were:

| Shot type | Count | Meaning |
|-----------|-------|---------|
| `00` | 562 | First measurement 0, second measurement 0 |
| `11` | 462 | First measurement 1, second measurement 1 |
| `01` or `10` | 0 | Mismatched pairs (not expected on an ideal simulator) |

Both pairs add up to 1,024. The absence of mismatches shows the collapse rule: after the first measurement the qubit is in `|0⟩` or `|1⟩`, so the second measurement returns the same bit. The counts for `00` and `11` still split roughly 50/50 because every new shot prepares the superposition again.

### 8.2 Circuit Diagrams

| Circuit | Image | What it contains |
|---------|-------|------------------|
| Initial state | `screenshots/05_circuit_initial.png` | Qubit wire, barrier, measurement |
| Pauli-X | `screenshots/06_circuit_pauli_x.png` | Qubit wire, X gate, barrier, measurement |
| Hadamard | `screenshots/07_circuit_hadamard.png` | Qubit wire, H gate, barrier, measurement |

### 8.3 Saved Charts

| Chart | Image |
|-------|-------|
| Initial state histogram | `screenshots/01_initial_state_histogram.png` |
| Pauli-X histogram | `screenshots/02_pauli_x_histogram.png` |
| Hadamard histogram | `screenshots/03_hadamard_histogram.png` |
| Probability comparison | `screenshots/04_probability_comparison.png` |

![Probability comparison chart](screenshots/04_probability_comparison.png)

### 8.4 Application Screenshots

![Hadamard gate experiment](screenshots/app_04_hadamard.png)

*Hadamard page: state `(|0⟩ + |1⟩)/√2`, 50% ideal probabilities, one sample run with counts 503 and 521, circuit diagram and histogram.*

![Measurement lab](screenshots/app_06_measurement.png)

*Measurement lab: before/after collapse cards, measured counts and histogram for a later run with 506 zeros and 518 ones.*

![Measure twice without re-preparing](screenshots/app_09_measure_twice.png)

*Measure-twice test on the Measurement Lab page: one H gate, then two measurements of the same qubit. This run gave 529 pairs of `00`, 495 pairs of `11` and 0 mismatched shots.*

![Comparison cards and chart](screenshots/app_07_compare_top.png)

![Comparison table](screenshots/app_08_compare_bottom.png)

*Comparison page: summary cards, ideal probability chart, measured counts table and key idea.*

The app screenshots were taken from separate live runs. The Hadamard counts therefore differ between images (for example, 503/521, 506/518, 509/515 and 529/495). This is expected because each run samples new random measurement outcomes.

### 8.5 Verification and Testing

The project was tested on Windows with Python 3.13.14 in a local virtual environment.

| Check | Result |
|-------|--------|
| Compile all Python files with `py_compile` | Passed |
| `python quantum_experiments.py` | Passed. Initial state: `1.00|0⟩`, 100.0% / 0.0%, counts 1024 / 0. Pauli-X: `1.00|1⟩`, 0.0% / 100.0%, counts 0 / 1024. Hadamard: `0.71|0⟩ + 0.71|1⟩`, 50.0% / 50.0%, counts 532 / 492. The measure-twice circuit gave 00: 562, 11: 462 and 0 mismatches. |
| `python generate_screenshots.py` | Passed. Saved 7 PNG charts/diagrams and `sample_results.txt` without warnings or errors. |
| Headless Streamlit check (`AppTest`) | Passed. All 6 pages rendered without exceptions, expected content appeared, and all 4 Run buttons executed without errors. |
| Browser test: Initial page Run button | Passed. The run completed and showed the completion toast for 1,024 shots. |
| Browser test: Pauli-X page Run button | Passed. Rerun completed and showed 1,024 shots. |
| Browser test: Hadamard page Run button | Passed. Counts changed from 503 / 521 to 506 / 518 after clicking Run, confirming a new real simulation. |
| Browser test: Measurement Lab Run button | Passed. Counts changed from 506 / 518 to 509 / 515. |
| Measure-twice test (CLI and app) | Passed. The second measurement matched the first in every shot (0 mismatches), and the pair counts added up to the chosen shots. |
| Browser test: Compare Results **Run all 3 experiments** | Passed. Hadamard counts changed from 509 / 515 to 524 / 500 while X and initial stayed deterministic. |
| Shot slider test | Passed. Moved from 1,024 to 2,048 shots; running all experiments gave counts 2,048 / 0, 0 / 2,048 and 984 / 1,064, each adding to 2,048. Reset to 1,024 afterward. |
| Browser console and network check | No console errors. Required scripts, images and fonts returned HTTP 200. |
| Responsive check at 820 px and 390 px widths | No horizontal overflow: main content scroll width equaled its client width, and page width equaled the viewport width. The sidebar collapsed at 390 px. At 820 px the comparison button wrapped onto two lines instead of being cut off. |

These checks show that the app uses real simulations and that the three experiments, measurement, comparison and slide controls all work.

---

## 9. Observations and Learnings

1. **A definite state gives a definite result.** The initial `|0⟩` state returned 0 in all 1,024 shots. Applying X returned 1 in all 1,024 shots. There was no randomness in these two experiments.
2. **Superposition is visible in probabilities, not in a single shot.** The Hadamard statevector was `0.71|0⟩ + 0.71|1⟩`, and its ideal probabilities were 50% and 50%. Each individual shot, however, returned only one bit.
3. **Repeated shots reveal the pattern.** Hadamard counts across different runs were 503/521, 506/518, 509/515, 524/500, 529/495 and 532/492. All are near 512/512. The spread matches the expected statistical variation of about 16 counts for 1,024 fair shots.
4. **More shots give a steadier percentage.** With 2,048 shots, one run gave 984 zeros and 1,064 ones (48.0% and 52.0%), and the total always matched the shot count.
5. **The statevector circuit and measured circuit must be separate.** The same circuit cannot both preserve and measure a superposition. Removing measurement from the state circuit and saving the statevector with Aer solved this cleanly.
6. **The Born rule connects amplitudes to counts.** Squaring the amplitude `0.707` gives `0.5`, and multiplying by 1,024 gives an expected 512 counts. The simulation followed this rule.
7. **Streamlit reruns the whole script on each interaction.** Without session state, simply changing pages would have re-run Hadamard and changed the counts unexpectedly. Storing results in `st.session_state` and re-running only on a button click fixed this.
8. **Small interface details matter.** Testing at a tablet width showed the comparison button label was shortened to an ellipsis. Adding `wrap=True` made the full label wrap onto two lines. Checking the rendered page in a browser also confirmed that the custom CSS classes were applied to the panels and cards.
9. **A simulator is not hardware.** Qiskit Aer follows quantum circuit rules on a classical computer. The app clearly states that no real quantum hardware is used. All measured counts are simulated.

---

## 10. Challenges and Limitations

### 10.1 Challenges and Solutions

| Challenge | Solution |
|-----------|----------|
| Reading a statevector without collapsing it | Built two circuits per experiment: an unmeasured state circuit with `save_statevector()` and a measured circuit with `measure(0, 0)`. |
| Qiskit Matplotlib circuit style | Some style keys used in an early attempt were not supported by Qiskit's drawer and the gates stayed at default colours. The style was rewritten using only supported fields and a nested `displaycolor` dictionary for X, H, measurement and barrier colours. |
| Statevector count and result types | Aer returns a statevector object, not a plain Python list. The app converts it with `np.asarray(..., dtype=complex)`, checks its shape and converts probabilities and counts to normal Python floats and integers. |
| Random counts changing on every Streamlit rerun | Results are stored per experiment in `st.session_state`. Navigation shows the stored result. A new simulation runs only when the user clicks a Run button or when a required result does not exist yet. |
| Missing dependencies or failed runs | The app catches import errors and shows setup instructions. Simulation runs are wrapped in `try/except` with a friendly message and technical details in an expander. If the graphic circuit fails, the app shows a text circuit. |
| Unicode symbols on Windows terminals | The command-line functions reconfigure standard output to UTF-8 so symbols such as `|0⟩`, `√2` and `─` print correctly. |
| Dark styling inside Streamlit | Streamlit's generated markup is styled with custom CSS. Components created with a `key` are targeted through their `st-key-...` classes. Buttons use a gradient style, and panels use dark gradients and cyan borders. |
| Comparison button truncation at narrow widths | Added `wrap=True` to the buttons so long labels wrap instead of ending with "...". Requirements were updated to `streamlit>=1.63` because this option is available in current Streamlit releases. |
| No display for chart rendering during automated tests | Matplotlib uses the `Agg` backend, which renders PNG files without a screen and works both in the terminal generator and inside Streamlit. |

### 10.2 Limitations

- **Simulator only:** The project does not connect to IBM Quantum or any other real quantum computer. It also does not simulate hardware noise or gate errors.
- **Single qubit:** Only one qubit is studied. Entanglement and multi-qubit gates are outside the scope of this beginner project.
- **Limited gate set:** Only the initial state, Pauli-X and Hadamard are included, to match the project objectives.
- **No Bloch sphere:** The state is shown as a ket and a statevector expression, not as a 3D sphere.
- **Random output:** Hadamard counts are different on each run. This is a property of quantum measurement sampling, not a bug. More shots reduce the percentage variation.
- **Online fonts:** The interface imports Inter and Space Grotesk from Google Fonts. If the computer is offline, it falls back to Segoe UI or Arial and remains usable.
- **Local single-user app:** Results are kept only in the browser session. There is no login, database or saved history.
- **No export button:** Charts are saved by running `generate_screenshots.py`; the interface itself does not download results as CSV or PDF.

---

## 11. Conclusion and Future Scope

### 11.1 Conclusion

This project successfully meets its objective: it builds a simple, interactive and beginner-friendly Quantum Computing application that demonstrates qubit states, Pauli-X, Hadamard, superposition and measurement. The application uses actual Qiskit circuits and Qiskit Aer simulation, not pre-written or fake results.

The three main experiments behave as quantum theory predicts in an ideal simulator:

- `|0⟩` gives 100% zeros.
- `X|0⟩ = |1⟩` gives 100% ones.
- `H|0⟩ = (|0⟩ + |1⟩)/√2` gives 50% / 50% ideal probabilities and measured counts close to 512 and 512.

The measurement lab shows the collapse idea clearly, and the comparison page brings the state, probabilities, counts and circuits together. The dashboard uses a consistent dark futuristic design, works across different screen widths, handles errors in a friendly way, and was verified through terminal tests, a headless Streamlit test and live browser tests.

The most important lesson is that a quantum state and a measurement result are different things. The statevector can hold a superposition, but each shot returns one classical bit. Repeating the circuit many times reveals the probability pattern. The project explains this idea in simple language with live, real simulator output. All results remain simulated on Qiskit Aer and are not results from real quantum hardware.

### 11.2 Future Scope

1. **Bloch sphere visualisation:** Add an interactive 3D sphere that shows the state vector and how X and H rotate it.
2. **More single-qubit gates:** Add Pauli-Y, Pauli-Z, S, T and rotation gates RX, RY and RZ.
3. **Multi-qubit experiments:** Add CNOT and Bell states to introduce entanglement.
4. **Noise and hardware comparison:** Let users compare the ideal simulator with a noisy simulator, or optionally run on real hardware through IBM Quantum while clearly labelling which results are real.
5. **Custom circuit builder:** Let users choose gates, place them on a one- or two-qubit circuit and run it.
6. **Single-shot mode:** Add a "Measure once" button that shows one collapse event next to the many-shot histogram.
7. **Export options:** Add buttons to download counts as CSV and charts as PNG.
8. **Quiz mode:** Add short questions after each experiment to check understanding.
9. **Deployment:** Publish the Streamlit app online for easy access by students.
10. **Accessibility and languages:** Add keyboard-friendly controls, higher contrast options and translations for students in different regions.

---

## References

1. Qiskit documentation. IBM Quantum. https://quantum.cloud.ibm.com/docs
2. Qiskit Aer source and documentation. https://github.com/Qiskit/qiskit-aer
3. Streamlit documentation. https://docs.streamlit.io
4. Matplotlib documentation. https://matplotlib.org/stable/
5. Nielsen, M. A., and Chuang, I. L. *Quantum Computation and Quantum Information*. 10th Anniversary Edition. Cambridge University Press, 2010.
6. NumPy documentation. https://numpy.org/doc/

---

## Appendix A: Quick Run Commands (Windows PowerShell)

```powershell
# 1. Go to the project folder
cd "D:\your-folder\1M1B"

# 2. Create and prepare a virtual environment (first time only)
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 3. Run the quantum engine in the terminal (optional check)
.\.venv\Scripts\python.exe quantum_experiments.py

# 4. Regenerate saved charts and sample_results.txt (optional)
.\.venv\Scripts\python.exe generate_screenshots.py

# 5. Start the interactive app
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open `http://localhost:8501` in a browser. Press `Ctrl+C` in the terminal to stop the app.

## Appendix B: Deliverables Checklist

| Deliverable | Status |
|-------------|--------|
| `app.py` | Complete interactive Streamlit application (includes both handbook mini-projects) |
| `quantum_experiments.py` | Real Qiskit circuits and Qiskit Aer simulation (`|0⟩`, `X`, `H`, repeat, reset+repeat, `RY(θ)`) |
| `quantum_visuals.py` | Chart and circuit diagram helpers |
| `generate_screenshots.py` | Saves sample charts, diagrams and results |
| `project4_representing_qubit_states.ipynb` | Self-contained, Google Colab-ready Jupyter notebook (all 3 steps + both mini-projects) |
| `requirements.txt` | All required free and open-source libraries |
| `README.md` | Setup, usage, screenshots and troubleshooting |
| `project_report.md` | This complete internship report |
| `project_presentation.pptx` | Project PPT with the 12 required sections + mini-projects slide, built by `generate_presentation.py` |
| `screenshots/` | 13 charts/diagrams, 10 app screenshots and `sample_results.txt` |

All quantum results in this project are produced by the local Qiskit Aer simulator and are not measurements from real quantum hardware.

## Appendix C: Handbook Mini-Projects Completed (p. 9)

Both **"Similar Mini-Projects to Try"** listed under Project 4 in the *Quantum Computing Internship Handbook* have been implemented and verified on Qiskit Aer (1,024 shots each):

1. **Reset vs. No-Reset Repeat Measurement**
   - **No reset (`H → M → M`)**: `00=494`, `01=0`, `10=0`, `11=530` (**0 mismatches**). Measuring again without re-preparing always returns the collapsed bit.
   - **With reset + re-applying `H` (`H → M → reset → H → M`)**: `00=247`, `01=253`, `10=258`, `11=266` (**511 mismatches**, ~50%). Re-preparing restores independent 50/50 sampling.
   - Saved outputs: `screenshots/08_circuit_repeat_no_reset.png`, `screenshots/09_circuit_reset_repeat.png`, `screenshots/10_reset_vs_no_reset.png`.

2. **Weighted Coin via Rotation Angle `RY(θ)`**
   - **Single example `RY(60°)`**: statevector `0.87|0⟩ + 0.50|1⟩`, ideal `75.0% / 25.0%`, measured `781 / 243` (`76.3% / 23.7%`).
   - **Angle sweep (`0°` to `180°`)**: shot frequencies match theoretical Born-rule probabilities `cos²(θ/2)` and `sin²(θ/2)`:
     - `0°`: ideal 100.0%/0.0%, shot 100.0%/0.0%
     - `30°`: ideal 93.3%/6.7%, shot 94.0%/6.0%
     - `60°`: ideal 75.0%/25.0%, shot 74.8%/25.2%
     - `90°`: ideal 50.0%/50.0%, shot 48.6%/51.4%
     - `120°`: ideal 25.0%/75.0%, shot 25.8%/74.2%
     - `150°`: ideal 6.7%/93.3%, shot 8.1%/91.9%
     - `180°`: ideal 0.0%/100.0%, shot 0.0%/100.0%
   - Saved outputs: `screenshots/11_circuit_ry_weighted_coin.png`, `screenshots/12_weighted_coin_histogram.png`, `screenshots/13_weighted_coin_sweep.png`.

## Acknowledgements

- **Quantum Computing Internship Handbook**, Project 4: Representing Qubit States & Measurement Basics. The project follows its three build steps: inspect `|0⟩` and `|1⟩`, create an equal superposition and check probabilities, and observe post-measurement state behavior.
- **Qiskit Community Textbook**, `representing-qubit-states.ipynb` – the reference notebook named in the handbook. The project code was written for this submission and is not copied from the notebook.
- Official documentation of Qiskit, Qiskit Aer, NumPy, Matplotlib and Streamlit (see References).
- AI assistant tools were used to help write, debug and document the code. Every result in this report comes from running the project, and the intern reviewed the code and results and can explain them.

## Submission Checklist (Project Submission Guidelines)

| Guideline item | Status |
|----------------|--------|
| One project from the handbook (Beginner, Project 4) | Done |
| Concept, objective and relevance explained | Done – Sections 1 to 4 |
| Built with Python and Qiskit, executed on a simulator | Done – Qiskit Aer |
| Tested and validated; outputs, counts, circuits and visuals recorded | Done – Section 8 and `screenshots/` |
| Challenges faced and addressed | Done – Section 10.1 |
| Project PPT with the 12 required sections | Done – `project_presentation.pptx` (add your name on the cover slide) |
| Source code link (Google Colab, GitHub or other accessible link) | Intern must upload the project and check that the link opens for others |
| External code and resources acknowledged | Done – Acknowledgements and References |
| AI tool use acknowledged | Done – Acknowledgements |
| Submit through the Google Form by December 25, 2026 | Intern must submit the form |
