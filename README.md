# Qubit Lab: Representing Qubit States and Measurement Basics

**Project 4 (Beginner Level) · Quantum Computing Virtual Internship**

- **Live Web App (Vercel — 100% Working, Public):** https://qubit-lab-project4.vercel.app
- **GitHub Repository:** https://github.com/SuchithKumar2007/1M1B-Representing-Qubit-States-Measurement-Basics

## Included Projects & Build Steps
1. **Core Step 1:** Default `|0⟩` state and Pauli-X (`|1⟩`) state (100% deterministic outcomes).
2. **Core Step 2:** Equal superposition via Hadamard (`H`) gate and Born-rule probability check (`|α|²`, `|β|²`).
3. **Core Step 3:** Post-measurement state collapse (`H → M → M`).
4. **Mini-Project 1:** Reset vs. No-Reset repeat measurement (`H → M → M` vs. `H → M → reset → H → M`).
5. **Mini-Project 2:** Weighted Coin via `RY(θ)` rotation angle (single run + `0°–180°` sweep).

## Files in This Repository
- `index.html` — Live interactive browser simulator deployed on Vercel (all 3 core steps + both mini-projects).
- `vercel.json` — Vercel static hosting configuration.
- `quantum_experiments.py` — Qiskit + Qiskit Aer quantum engine (`|0⟩`, `X`, `H`, repeat, reset+repeat, `RY(θ)`).
- `quantum_visuals.py` — Dark-themed Matplotlib charts and Qiskit circuit diagrams.
- `generate_screenshots.py` — Script that regenerates all charts, circuits, and `screenshots/sample_results.txt`.
- `screenshots/sample_results.txt` — Exact verified outputs from Qiskit Aer (1,024 shots).
- `requirements.txt` — Python dependencies for local Qiskit/Streamlit execution.
- `.streamlit/config.toml` — Dark theme configuration for Streamlit.

## Run Locally (Python / Qiskit Aer / Streamlit)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe quantum_experiments.py
.\.venv\Scripts\python.exe generate_screenshots.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Note on Binary Files & Large Docs
GitHub's web uploader can be used to drag-and-drop `project_presentation.pptx`, `project4_representing_qubit_states.ipynb`, `project_report.md`, `app.py`, `generate_presentation.py`, and the `screenshots/*.png` images from your local folder if you want them displayed inside the repo as well.
