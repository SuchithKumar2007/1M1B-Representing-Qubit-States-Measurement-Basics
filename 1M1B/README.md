# Qubit Lab: Representing Qubit States and Measurement Basics

A beginner-level, interactive Quantum Computing project built with **Python, Qiskit, Qiskit Aer, NumPy, Matplotlib and Streamlit**.

The app shows how a single qubit starts in `|0⟩`, how the **Pauli-X** gate flips it to `|1⟩`, how the **Hadamard** gate creates an equal superposition, and how **quantum measurement** turns that superposition into classical 0s and 1s.

> **Important:** Every result comes from real Qiskit circuits executed on the local **Qiskit Aer simulator**. No real quantum hardware is used. All numbers are simulated. Measurement counts are random and change on every run.

![Qubit Lab overview](screenshots/app_01_overview.png)

---

## 1. What This Project Does

| # | Feature | What the app shows |
|---|---------|--------------------|
| 1 | **Initial qubit state** | Starts one qubit in `|0⟩`, shows the Aer statevector `1.00|0⟩`, probabilities `P(|0⟩) = 100%`, `P(|1⟩) = 0%`, and 1,024 measured zeros. |
| 2 | **Pauli-X gate** | Applies `X` to `|0⟩`, shows the state `1.00|1⟩`, and probabilities `P(|0⟩) = 0%`, `P(|1⟩) = 100%`. |
| 3 | **Hadamard gate** | Applies `H` to `|0⟩`, shows `0.71|0⟩ + 0.71|1⟩`, and ideal probabilities of 50% for each outcome. |
| 4 | **Quantum measurement** | Runs the Hadamard circuit, shows counts for 0 and 1, a histogram, explains how measurement collapses the superposition, and includes a **measure twice without re-preparing** test (only `00` and `11` pairs appear). |
| 5 | **Results comparison** | Shows all three experiments together with summary cards, a probability chart, a results table and the three circuits. |

The default number of shots is **1,024**. The sidebar slider lets the user choose 128, 256, 512, 1024, 2048 or 4096 shots.

Each experiment also shows a circuit diagram, a measurement histogram, and five short beginner explanations:

1. What is a qubit?
2. What is the quantum gate used?
3. What happens when the gate is applied?
4. What is the expected output?
5. What does the result mean?

---

## 2. Screenshots

### Overview

![Overview lower section](screenshots/app_01b_overview_lower.png)

### Initial qubit experiment

![Initial qubit experiment](screenshots/app_02_initial.png)

### Pauli-X gate experiment

![Pauli-X gate experiment](screenshots/app_03_pauli_x.png)

### Hadamard gate experiment

![Hadamard gate experiment](screenshots/app_04_hadamard.png)

### Beginner explanation cards

![Hadamard explanation cards](screenshots/app_05_lesson_section.png)

### Measurement lab

![Measurement lab](screenshots/app_06_measurement.png)

### Measure-twice test (post-measurement state)

![Measure twice without re-preparing](screenshots/app_09_measure_twice.png)

This run gave 529 pairs of `00`, 495 pairs of `11` and 0 mismatched shots.

### Comparison page

![Comparison cards and probability chart](screenshots/app_07_compare_top.png)

![Comparison table and key idea](screenshots/app_08_compare_bottom.png)

### Saved experiment charts and circuits

| File | Content |
|------|---------|
| `screenshots/01_initial_state_histogram.png` | Initial state histogram (1,024 shots) |
| `screenshots/02_pauli_x_histogram.png` | Pauli-X histogram (1,024 shots) |
| `screenshots/03_hadamard_histogram.png` | Hadamard histogram (1,024 shots) |
| `screenshots/04_probability_comparison.png` | Ideal probability comparison chart |
| `screenshots/05_circuit_initial.png` | Qiskit circuit for the initial state |
| `screenshots/06_circuit_pauli_x.png` | Qiskit circuit with the X gate |
| `screenshots/07_circuit_hadamard.png` | Qiskit circuit with the H gate |
| `screenshots/sample_results.txt` | Exact numbers from the saved sample simulation |

The app screenshots were taken from several separate simulator runs, so the Hadamard counts differ slightly between images. That is expected and shows real random sampling.

---

## 3. Project Structure

```text
1M1B/
├── app.py                         # Main interactive Streamlit application
├── quantum_experiments.py         # Qiskit circuits and Qiskit Aer simulation
├── quantum_visuals.py             # Matplotlib charts and Qiskit circuit diagrams
├── generate_screenshots.py        # Saves sample charts, circuits and results
├── generate_presentation.py       # Builds the project PPT (needs python-pptx)
├── project_presentation.pptx      # Project PPT with the 12 required sections + mini-projects slide
├── project4_representing_qubit_states.ipynb  # Colab-ready Jupyter notebook (3 steps + 2 mini-projects)
├── requirements.txt               # Required Python libraries
├── README.md                      # This file: setup and usage guide
├── project_report.md              # Complete internship project report
├── .streamlit/
│   └── config.toml                # Streamlit dark theme configuration
└── screenshots/                   # Saved app screenshots and experiment outputs
```

The `.venv/` folder is created on your computer during installation. Do not include it in a zip submission.

---

## 4. Requirements

- **Python 3.10 or newer** (64-bit). Tested with **Python 3.13.14** on Windows.
- The packages in `requirements.txt`:

| Package | Purpose | Version tested |
|---------|---------|----------------|
| `qiskit` | Builds the quantum circuits | 2.6.3 |
| `qiskit-aer` | Local quantum circuit simulator | 0.18.4 |
| `numpy` | Statevector and probability calculations | 2.5.5 |
| `matplotlib` | Histograms, comparison chart and circuit drawing | 3.11.2 |
| `streamlit` | Interactive web interface | 1.68.0 |
| `pylatexenc` | Helper for Qiskit's Matplotlib circuit drawer | 2.11 |

All libraries are free and open source. No paid API, cloud account or real quantum computer is needed. An internet connection is only useful for loading the two web fonts; the app still works offline with system fonts.

---

## 5. Run the Project on Windows (VS Code or Terminal)

### Step 1: Open the project folder

- **In VS Code:** open the folder that contains `app.py` (`File > Open Folder...`), then open a terminal with `Terminal > New Terminal`.
- **In a terminal:** open PowerShell, Command Prompt or Git Bash and go to the project folder:

```powershell
cd "D:\your-folder\1M1B"
```

### Step 2: Create a virtual environment (once)

In **PowerShell** (the default VS Code terminal on Windows):

```powershell
python -m venv .venv
```

If `python` is not found, try `py -m venv .venv`. On this computer Python 3.13 is installed, so `py -3.13 -m venv .venv` also works.

### Step 3: Install the required packages (once)

The commands below call the virtual environment's Python directly. This works even when PowerShell blocks activation scripts.

**PowerShell:**

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**Command Prompt (cmd.exe):**

```bat
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**Git Bash:**

```bash
.venv/Scripts/python.exe -m pip install --upgrade pip
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

### Step 4: Start the app

**PowerShell:**

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**Command Prompt (cmd.exe):**

```bat
.venv\Scripts\python.exe -m streamlit run app.py
```

**Git Bash:**

```bash
.venv/Scripts/python.exe -m streamlit run app.py
```

Streamlit starts a local server and opens this address in your browser:

**http://localhost:8501**

If the browser does not open by itself, copy that address into Chrome, Edge or Firefox. To stop the app, click the terminal and press `Ctrl+C`.

### Optional: Activate the environment first

If you prefer to activate the environment:

**PowerShell:**

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```

**Command Prompt:**

```bat
.venv\Scripts\activate.bat
python -m streamlit run app.py
```

**Git Bash:**

```bash
source .venv/Scripts/activate
python -m streamlit run app.py
```

In VS Code, you can also press `Ctrl+Shift+P`, type **Python: Select Interpreter**, and choose `.venv\Scripts\python.exe`.

---

## 6. How to Use the App

1. Use the **sidebar** to choose a page:
   - **Overview** – project summary and learning path.
   - **01 · Initial Qubit** – starting state `|0⟩`.
   - **02 · Pauli-X Gate** – flip `|0⟩` to `|1⟩`.
   - **03 · Hadamard Gate** – create an equal superposition.
   - **04 · Measurement Lab** – measure the superposition, see the collapse explanation, and run the measure-twice test.
   - **05 · Compare Results** – compare all three experiments.
2. Choose the number of **shots** in the sidebar. The default is **1,024**.
3. Click the blue **Run** button on an experiment page. The circuit runs again on Qiskit Aer and the state, probabilities, counts, circuit diagram and histogram update.
4. Open **05 · Compare Results** and click **Run all 3 experiments** to refresh the full comparison.
5. Use the expander **View the three quantum circuits** on the comparison page to see all three Qiskit circuit diagrams.

The app stores the latest result of each experiment while the page is open. Moving between pages does not re-run the simulation or change the counts. Counts change only when you click a Run button.

---

## 7. Verify Without the Browser

You can check the quantum engine and regenerate the saved charts from the terminal.

**Quantum engine only** (runs all three real Aer experiments and prints the states, probabilities and counts):

```powershell
.\.venv\Scripts\python.exe quantum_experiments.py
```

**Regenerate the charts, circuit diagrams and `sample_results.txt`** in the `screenshots` folder:

```powershell
.\.venv\Scripts\python.exe generate_screenshots.py
```

Both scripts must be run from the project folder. New Hadamard counts will differ from the earlier numbers because measurement is random.

The terminal check also runs the measure-twice circuit (`H`, measure, measure). It prints the counts for `00` and `11`, and the number of mismatched shots, which is `0` on the ideal simulator.

**Rebuild the project PPT (optional):**

```powershell
.\.venv\Scripts\python.exe -m pip install python-pptx
.\.venv\Scripts\python.exe generate_presentation.py
```

`python-pptx` is only needed to rebuild the PPT. It is not needed to run the app.

---

## 8. Sample Results from a Real Qiskit Aer Run

These are the numbers saved in `screenshots/sample_results.txt` from one run with 1,024 shots. They are **simulated results**, not results from real quantum hardware.

| Experiment | Gate | Statevector from Aer | P(0) before measurement | P(1) before measurement | Measured 0 | Measured 1 |
|------------|------|----------------------|--------------------------|--------------------------|------------|------------|
| Initial qubit | No gate | `1.00|0⟩` | 100.0% | 0.0% | 1,024 | 0 |
| Pauli-X | `X` | `1.00|1⟩` | 0.0% | 100.0% | 0 | 1,024 |
| Hadamard | `H` | `0.71|0⟩ + 0.71|1⟩` | 50.0% | 50.0% | 532 | 492 |

What to notice:

- The initial state gives **0 every time**.
- Pauli-X flips the certain outcome from 0 to 1, so it gives **1 every time**.
- Hadamard gives an ideal **50/50** chance, and the measured counts are close to 512 and 512. In this run they are 532 and 492 (52.0% and 48.0%). Small differences are normal because each shot is random.

In other verification runs the Hadamard counts were 503/521, 506/518, 509/515 and 529/495. With 2,048 shots one run gave 984/1,064. Every pair adds up to the selected shot count.

---

## 9. How It Works (Short Version)

For each experiment, `quantum_experiments.py` does three things with real Qiskit and Qiskit Aer:

1. **Builds a state circuit** with the X or H gate (or no gate) and saves the statevector with `save_statevector()`. It runs this on `AerSimulator(method="statevector")`.
2. **Calculates ideal probabilities** with the Born rule: `P(outcome) = |amplitude|²`. For Hadamard this gives `0.5` and `0.5`.
3. **Builds a measured circuit** with the same gate, a barrier and `measure(0, 0)`. It runs this on `AerSimulator()` for the chosen number of shots and counts outcomes 0 and 1.

The statevector circuit and the measured circuit are separate because measurement collapses a superposition. If we measured inside the statevector circuit, the superposition would be destroyed before we could read it.

`quantum_visuals.py` draws the histogram, comparison chart and Qiskit circuit diagrams with Matplotlib. `app.py` displays them in a dark Streamlit dashboard, stores results in `st.session_state`, and explains each experiment in simple English.

More detail is in `project_report.md`.

---

## 10. Troubleshooting

| Problem | What to do |
|---------|------------|
| `streamlit` is not recognized | Use `python -m streamlit run app.py`, or use the full virtual environment path shown in Step 4. |
| `ModuleNotFoundError: No module named 'qiskit'` (or `qiskit_aer`, `streamlit`, `matplotlib`) | Install the requirements using the virtual environment's Python: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. In VS Code, check that the selected interpreter is `.venv\Scripts\python.exe`. |
| The app shows "Some Python packages are missing" | A required package is missing from the environment that runs Streamlit. Install `requirements.txt` and restart the app. |
| PowerShell says running `Activate.ps1` is disabled | Use the direct `.\.venv\Scripts\python.exe -m streamlit run app.py` command, or run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal first. |
| Port 8501 is already in use | Run `.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502` and open `http://localhost:8502`. |
| `qiskit-aer` fails to install | Use 64-bit Python 3.10 or newer, upgrade pip, and make sure the virtual environment is active. |
| The circuit diagram does not appear | Install `pylatexenc` from `requirements.txt`. The app automatically falls back to a text circuit if graphic drawing fails. |
| Fonts look different | The app uses Google Fonts when online and falls back to Segoe UI / Arial when offline. The layout still works. |
| The browser does not open | Open `http://localhost:8501` manually. |
| Hadamard counts changed after a new run | This is expected. Qiskit Aer samples measurement outcomes randomly. Use more shots for a smoother histogram. |

---

## 11. Limitations

- This is a **simulator-only** project. It does not use real quantum hardware, and it does not model real hardware noise.
- It studies **one qubit** and the gates X and H only.
- The app shows the statevector and probabilities, but not a 3D Bloch sphere.
- The dark theme uses Google Fonts when the computer is online. Offline, it uses system fonts.

---

## 12. Documentation and Submission Checklist

- **`project_report.md`** – full internship report: introduction, problem statement, concepts, tools, methodology, source code explanation, results, observations, challenges, limitations, conclusion and future scope.
- **`project_presentation.pptx`** – project PPT with the 12 sections required by the submission guidelines (title, level, problem statement, overview, concepts, tools, methodology, code, results, observations, challenges, conclusion). Replace `[Your Name]` on the cover slide before you submit.
- **`screenshots/`** – saved charts, circuit diagrams, app screenshots and `sample_results.txt`.

What the intern still needs to do outside the project folder:

1. Put your name on the cover slide of `project_presentation.pptx`.
2. Upload the project to GitHub (or Google Colab) and check that the link opens for other people.
3. Submit through the Google Form before **December 25, 2026** with the PPT, report and source link.
4. Be ready to explain the code and results, including the use of AI assistant tools.

## 13. Acknowledgements

- **Quantum Computing Internship Handbook**, Project 4: Representing Qubit States & Measurement Basics.
- **Qiskit Community Textbook**, `representing-qubit-states.ipynb` – the reference notebook named in the handbook. The code in this project was written for this submission and follows the handbook build steps.
- Qiskit, Qiskit Aer, NumPy, Matplotlib and Streamlit documentation (see References in `project_report.md`).
- AI assistant tools were used to help write, debug and document the code. All results were generated and checked by running the project, and the intern should be able to explain the implementation and results.

---

**Project:** Representing Qubit States and Measurement Basics  
**Level:** Beginner · Quantum Computing Virtual Internship  
**Stack:** Python 3.10+ · Qiskit · Qiskit Aer · NumPy · Matplotlib · Streamlit

All quantum results in this project are produced by the local Qiskit Aer simulator and are not measurements from real quantum hardware.
