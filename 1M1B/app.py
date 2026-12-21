"""Qubit Lab - interactive quantum computing basics application.

Run this file with Streamlit:
    streamlit run app.py

The application shows how a single qubit behaves in three experiments:
    1. Initial state |0⟩
    2. Pauli-X gate  (|0⟩ -> |1⟩)
    3. Hadamard gate (|0⟩ -> equal superposition)

It also includes a measurement lab and a results comparison page.

All numbers come from real Qiskit circuits executed on the local Qiskit Aer
simulator. No real quantum hardware is used.
"""

from __future__ import annotations

import html
import math
import traceback

import streamlit as st

# ---------------------------------------------------------------------------
# Import the quantum engine and chart helpers.
# If a package is missing, the app shows a friendly setup message instead of
# crashing with a long traceback.
# ---------------------------------------------------------------------------
try:
    from quantum_experiments import (
        DEFAULT_SHOTS,
        EXPERIMENT_KEYS,
        ExperimentResult,
        run_experiment,
        run_repeat_measurement,
        run_reset_repeat_measurement,
        run_weighted_coin,
        sweep_weighted_coin,
    )
    from quantum_visuals import (
        circuit_figure,
        figure_to_png,
        histogram_figure,
        probability_comparison_figure,
        reset_vs_no_reset_figure,
        weighted_coin_sweep_figure,
    )

    DEPENDENCY_ERROR: ImportError | None = None
except ImportError as exc:  # Missing qiskit, qiskit-aer, numpy, matplotlib, etc.
    DEPENDENCY_ERROR = exc
    DEFAULT_SHOTS = 1024
    EXPERIMENT_KEYS = ("initial", "x_gate", "h_gate")


# ---------------------------------------------------------------------------
# Page setup and static content
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Qubit Lab | Quantum Basics",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = [
    "Overview",
    "01 · Initial Qubit",
    "02 · Pauli-X Gate",
    "03 · Hadamard Gate",
    "04 · Measurement Lab",
    "05 · Compare Results",
]

SHOT_OPTIONS = [128, 256, 512, 1024, 2048, 4096]

EXPERIMENT_META = {
    "initial": {
        "number": "01",
        "title": "Initial Qubit State",
        "short_title": "Initial state",
        "eyebrow": "Experiment 01 · Starting point",
        "intro": (
            "Every qubit in Qiskit starts in |0⟩. Before we change it, look at this "
            "starting state and its measurement probability."
        ),
        "gate_pill": "START",
        "gate_short": "No gate",
        "gate_note": "A new qubit starts in |0⟩.",
        "button": "Run initial state experiment",
        "accent": "#22D3EE",
        "state": "|0⟩",
        "flow_gate": "No gate",
        "expected_p0": 100,
        "expected_p1": 0,
        "expected_state": "|0⟩",
        "expected_text": "P(|0⟩) = 100% and P(|1⟩) = 0%",
        "card_text": (
            "Meet the starting state of every Qiskit qubit. No gate is applied here."
        ),
        "circuit_sub": "The qubit stays in |0⟩, then it is measured.",
        "chart_sub": "Each bar counts how many shots returned 0 or 1.",
    },
    "x_gate": {
        "number": "02",
        "title": "Pauli-X Gate",
        "short_title": "Pauli-X",
        "eyebrow": "Experiment 02 · Bit flip",
        "intro": (
            "The Pauli-X gate is the quantum NOT gate. Apply it to |0⟩ and watch "
            "the qubit move to |1⟩ with certainty."
        ),
        "gate_pill": "X",
        "gate_short": "Pauli-X",
        "gate_note": "X flips |0⟩ and |1⟩.",
        "button": "Run Pauli-X experiment",
        "accent": "#A78BFA",
        "state": "|1⟩",
        "flow_gate": "X gate",
        "expected_p0": 0,
        "expected_p1": 100,
        "expected_state": "|1⟩",
        "expected_text": "P(|0⟩) = 0% and P(|1⟩) = 100%",
        "card_text": (
            "Flip the qubit with the quantum NOT gate and measure a certain 1."
        ),
        "circuit_sub": "One X gate is placed on the qubit wire before measurement.",
        "chart_sub": "All shots should land on outcome 1. Small bars are not expected.",
    },
    "h_gate": {
        "number": "03",
        "title": "Hadamard Gate",
        "short_title": "Hadamard",
        "eyebrow": "Experiment 03 · Superposition",
        "intro": (
            "The Hadamard gate turns |0⟩ into an equal blend of |0⟩ and |1⟩. "
            "Run it and see how the qubit behaves when measured."
        ),
        "gate_pill": "H",
        "gate_short": "Hadamard",
        "gate_note": "H creates an equal superposition.",
        "button": "Run Hadamard experiment",
        "accent": "#818CF8",
        "state": "(|0⟩ + |1⟩) / √2",
        "flow_gate": "H gate",
        "expected_p0": 50,
        "expected_p1": 50,
        "expected_state": "(|0⟩ + |1⟩) / √2",
        "expected_text": "P(|0⟩) = 50% and P(|1⟩) = 50%",
        "card_text": (
            "Create an equal superposition and see measurement choose 0 or 1."
        ),
        "circuit_sub": "One H gate creates the superposition. Measurement follows.",
        "chart_sub": "Counts should be close to equal. Small differences are normal.",
    },
    "measurement": {
        "number": "04",
        "title": "Quantum Measurement",
        "short_title": "Measurement",
        "eyebrow": "Experiment 04 · Readout",
        "intro": (
            "Measurement turns a quantum state into one classical bit. Run the "
            "Hadamard circuit many times and watch the 50/50 pattern appear."
        ),
        "gate_pill": "H + M",
        "gate_short": "H, then measure",
        "gate_note": "H prepares the superposition. Measurement reads it out.",
        "button": "Measure the superposition",
        "accent": "#60A5FA",
        "state": "(|0⟩ + |1⟩) / √2",
        "flow_gate": "H gate",
        "flow_outcome": "0 or 1",
        "expected_p0": 50,
        "expected_p1": 50,
        "expected_state": "(|0⟩ + |1⟩) / √2",
        "expected_text": "About 512 zeros and 512 ones in 1024 shots",
        "card_text": "Measure a superposition and see it collapse to one bit.",
        "circuit_sub": "The H gate is followed by a measurement on the qubit wire.",
        "chart_sub": "The histogram shows the collapsed outcomes from all shots.",
    },
}

# Beginner-friendly explanations. Each experiment answers the same five questions.
LESSONS = {
    "initial": [
        (
            "What is a qubit?",
            "A qubit is the basic unit of quantum information. A classical bit is "
            "always 0 or 1. A qubit can be in <code>|0⟩</code>, in <code>|1⟩</code>, "
            "or in a blend of both. This experiment starts with the simplest case: "
            "<code>|0⟩</code>.",
        ),
        (
            "What is the quantum gate used?",
            "No gate is used here. A new qubit in Qiskit starts in <code>|0⟩</code>, "
            "so this circuit only prepares the starting state. A barrier separates "
            "state preparation from measurement.",
        ),
        (
            "What happens when the gate is applied?",
            "Nothing changes the qubit. Its state stays <code>|0⟩</code>. In the "
            "circuit diagram, the top wire is the qubit. The double line at the "
            "bottom is the classical bit that stores the measurement result.",
        ),
        (
            "What is the expected output?",
            "P(|0⟩) = 100% and P(|1⟩) = 0%. Every one of the 1,024 shots should "
            "return 0. The statevector should be <code>1.00|0⟩</code>.",
        ),
        (
            "What does the result mean?",
            "The qubit is in a definite state. Measurement does not add randomness "
            "here: every shot gives 0. This is the reference point for the next "
            "two experiments.",
        ),
    ],
    "x_gate": [
        (
            "What is a qubit?",
            "A qubit is a two-level quantum system. We write its two basic states "
            "as <code>|0⟩</code> and <code>|1⟩</code>. Before the gate, this qubit "
            "is in <code>|0⟩</code>.",
        ),
        (
            "What is the quantum gate used?",
            "The Pauli-X gate is the quantum version of a NOT gate. It swaps "
            "<code>|0⟩</code> and <code>|1⟩</code>. If the qubit is in "
            "<code>|0⟩</code>, X changes it to <code>|1⟩</code>.",
        ),
        (
            "What happens when the gate is applied?",
            "X rotates the qubit from <code>|0⟩</code> to <code>|1⟩</code>. The "
            "state does not land in a blend. It lands fully in <code>|1⟩</code>.",
        ),
        (
            "What is the expected output?",
            "P(|0⟩) = 0% and P(|1⟩) = 100%. Every one of the 1,024 shots should "
            "return 1. The statevector should be <code>1.00|1⟩</code>.",
        ),
        (
            "What does the result mean?",
            "The gate changed the state in a predictable way. Measurement now gives "
            "1 every time. Compare this with the initial run: X flipped the outcome "
            "with certainty.",
        ),
    ],
    "h_gate": [
        (
            "What is a qubit?",
            "A qubit can be in <code>|0⟩</code>, <code>|1⟩</code>, or a "
            "superposition of both. In a superposition, the qubit carries both "
            "possibilities at the same time. Each possibility has a number called "
            "an amplitude.",
        ),
        (
            "What is the quantum gate used?",
            "The Hadamard gate, written H, creates an equal superposition from "
            "<code>|0⟩</code>. On <code>|0⟩</code> it gives "
            "<code>(|0⟩ + |1⟩) / √2</code>.",
        ),
        (
            "What happens when the gate is applied?",
            "H spreads the amplitude evenly across <code>|0⟩</code> and "
            "<code>|1⟩</code>. The amplitude of each outcome is about 0.707. "
            "Squaring it gives a probability of 0.5 for each outcome.",
        ),
        (
            "What is the expected output?",
            "P(|0⟩) = 50% and P(|1⟩) = 50%. With 1,024 shots, the counts should be "
            "close to 512 and 512. Small differences are normal because each shot "
            "is random.",
        ),
        (
            "What does the result mean?",
            "Before measurement the qubit is in superposition. Each measurement "
            "returns only 0 or 1, never both. Many repeated shots show the 50/50 "
            "probability. Run it again and the counts will move a little.",
        ),
    ],
    "measurement": [
        (
            "What is a qubit?",
            "A qubit can hold a superposition, but a measurement returns only one "
            "classical bit: 0 or 1. The rich quantum state becomes one simple "
            "answer when we read it.",
        ),
        (
            "What is the quantum gate used?",
            "This experiment applies the Hadamard gate H to <code>|0⟩</code>, then "
            "measures the qubit. Measurement is not a gate. It is the readout step "
            "at the end of the circuit.",
        ),
        (
            "What happens when the gate is applied?",
            "H creates <code>(|0⟩ + |1⟩) / √2</code>. Then measurement forces the "
            "qubit to choose one outcome. We say the superposition collapses to the "
            "result we see.",
        ),
        (
            "What is the expected output?",
            "Each shot is random: 0 or 1. Over 1,024 shots, the counts should be "
            "close to 50% for 0 and 50% for 1. The exact numbers change on every "
            "run because Qiskit Aer uses random sampling.",
        ),
        (
            "What does the result mean?",
            "The probabilities come from the state before measurement. The counts "
            "come from the shots. One result cannot show the superposition. Many "
            "repeated measurements reveal the 50/50 pattern.",
        ),
    ],
}


# ---------------------------------------------------------------------------
# Custom dark, futuristic styling
# ---------------------------------------------------------------------------
APP_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --bg: #050816;
    --panel: rgba(10, 18, 40, 0.82);
    --panel-2: #080F24;
    --line: rgba(125, 211, 252, 0.14);
    --text: #E6EEFB;
    --muted: #93A7C6;
    --cyan: #22D3EE;
    --cyan-soft: #67E8F9;
    --blue: #60A5FA;
    --violet: #8B5CF6;
    --violet-soft: #C4B5FD;
}

html, body, .stApp {
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 12% -8%, rgba(34, 211, 238, 0.15), transparent 34%),
        radial-gradient(circle at 92% 2%, rgba(139, 92, 246, 0.18), transparent 36%),
        radial-gradient(circle at 55% 112%, rgba(37, 99, 235, 0.12), transparent 38%),
        #050816;
    background-attachment: fixed;
    color: var(--text);
}

/* Keep Streamlit's header transparent, but keep its sidebar toggle usable. */
[data-testid="stHeader"] {
    background: transparent;
}
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stToolbarActions"],
.stAppDeployButton,
#MainMenu {
    display: none !important;
}

.block-container {
    max-width: 1260px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', 'Inter', 'Segoe UI', sans-serif;
}

/* ---------------- Sidebar ---------------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #070D20 0%, #050916 100%);
    border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.2rem;
}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    padding-top: 0.4rem;
}

.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    padding: 0.2rem 0.15rem 1rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    margin-bottom: 0.8rem;
}
.brand-mark {
    width: 44px;
    height: 44px;
    flex: 0 0 44px;
    display: grid;
    place-items: center;
    border-radius: 13px;
    background: linear-gradient(135deg, rgba(34, 211, 238, 0.22), rgba(139, 92, 246, 0.30));
    border: 1px solid rgba(103, 232, 249, 0.45);
    color: #A5F3FC;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1rem;
    box-shadow: 0 0 24px rgba(34, 211, 238, 0.18);
}
.brand-name {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    letter-spacing: 0.13em;
    font-size: 1.02rem;
    color: #F8FAFC;
    line-height: 1.1;
}
.brand-name span { color: var(--cyan-soft); }
.brand-sub {
    font-size: 0.65rem;
    color: #7F93B3;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    margin-top: 4px;
}
.side-caption {
    font-size: 0.66rem;
    letter-spacing: 0.17em;
    text-transform: uppercase;
    color: #6F84A6;
    font-weight: 700;
    margin: 0.7rem 0 0.4rem 0.1rem;
}

/* Sidebar navigation radio buttons */
[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 0.26rem;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    display: flex;
    align-items: center;
    width: 100%;
    padding: 0.55rem 0.65rem;
    border-radius: 11px;
    border: 1px solid transparent;
    transition: background 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(34, 211, 238, 0.06);
    border-color: rgba(34, 211, 238, 0.16);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(90deg, rgba(34, 211, 238, 0.15), rgba(139, 92, 246, 0.11));
    border-color: rgba(34, 211, 238, 0.34);
    box-shadow: inset 3px 0 0 #22D3EE;
}
[data-testid="stSidebar"] [role="radiogroup"] label p {
    font-size: 0.89rem;
    font-weight: 500;
    color: #C3D0E4;
    margin: 0;
    white-space: normal;
    line-height: 1.3;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
    color: #F8FAFC;
    font-weight: 600;
}

.side-hint {
    margin: 0.65rem 0.05rem 0;
    padding: 0.72rem 0.8rem;
    border-radius: 12px;
    border: 1px solid rgba(125, 211, 252, 0.12);
    background: rgba(11, 18, 38, 0.75);
    color: #8FA3C2;
    font-size: 0.77rem;
    line-height: 1.6;
}
.side-hint strong { color: var(--cyan-soft); }

.sidebar-note {
    margin: 0.15rem 0 0.9rem;
    padding: 0.8rem 0.85rem;
    border-radius: 13px;
    border: 1px solid rgba(139, 92, 246, 0.26);
    background: rgba(139, 92, 246, 0.08);
    color: #A9B8D2;
    font-size: 0.77rem;
    line-height: 1.62;
}
.sidebar-note strong { color: #DDD6FE; }
.side-footer {
    margin-top: 0.4rem;
    padding-top: 0.8rem;
    border-top: 1px solid rgba(148, 163, 184, 0.10);
    color: #5F7394;
    font-size: 0.7rem;
    line-height: 1.65;
}

/* ---------------- Shared text and sections ---------------- */
.eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 0.55rem;
    padding: 0.36rem 0.72rem;
    border-radius: 999px;
    border: 1px solid rgba(34, 211, 238, 0.28);
    background: rgba(34, 211, 238, 0.07);
    color: var(--cyan-soft);
    font-size: 0.67rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    line-height: 1.3;
}
.pulse-dot {
    width: 7px;
    height: 7px;
    flex: 0 0 7px;
    border-radius: 50%;
    background: var(--cyan);
    box-shadow: 0 0 0 4px rgba(34, 211, 238, 0.14), 0 0 12px var(--cyan);
}
.section-kicker {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.17em;
    text-transform: uppercase;
    color: var(--cyan-soft);
    margin: 1.55rem 0 0.4rem;
}
.section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(1.45rem, 2.3vw, 1.85rem);
    font-weight: 700;
    color: #F1F5F9;
    letter-spacing: -0.025em;
    line-height: 1.2;
    margin: 0 0 0.35rem;
}
.section-sub {
    color: #8FA3C2;
    font-size: 0.92rem;
    line-height: 1.65;
    margin: 0 0 0.9rem;
    max-width: 820px;
}

/* ---------------- Overview hero ---------------- */
.hero {
    position: relative;
    overflow: hidden;
    padding: 3rem 3rem 2.7rem;
    border-radius: 28px;
    border: 1px solid rgba(125, 211, 252, 0.17);
    background:
        radial-gradient(ellipse at 84% 16%, rgba(139, 92, 246, 0.28), transparent 45%),
        radial-gradient(ellipse at 6% 96%, rgba(34, 211, 238, 0.19), transparent 42%),
        linear-gradient(135deg, rgba(12, 21, 46, 0.97), rgba(6, 11, 27, 0.98));
    box-shadow: 0 26px 70px rgba(2, 6, 23, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.05);
    margin-bottom: 0.4rem;
}
.hero::before {
    content: "";
    position: absolute;
    inset: 0;
    background-image:
        linear-gradient(rgba(125, 211, 252, 0.055) 1px, transparent 1px),
        linear-gradient(90deg, rgba(125, 211, 252, 0.055) 1px, transparent 1px);
    background-size: 42px 42px;
    -webkit-mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.85), transparent 82%);
    mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.85), transparent 82%);
    pointer-events: none;
}
.hero::after {
    content: "|ψ⟩";
    position: absolute;
    right: 2.2rem;
    bottom: -1.5rem;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 11.5rem;
    font-weight: 700;
    color: rgba(125, 211, 252, 0.06);
    line-height: 1;
    pointer-events: none;
}
.hero > * { position: relative; z-index: 1; }
.hero h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2.15rem, 4.3vw, 3.75rem);
    line-height: 1.05;
    margin: 1.15rem 0 1rem;
    color: #F8FAFC;
    font-weight: 700;
    letter-spacing: -0.04em;
    max-width: 860px;
}
.grad-text {
    background: linear-gradient(95deg, #67E8F9 0%, #60A5FA 46%, #C084FC 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}
.hero .lead {
    font-size: 1.04rem;
    line-height: 1.72;
    color: #A9BAD6;
    max-width: 720px;
    margin: 0 0 1.4rem;
}
.chip-row { display: flex; flex-wrap: wrap; gap: 0.55rem; }
.chip {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.38rem 0.72rem;
    border-radius: 999px;
    border: 1px solid rgba(148, 163, 184, 0.17);
    background: rgba(8, 15, 36, 0.62);
    color: #B9C8E0;
    font-size: 0.77rem;
    font-weight: 500;
}
.chip b { color: var(--cyan-soft); font-weight: 600; }

/* ---------------- Page heading ---------------- */
.page-head { margin: 0.35rem 0 1.15rem; }
.page-head h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2rem, 3.5vw, 3rem);
    font-weight: 700;
    letter-spacing: -0.035em;
    line-height: 1.1;
    color: #F8FAFC;
    margin: 0.8rem 0 0.55rem;
}
.page-head p {
    color: #9FB2D0;
    max-width: 770px;
    line-height: 1.72;
    font-size: 0.99rem;
    margin: 0;
}

/* ---------------- Card grids ---------------- */
.card-grid-3 {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
    margin: 0.9rem 0 0.4rem;
}
.path-card {
    position: relative;
    overflow: hidden;
    padding: 1.35rem 1.35rem 1.2rem;
    border-radius: 20px;
    border: 1px solid rgba(125, 211, 252, 0.13);
    background: linear-gradient(160deg, rgba(15, 25, 52, 0.88), rgba(8, 14, 32, 0.92));
    box-shadow: 0 14px 36px rgba(2, 6, 23, 0.32);
    display: flex;
    flex-direction: column;
}
.path-card::before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    width: 100%;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--accent, #22D3EE), transparent);
    opacity: 0.9;
}
.path-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.05rem;
}
.path-num {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.71rem;
    letter-spacing: 0.13em;
    color: #8196B8;
    font-weight: 600;
    text-transform: uppercase;
}
.gate-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 0.22rem 0.55rem;
    border-radius: 8px;
    border: 1px solid color-mix(in srgb, var(--accent, #22D3EE) 42%, transparent);
    background: color-mix(in srgb, var(--accent, #22D3EE) 12%, transparent);
    color: var(--accent, #67E8F9);
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    white-space: nowrap;
}
.path-state {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(1.35rem, 2.1vw, 1.75rem);
    font-weight: 700;
    color: #F8FAFC;
    letter-spacing: -0.025em;
    line-height: 1.25;
    margin-bottom: 0.55rem;
    min-height: 2.3rem;
}
.path-desc {
    color: #93A7C6;
    font-size: 0.87rem;
    line-height: 1.62;
    flex: 1;
}
.path-prob {
    display: flex;
    justify-content: space-between;
    gap: 0.6rem;
    color: #9DB0CD;
    font-size: 0.77rem;
    margin-top: 0.95rem;
    padding-top: 0.75rem;
    border-top: 1px solid rgba(148, 163, 184, 0.12);
}
.path-prob b { font-family: 'Space Grotesk', sans-serif; font-weight: 600; }
.path-prob .zero { color: var(--cyan-soft); }
.path-prob .one { color: var(--violet-soft); }

.info-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
    margin: 0.9rem 0 0.4rem;
}
.info-card {
    padding: 1.15rem 1.15rem 1.1rem;
    border-radius: 18px;
    border: 1px solid rgba(148, 163, 184, 0.11);
    background: linear-gradient(155deg, rgba(14, 24, 50, 0.72), rgba(8, 14, 31, 0.84));
}
.info-icon {
    display: inline-grid;
    place-items: center;
    min-width: 38px;
    height: 38px;
    padding: 0 0.45rem;
    border-radius: 11px;
    background: rgba(34, 211, 238, 0.09);
    border: 1px solid rgba(34, 211, 238, 0.24);
    color: var(--cyan-soft);
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.83rem;
    font-weight: 700;
}
.info-card h3 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #F1F5F9;
    margin: 0.75rem 0 0.35rem;
}
.info-card p {
    color: #8FA3C2;
    font-size: 0.86rem;
    line-height: 1.62;
    margin: 0;
}

/* ---------------- Buttons ---------------- */
.stButton > button {
    border-radius: 12px;
    font-weight: 600;
    min-height: 2.85rem;
    transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(92deg, #0891B2 0%, #2563EB 52%, #7C3AED 100%);
    border: 1px solid rgba(125, 211, 252, 0.48);
    color: #FFFFFF;
    box-shadow: 0 0 26px rgba(34, 211, 238, 0.18), 0 8px 20px rgba(2, 6, 23, 0.35);
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
    transform: translateY(-1px);
    border-color: #67E8F9;
    color: #FFFFFF;
    box-shadow: 0 0 36px rgba(34, 211, 238, 0.32), 0 10px 24px rgba(2, 6, 23, 0.4);
}
.stButton > button[kind="primary"]:focus:not(:active),
.stButton > button[data-testid="stBaseButton-primary"]:focus:not(:active) {
    border-color: #67E8F9;
    color: #FFFFFF;
}
.stButton > button[kind="primary"] p {
    font-weight: 600;
    letter-spacing: 0.01em;
}
/* Let long button labels wrap on narrow screens instead of showing "...". */
.stButton > button .stMarkdownEllipsis,
.stButton > button p {
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
}

/* ---------------- Result summary ---------------- */
.result-shell {
    display: grid;
    grid-template-columns: minmax(0, 1.05fr) minmax(0, 2fr);
    gap: 0.9rem;
    align-items: stretch;
    margin: 0.95rem 0 1rem;
}
.state-card {
    position: relative;
    overflow: hidden;
    padding: 1.25rem 1.3rem 1.15rem;
    border-radius: 20px;
    border: 1px solid rgba(125, 211, 252, 0.17);
    background:
        radial-gradient(circle at 95% 5%, color-mix(in srgb, var(--accent, #22D3EE) 20%, transparent), transparent 52%),
        linear-gradient(155deg, rgba(15, 26, 56, 0.94), rgba(7, 13, 30, 0.95));
    box-shadow: 0 16px 40px rgba(2, 6, 23, 0.30);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.state-card::before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    width: 100%;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--accent, #22D3EE), transparent);
}
.mini-label {
    font-size: 0.64rem;
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #8095B6;
}
.state-symbol {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2.1rem, 3.5vw, 3.1rem);
    font-weight: 700;
    color: #F8FAFC;
    line-height: 1.12;
    letter-spacing: -0.035em;
    margin: 0.45rem 0 0.3rem;
    overflow-wrap: anywhere;
}
.state-numeric {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--cyan-soft);
    font-size: 0.93rem;
    line-height: 1.5;
    overflow-wrap: anywhere;
}
.run-meta {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-top: 0.95rem;
    padding-top: 0.7rem;
    border-top: 1px solid rgba(148, 163, 184, 0.11);
    color: #7F94B5;
    font-size: 0.73rem;
    line-height: 1.45;
}
.run-dot {
    width: 6px;
    height: 6px;
    flex: 0 0 6px;
    border-radius: 50%;
    background: var(--cyan);
    box-shadow: 0 0 10px rgba(34, 211, 238, 0.8);
}
.metric-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.8rem;
}
.st-key-repeat_result_panel .metric-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
}
.metric-card {
    min-width: 0;
    padding: 1.15rem 0.95rem 1rem;
    border-radius: 18px;
    border: 1px solid rgba(148, 163, 184, 0.12);
    background: linear-gradient(160deg, rgba(13, 23, 48, 0.82), rgba(7, 13, 29, 0.90));
    box-shadow: 0 12px 30px rgba(2, 6, 23, 0.24);
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.metric-label {
    font-size: 0.63rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #8196B8;
    line-height: 1.4;
}
.metric-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(1.45rem, 2.35vw, 2rem);
    font-weight: 700;
    letter-spacing: -0.035em;
    line-height: 1.15;
    margin: 0.4rem 0 0.3rem;
    white-space: nowrap;
}
.metric-value.cyan { color: var(--cyan-soft); }
.metric-value.violet { color: var(--violet-soft); }
.metric-value.white { color: #F8FAFC; }
.metric-sub {
    font-size: 0.69rem;
    line-height: 1.4;
    color: #7186A6;
}

/* ---------------- Flow strip and collapse cards ---------------- */
.flow-strip {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.55rem;
    padding: 0.8rem 1.0rem;
    border: 1px solid rgba(125, 211, 252, 0.13);
    border-radius: 16px;
    background: rgba(9, 16, 36, 0.72);
    margin: 0 0 0.95rem;
}
.flow-label {
    font-size: 0.64rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #7488A8;
    font-weight: 700;
    margin-right: 0.3rem;
}
.flow-state {
    font-family: 'Space Grotesk', sans-serif;
    color: #E6EEFB;
    font-size: 0.96rem;
    font-weight: 600;
}
.flow-gate {
    padding: 0.24rem 0.6rem;
    border-radius: 9px;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 0.8rem;
    color: #A5F3FC;
    background: rgba(34, 211, 238, 0.10);
    border: 1px solid rgba(34, 211, 238, 0.30);
    white-space: nowrap;
}
.flow-gate.measure {
    color: #DDD6FE;
    background: rgba(139, 92, 246, 0.11);
    border-color: rgba(167, 139, 250, 0.32);
}
.flow-arrow { color: #64748B; font-size: 0.95rem; }

.collapse-row {
    display: flex;
    align-items: stretch;
    gap: 0.75rem;
    margin: 0 0 1rem;
}
.collapse-card {
    flex: 1;
    min-width: 0;
    padding: 1rem 1.1rem;
    border-radius: 17px;
    border: 1px solid rgba(34, 211, 238, 0.20);
    background: linear-gradient(150deg, rgba(12, 32, 58, 0.78), rgba(7, 14, 31, 0.88));
}
.collapse-card.violet {
    border-color: rgba(167, 139, 250, 0.24);
    background: linear-gradient(150deg, rgba(31, 24, 64, 0.76), rgba(8, 13, 30, 0.88));
}
.collapse-state {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.24rem;
    font-weight: 700;
    color: #F8FAFC;
    letter-spacing: -0.02em;
    margin: 0.35rem 0 0.25rem;
}
.collapse-note {
    color: #8FA3C2;
    font-size: 0.8rem;
    line-height: 1.55;
}
.collapse-arrow {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 0.2rem;
    min-width: 72px;
    color: var(--cyan-soft);
    font-size: 1.35rem;
    line-height: 1;
}
.collapse-arrow span {
    font-size: 0.62rem;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    color: #7F94B5;
    font-weight: 700;
}

/* ---------------- Panels (containers created with key=...) ---------------- */
.st-key-circuit_panel,
.st-key-chart_panel,
.st-key-compare_chart_panel,
.st-key-table_panel {
    background: linear-gradient(160deg, rgba(13, 23, 48, 0.84), rgba(7, 13, 30, 0.92));
    border: 1px solid rgba(125, 211, 252, 0.13);
    border-radius: 20px;
    padding: 1.1rem 1.15rem 1.0rem;
    box-shadow: 0 16px 40px rgba(2, 6, 23, 0.28);
}
.panel-kicker {
    font-size: 0.63rem;
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--cyan-soft);
    margin-bottom: 0.25rem;
}
.panel-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.08rem;
    font-weight: 600;
    color: #F1F5F9;
    letter-spacing: -0.015em;
    line-height: 1.3;
    margin-bottom: 0.22rem;
}
.panel-sub {
    color: #8196B8;
    font-size: 0.8rem;
    line-height: 1.55;
    margin-bottom: 0.65rem;
}
[data-testid="stImage"] img {
    border-radius: 12px;
    display: block;
}

/* ---------------- Compare cards and table ---------------- */
.compare-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
    margin: 0.9rem 0 1.1rem;
}
.compare-card {
    position: relative;
    overflow: hidden;
    padding: 1.2rem 1.2rem 1.1rem;
    border-radius: 20px;
    border: 1px solid rgba(125, 211, 252, 0.13);
    background: linear-gradient(160deg, rgba(15, 25, 52, 0.88), rgba(8, 14, 32, 0.92));
    box-shadow: 0 14px 36px rgba(2, 6, 23, 0.28);
}
.compare-card::before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    width: 100%;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--accent, #22D3EE), transparent);
}
.compare-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.7rem;
}
.compare-state {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(1.35rem, 2vw, 1.72rem);
    font-weight: 700;
    color: #F8FAFC;
    letter-spacing: -0.025em;
    line-height: 1.25;
    margin-bottom: 0.25rem;
    min-height: 2.2rem;
}
.compare-gate-note {
    color: #879BBA;
    font-size: 0.8rem;
    line-height: 1.5;
    margin-bottom: 0.9rem;
    min-height: 2.4rem;
}
.prob-row { margin-bottom: 0.62rem; }
.prob-label {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    color: #A9BAD6;
    font-size: 0.78rem;
    margin-bottom: 0.3rem;
}
.prob-label span:last-child {
    font-family: 'Space Grotesk', sans-serif;
    color: #F1F5F9;
    font-weight: 600;
}
.prob-track {
    height: 8px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.12);
    overflow: hidden;
}
.prob-fill { height: 100%; border-radius: inherit; }
.fill-cyan {
    background: linear-gradient(90deg, #0891B2, #22D3EE);
    box-shadow: 0 0 12px rgba(34, 211, 238, 0.35);
}
.fill-violet {
    background: linear-gradient(90deg, #6D28D9, #A78BFA);
    box-shadow: 0 0 12px rgba(139, 92, 246, 0.35);
}
.count-line {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.35rem 0.7rem;
    margin-top: 0.85rem;
    padding-top: 0.7rem;
    border-top: 1px solid rgba(148, 163, 184, 0.11);
    color: #8FA3C2;
    font-size: 0.75rem;
}
.count-line b {
    font-family: 'Space Grotesk', sans-serif;
    color: #E6EEFB;
    font-weight: 600;
}
.count-line .shots {
    margin-left: auto;
    color: #6F84A6;
    white-space: nowrap;
}

.table-scroll {
    width: 100%;
    overflow-x: auto;
    margin-top: 0.75rem;
    border: 1px solid rgba(125, 211, 252, 0.12);
    border-radius: 16px;
}
.data-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.86rem;
    white-space: nowrap;
}
.data-table th {
    background: rgba(15, 25, 52, 0.96);
    color: #8FA3C2;
    font-size: 0.64rem;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    text-align: left;
    font-weight: 700;
    padding: 0.82rem 0.9rem;
    border-bottom: 1px solid rgba(125, 211, 252, 0.12);
}
.data-table td {
    padding: 0.82rem 0.9rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.08);
    color: #D7E3F4;
    background: rgba(8, 14, 31, 0.55);
}
.data-table tr:last-child td { border-bottom: none; }
.data-table .num {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
}
.data-table .cyan { color: var(--cyan-soft); }
.data-table .violet { color: var(--violet-soft); }
.data-table .state-cell {
    font-family: 'Space Grotesk', sans-serif;
    color: #F1F5F9;
}

/* ---------------- Callouts, notes, errors ---------------- */
.callout {
    display: flex;
    gap: 0.9rem;
    align-items: flex-start;
    padding: 1rem 1.15rem;
    border-radius: 16px;
    background: linear-gradient(90deg, rgba(34, 211, 238, 0.08), rgba(139, 92, 246, 0.06));
    border: 1px solid rgba(34, 211, 238, 0.18);
    color: #A9BAD6;
    font-size: 0.88rem;
    line-height: 1.68;
    margin: 1rem 0 0;
}
.callout strong { color: #E6EEFB; }
.callout-badge {
    flex: 0 0 auto;
    margin-top: 0.1rem;
    padding: 0.24rem 0.5rem;
    border-radius: 7px;
    background: rgba(34, 211, 238, 0.12);
    border: 1px solid rgba(34, 211, 238, 0.26);
    color: var(--cyan-soft);
    font-size: 0.61rem;
    font-weight: 700;
    letter-spacing: 0.11em;
    white-space: nowrap;
}
.run-note {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    padding: 0.82rem 1rem;
    border-radius: 14px;
    border: 1px solid rgba(125, 211, 252, 0.13);
    background: rgba(9, 16, 36, 0.72);
    color: #9DB0CD;
    font-size: 0.84rem;
    line-height: 1.55;
    min-height: 2.85rem;
}
.run-note strong { color: #E6EEFB; }

.error-shell {
    padding: 2rem;
    border-radius: 22px;
    border: 1px solid rgba(248, 113, 113, 0.28);
    background: linear-gradient(150deg, rgba(40, 18, 34, 0.86), rgba(8, 13, 30, 0.92));
    margin-bottom: 1rem;
}
.error-shell h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(1.7rem, 3vw, 2.4rem);
    color: #F8FAFC;
    margin: 0.8rem 0 0.5rem;
}
.error-shell p {
    color: #C6D2E4;
    line-height: 1.7;
    max-width: 760px;
    margin: 0;
}

/* ---------------- Lesson cards ---------------- */
.lesson-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.95rem;
    margin-top: 0.85rem;
}
.lesson-card {
    position: relative;
    padding: 1.2rem 1.25rem 1.15rem;
    border-radius: 18px;
    border: 1px solid rgba(148, 163, 184, 0.12);
    background: linear-gradient(155deg, rgba(14, 24, 50, 0.74), rgba(8, 14, 31, 0.84));
}
.lesson-card:last-child:nth-child(odd) {
    grid-column: 1 / -1;
}
.lesson-kicker {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 0.45rem;
}
.lesson-num {
    display: inline-grid;
    place-items: center;
    flex: 0 0 auto;
    min-width: 27px;
    height: 27px;
    padding: 0 0.35rem;
    border-radius: 8px;
    background: rgba(34, 211, 238, 0.10);
    border: 1px solid rgba(34, 211, 238, 0.24);
    color: var(--cyan-soft);
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.7rem;
    font-weight: 700;
}
.lesson-card h3 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.02rem;
    font-weight: 600;
    color: #F1F5F9;
    letter-spacing: -0.01em;
    margin: 0;
    line-height: 1.35;
}
.lesson-card p {
    margin: 0.15rem 0 0;
    color: #9BAFCC;
    font-size: 0.9rem;
    line-height: 1.72;
}
.lesson-card code {
    color: #A5F3FC;
    background: rgba(34, 211, 238, 0.08);
    border: 1px solid rgba(34, 211, 238, 0.14);
    border-radius: 6px;
    padding: 0.04rem 0.32rem;
    font-family: 'Space Grotesk', Consolas, monospace;
    font-size: 0.88em;
    white-space: nowrap;
}

/* ---------------- Streamlit messages and expanders ---------------- */
[data-testid="stAlert"] {
    border-radius: 14px;
    border: 1px solid rgba(125, 211, 252, 0.16);
    background: rgba(11, 20, 42, 0.88);
    color: #C6D6EB;
}
[data-testid="stExpander"] {
    border-radius: 14px;
    border: 1px solid rgba(125, 211, 252, 0.13);
    background: rgba(9, 16, 36, 0.65);
    overflow: hidden;
}
[data-testid="stExpander"] summary {
    color: #C6D6EB;
    font-size: 0.88rem;
}
[data-testid="stSpinner"] {
    color: #A5F3FC;
}

/* ---------------- Responsive layout ---------------- */
@media (max-width: 1120px) {
    .info-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .card-grid-3 { grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); }
    .compare-grid { grid-template-columns: 1fr; }
    .result-shell { grid-template-columns: 1fr; }
    .metric-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}
@media (max-width: 760px) {
    .block-container { padding: 1rem 0.9rem 2.5rem; }
    .hero { padding: 1.8rem 1.35rem 1.7rem; border-radius: 22px; }
    .hero::after { font-size: 7rem; right: 0.8rem; bottom: -0.8rem; }
    .hero .lead { font-size: 0.96rem; }
    .page-head h1 { font-size: 2rem; }
    .info-grid, .lesson-grid { grid-template-columns: 1fr; }
    .lesson-card:last-child:nth-child(odd) { grid-column: auto; }
    .metric-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .collapse-row { flex-direction: column; }
    .collapse-arrow { flex-direction: row; min-width: 0; padding: 0.15rem 0; }
    .collapse-arrow span { transform: none; }
    .callout { flex-direction: column; gap: 0.55rem; }
    .flow-strip { gap: 0.45rem; padding: 0.75rem 0.85rem; }
}
</style>
"""


# ---------------------------------------------------------------------------
# Small HTML helpers (all text is program data, never user input)
# ---------------------------------------------------------------------------
def render_html(markup: str) -> None:
    """Render trusted HTML markup inside Streamlit."""
    st.markdown(markup, unsafe_allow_html=True)


def html_error_details(exc: BaseException) -> str:
    """Return a formatted traceback string for an expander."""
    return "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))


def page_header(eyebrow: str, title: str, intro: str) -> None:
    """Show the heading block at the top of an inner page."""
    render_html(
        f'<div class="page-head">'
        f'<div class="eyebrow"><span class="pulse-dot"></span>{html.escape(eyebrow)}</div>'
        f"<h1>{html.escape(title)}</h1>"
        f"<p>{html.escape(intro)}</p>"
        f"</div>"
    )


def flow_strip(meta: dict) -> str:
    """Return an HTML strip that shows the state change as a simple flow."""
    outcome = ""
    if meta.get("flow_outcome"):
        outcome = (
            f'<span class="flow-arrow">→</span>'
            f'<span class="flow-state">{html.escape(meta["flow_outcome"])}</span>'
        )
    return (
        '<div class="flow-strip">'
        '<span class="flow-label">Circuit flow</span>'
        '<span class="flow-state">|0⟩</span>'
        '<span class="flow-arrow">→</span>'
        f'<span class="flow-gate">{html.escape(meta["flow_gate"])}</span>'
        '<span class="flow-arrow">→</span>'
        f'<span class="flow-state">{html.escape(meta["state"])}</span>'
        '<span class="flow-arrow">→</span>'
        '<span class="flow-gate measure">Measure</span>'
        f"{outcome}"
        "</div>"
    )


def result_band(result: ExperimentResult, meta: dict) -> None:
    """Show the statevector state, ideal probabilities and measured counts."""
    p_zero = result.probabilities["0"] * 100
    p_one = result.probabilities["1"] * 100
    measured = result.measured_probabilities()
    c_zero = result.counts["0"]
    c_one = result.counts["1"]

    render_html(
        '<div class="result-shell">'
        f'<div class="state-card" style="--accent: {meta["accent"]};">'
        '<div>'
        '<div class="mini-label">State from the Aer statevector</div>'
        f'<div class="state-symbol">{html.escape(result.symbolic_state)}</div>'
        f'<div class="state-numeric">{html.escape(result.state_label())}</div>'
        "</div>"
        '<div class="run-meta"><span class="run-dot"></span>'
        f"Simulated on Qiskit Aer · {result.shots:,} shots · no real quantum hardware"
        "</div>"
        "</div>"
        '<div class="metric-grid">'
        '<div class="metric-card">'
        '<div class="metric-label">P(|0⟩) · ideal</div>'
        f'<div class="metric-value cyan">{p_zero:.1f}%</div>'
        '<div class="metric-sub">From the statevector</div>'
        "</div>"
        '<div class="metric-card">'
        '<div class="metric-label">P(|1⟩) · ideal</div>'
        f'<div class="metric-value violet">{p_one:.1f}%</div>'
        '<div class="metric-sub">From the statevector</div>'
        "</div>"
        '<div class="metric-card">'
        '<div class="metric-label">Measured 0</div>'
        f'<div class="metric-value white">{c_zero:,}</div>'
        f'<div class="metric-sub">{measured["0"] * 100:.1f}% of shots</div>'
        "</div>"
        '<div class="metric-card">'
        '<div class="metric-label">Measured 1</div>'
        f'<div class="metric-value white">{c_one:,}</div>'
        f'<div class="metric-sub">{measured["1"] * 100:.1f}% of shots</div>'
        "</div>"
        "</div>"
        "</div>"
    )


def lessons_section(lessons: list[tuple[str, str]]) -> None:
    """Show the five beginner-friendly explanation cards."""
    cards = []
    for index, (heading, body) in enumerate(lessons, start=1):
        cards.append(
            '<div class="lesson-card">'
            '<div class="lesson-kicker">'
            f'<span class="lesson-num">{index:02d}</span>'
            f"<h3>{html.escape(heading)}</h3>"
            "</div>"
            f"<p>{body}</p>"
            "</div>"
        )

    render_html(
        '<div class="section-kicker">Beginner-friendly explanation</div>'
        '<h2 class="section-title">What just happened?</h2>'
        '<p class="section-sub">Five short answers explain the idea, the gate, the '
        "expected result and what the numbers mean.</p>"
        f'<div class="lesson-grid">{"".join(cards)}</div>'
    )


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------
def show_circuit_image(circuit) -> None:
    """Show Qiskit's circuit diagram, with a text fallback if drawing fails."""
    try:
        png = figure_to_png(circuit_figure(circuit))
        st.image(png, width="stretch")
    except Exception:
        st.caption("The graphic diagram is not available. Here is the text circuit:")
        st.code(circuit.draw(output="text"), language=None)


def show_error_details(exc: BaseException) -> None:
    """Show a compact error message with technical details in an expander."""
    with st.expander("Technical details"):
        st.code(html_error_details(exc), language="text")


def render_run_error(exc: BaseException) -> None:
    """Show a friendly message when an experiment fails."""
    st.error(
        "The quantum experiment could not finish. Check that all packages are "
        "installed, then try again. The technical details are below."
    )
    show_error_details(exc)


def render_result_visuals(result: ExperimentResult, meta: dict) -> None:
    """Show the circuit diagram and the measurement histogram side by side."""
    left, right = st.columns(2, gap="medium")

    with left:
        with st.container(key="circuit_panel"):
            render_html(
                '<div class="panel-kicker">Quantum circuit</div>'
                '<div class="panel-title">Gate + measurement</div>'
                f'<div class="panel-sub">{html.escape(meta["circuit_sub"])}</div>'
            )
            show_circuit_image(result.circuit)

    with right:
        with st.container(key="chart_panel"):
            render_html(
                '<div class="panel-kicker">Measurement histogram</div>'
                '<div class="panel-title">Counts from your run</div>'
                f'<div class="panel-sub">{html.escape(meta["chart_sub"])}</div>'
            )
            try:
                png = figure_to_png(histogram_figure(result))
                st.image(png, width="stretch")
            except Exception as exc:
                st.warning(
                    "The histogram could not be drawn. The counts are still shown "
                    "in the result cards above."
                )
                show_error_details(exc)


# ---------------------------------------------------------------------------
# Results in the session
# ---------------------------------------------------------------------------
def stored_results() -> dict[str, ExperimentResult]:
    """Return the results dictionary kept in Streamlit's session state."""
    if "results" not in st.session_state:
        st.session_state.results = {}
    return st.session_state.results


def get_result_or_run(
    key: str, shots: int, force_run: bool = False
) -> tuple[ExperimentResult | None, BaseException | None]:
    """Return a stored result, or run the experiment when needed.

    A new run is made when force_run is True. If the simulation fails, the
    existing stored result is left unchanged.
    """
    results = stored_results()
    if not force_run and key in results:
        return results[key], None

    try:
        result = run_experiment(key, shots)
    except Exception as exc:  # Show the error in the interface, not a crash.
        return None, exc

    results[key] = result
    return result, None


def maybe_show_shots_hint(result: ExperimentResult, selected_shots: int) -> None:
    """Tell the user when the stored result used a different shot count."""
    if result.shots != selected_shots:
        st.info(
            f"This stored result used {result.shots:,} shots. Click the button to run "
            f"again with the {selected_shots:,} shots selected in the sidebar."
        )


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def render_overview(shots: int) -> None:
    """Landing page with the project summary and learning path."""
    render_html(
        '<div class="hero">'
        '<div class="eyebrow"><span class="pulse-dot"></span>'
        "Quantum Computing Internship · Beginner Level</div>"
        '<h1>Representing Qubit States '
        '<span class="grad-text">&amp; Measurement Basics</span></h1>'
        '<p class="lead">Build a real Qiskit circuit, change one qubit with quantum '
        "gates, and see how superposition turns into a 0 or 1 when you measure it.</p>"
        '<div class="chip-row">'
        '<span class="chip"><b>1</b> qubit</span>'
        '<span class="chip"><b>3</b> experiments</span>'
        '<span class="chip"><b>1,024</b> shots by default</span>'
        '<span class="chip"><b>100%</b> local simulation</span>'
        "</div>"
        "</div>"
    )

    render_html(
        '<div class="section-kicker">Three short experiments</div>'
        '<h2 class="section-title">Follow one qubit through three states</h2>'
        '<p class="section-sub">Start with a known state. Flip it. Then place it in '
        "superposition. Each card shows what you will see before you run it.</p>"
        '<div class="card-grid-3">'
        # Card 01
        '<div class="path-card" style="--accent: #22D3EE;">'
        '<div class="path-top"><span class="path-num">01 · Initial state</span>'
        '<span class="gate-pill">START</span></div>'
        '<div class="path-state">|0⟩</div>'
        '<div class="path-desc">Meet the starting state of every Qiskit qubit. '
        "No gate is applied here.</div>"
        '<div class="path-prob"><span>P(|0⟩) <b class="zero">100%</b></span>'
        '<span>P(|1⟩) <b class="one">0%</b></span></div>'
        "</div>"
        # Card 02
        '<div class="path-card" style="--accent: #A78BFA;">'
        '<div class="path-top"><span class="path-num">02 · Pauli-X gate</span>'
        '<span class="gate-pill">X</span></div>'
        '<div class="path-state">|0⟩ → |1⟩</div>'
        '<div class="path-desc">Flip the qubit with the quantum NOT gate and '
        "measure a certain 1.</div>"
        '<div class="path-prob"><span>P(|0⟩) <b class="zero">0%</b></span>'
        '<span>P(|1⟩) <b class="one">100%</b></span></div>'
        "</div>"
        # Card 03
        '<div class="path-card" style="--accent: #818CF8;">'
        '<div class="path-top"><span class="path-num">03 · Hadamard gate</span>'
        '<span class="gate-pill">H</span></div>'
        '<div class="path-state">|0⟩ → (|0⟩ + |1⟩)/√2</div>'
        '<div class="path-desc">Create an equal superposition and see measurement '
        "choose 0 or 1.</div>"
        '<div class="path-prob"><span>P(|0⟩) <b class="zero">50%</b></span>'
        '<span>P(|1⟩) <b class="one">50%</b></span></div>'
        "</div>"
        "</div>"
    )

    render_html(
        '<div class="section-kicker">What you will learn</div>'
        '<h2 class="section-title">Four ideas, one qubit</h2>'
        '<div class="info-grid">'
        '<div class="info-card"><span class="info-icon">|0⟩</span>'
        "<h3>Qubit states</h3><p>A qubit is a quantum bit. It can be in |0⟩, in "
        "|1⟩, or in a blend of both.</p></div>"
        '<div class="info-card"><span class="info-icon">X</span>'
        "<h3>Quantum gates</h3><p>Gates change a qubit state. The X gate flips the "
        "bit. Hadamard creates superposition.</p></div>"
        '<div class="info-card"><span class="info-icon">H</span>'
        "<h3>Superposition</h3><p>In superposition, both outcomes have an "
        "amplitude. Squaring it gives the probability.</p></div>"
        '<div class="info-card"><span class="info-icon">M</span>'
        "<h3>Measurement</h3><p>Measurement returns one classical bit and "
        "collapses the state. Many shots reveal the pattern.</p></div>"
        "</div>"
    )

    render_html(
        '<div class="callout"><span class="callout-badge">HOW IT WORKS</span>'
        "<div>Each experiment builds a real Qiskit circuit and runs it on the local "
        "Qiskit Aer simulator. The app reads the statevector, uses the Born rule "
        "for probabilities, then measures the circuit for <strong>"
        f"{shots:,} shots</strong>. Every number is simulated. No real quantum "
        "hardware is used. Pick a page in the sidebar to begin.</div></div>"
    )


def render_experiment_page(experiment: str, selected_shots: int) -> None:
    """Render an experiment page with a run button, results and lessons."""
    meta = EXPERIMENT_META[experiment]
    page_header(meta["eyebrow"], meta["title"], meta["intro"])

    clicked = st.button(
        f"{meta['button']} · {selected_shots:,} shots",
        key=f"run_{experiment}",
        type="primary",
        width="stretch",
        wrap=True,
    )

    if clicked:
        with st.spinner("Running the quantum circuit on Qiskit Aer..."):
            result, error = get_result_or_run(experiment, selected_shots, force_run=True)
        if error is None and result is not None:
            st.toast(f"{result.title} finished with {result.shots:,} simulated shots.")
    else:
        result, error = get_result_or_run(experiment, selected_shots)

    if error is not None:
        render_run_error(error)
        return

    if result is None:  # Defensive check; normally result or error is set.
        st.error("No result is available. Try running the experiment again.")
        return

    maybe_show_shots_hint(result, selected_shots)
    result_band(result, meta)
    render_html(flow_strip(meta))
    render_result_visuals(result, meta)
    lessons_section(LESSONS[experiment])


def render_measurement_page(selected_shots: int) -> None:
    """Render the measurement lab, which measures the Hadamard state."""
    meta = EXPERIMENT_META["measurement"]
    page_header(meta["eyebrow"], meta["title"], meta["intro"])

    clicked = st.button(
        f"{meta['button']} · {selected_shots:,} shots",
        key="run_measurement",
        type="primary",
        width="stretch",
        wrap=True,
    )

    if clicked:
        with st.spinner("Preparing H and measuring the qubit on Qiskit Aer..."):
            result, error = get_result_or_run("h_gate", selected_shots, force_run=True)
        if error is None and result is not None:
            st.toast(f"Measurement complete: {result.shots:,} simulated shots.")
    else:
        result, error = get_result_or_run("h_gate", selected_shots)

    if error is not None:
        render_run_error(error)
        return

    if result is None:
        st.error("No measurement result is available. Try running the experiment again.")
        return

    maybe_show_shots_hint(result, selected_shots)

    # Explain collapse before showing the numbers.
    render_html(
        '<div class="collapse-row">'
        '<div class="collapse-card">'
        '<div class="mini-label">Before measurement</div>'
        '<div class="collapse-state">(|0⟩ + |1⟩) / √2</div>'
        '<div class="collapse-note">The H gate puts the qubit in an equal '
        "superposition. Both outcomes are possible.</div>"
        "</div>"
        '<div class="collapse-arrow">→<span>measure</span></div>'
        '<div class="collapse-card violet">'
        '<div class="mini-label">After one shot</div>'
        '<div class="collapse-state">0 or 1</div>'
        '<div class="collapse-note">The superposition collapses to one classical '
        "bit. We never see both outcomes in the same shot.</div>"
        "</div>"
        "</div>"
    )

    result_band(result, meta)
    render_html(flow_strip(meta))
    render_result_visuals(result, meta)
    render_repeat_measurement_section(selected_shots)
    render_reset_vs_no_reset_section(selected_shots)
    render_weighted_coin_section(selected_shots)
    lessons_section(LESSONS["measurement"])


def render_repeat_measurement_section(selected_shots: int) -> None:
    """Show handbook step 3: measure the collapsed qubit a second time."""
    render_html(
        '<div class="section-kicker">Post-measurement state</div>'
        '<h2 class="section-title">Measure again without re-preparing</h2>'
        '<p class="section-sub">This circuit applies H once, then measures the '
        "same qubit twice. The first measurement collapses the superposition. "
        "The second measurement reads the already-collapsed qubit.</p>"
    )

    clicked = st.button(
        f"Measure the same qubit twice · {selected_shots:,} shots",
        key="run_repeat_measurement",
        type="primary",
        width="stretch",
        wrap=True,
    )

    repeat = st.session_state.get("repeat_result")
    error: BaseException | None = None
    if clicked:
        with st.spinner("Measuring the same qubit twice on Qiskit Aer..."):
            try:
                repeat = run_repeat_measurement(selected_shots)
                st.session_state.repeat_result = repeat
                st.toast(
                    f"Repeat measurement finished with {repeat.shots:,} simulated shots."
                )
            except Exception as exc:  # Show the error in the interface, not a crash.
                error = exc
    elif repeat is None:
        try:
            repeat = run_repeat_measurement(selected_shots)
            st.session_state.repeat_result = repeat
        except Exception as exc:
            error = exc

    if error is not None:
        render_run_error(error)
        return
    if repeat is None:  # Defensive check; normally repeat or error is set.
        st.error("No repeat-measurement result is available. Try again.")
        return

    if repeat.shots != selected_shots:
        st.info(
            f"This stored result used {repeat.shots:,} shots. Click the button to "
            f"run again with the {selected_shots:,} shots selected in the sidebar."
        )

    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(key="repeat_circuit_panel"):
            render_html(
                '<div class="panel-kicker">Quantum circuit</div>'
                '<div class="panel-title">H, measure, measure</div>'
                '<div class="panel-sub">The same qubit is measured twice and '
                "stored in two classical bits.</div>"
            )
            show_circuit_image(repeat.circuit)

    with right:
        with st.container(key="repeat_result_panel"):
            render_html(
                '<div class="panel-kicker">Measured pairs</div>'
                '<div class="panel-title">Counts from your run</div>'
                '<div class="panel-sub">Each shot records the first and second '
                "measurement as a two-bit pair.</div>"
                '<div class="metric-grid">'
                '<div class="metric-card">'
                '<div class="metric-label">Both measurements 0</div>'
                f'<div class="metric-value cyan">{repeat.counts["00"]:,}</div>'
                f'<div class="metric-sub">{repeat.counts["00"] / repeat.shots * 100:.1f}% of shots</div>'
                "</div>"
                '<div class="metric-card">'
                '<div class="metric-label">Both measurements 1</div>'
                f'<div class="metric-value violet">{repeat.counts["11"]:,}</div>'
                f'<div class="metric-sub">{repeat.counts["11"] / repeat.shots * 100:.1f}% of shots</div>'
                "</div>"
                "</div>"
                f'<div class="panel-sub">Mismatched shots (01 or 10): <strong>{repeat.mismatches}</strong></div>'
            )

    render_html(
        '<div class="callout"><span class="callout-badge">WHAT IT MEANS</span>'
        "<div>The first measurement collapses the superposition to 0 or 1. "
        "The second measurement acts on that collapsed qubit, so it repeats the "
        "same bit. Only the <strong>00</strong> and <strong>11</strong> pairs "
        "appear. The 50/50 split across shots still matches the H probabilities, "
        "because every shot prepares a new superposition.</div></div>"
    )


def render_reset_vs_no_reset_section(selected_shots: int) -> None:
    """Mini-project: compare measuring twice without vs. with reset + re-applying H."""
    render_html(
        '<div class="section-kicker">Mini-project 1</div>'
        '<h2 class="section-title">Reset vs. no-reset repeat measurement</h2>'
        '<p class="section-sub">Compare measuring twice in a row <strong>without</strong> '
        're-applying H against resetting and <strong>re-applying H</strong> between measurements.</p>'
    )

    clicked = st.button(
        f"Compare reset vs. no-reset · {selected_shots:,} shots each",
        key="run_reset_compare",
        type="primary",
        width="stretch",
        wrap=True,
    )

    no_reset = st.session_state.get("repeat_result")
    with_reset = st.session_state.get("reset_repeat_result")
    error: BaseException | None = None
    if clicked or no_reset is None or with_reset is None:
        with st.spinner("Running reset vs. no-reset comparison on Qiskit Aer..."):
            try:
                no_reset = run_repeat_measurement(selected_shots)
                with_reset = run_reset_repeat_measurement(selected_shots)
                st.session_state.repeat_result = no_reset
                st.session_state.reset_repeat_result = with_reset
            except Exception as exc:
                error = exc

    if error is not None:
        render_run_error(error)
        return
    if no_reset is None or with_reset is None:
        return

    st.image(figure_to_png(reset_vs_no_reset_figure(no_reset, with_reset)), width="stretch")

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.caption("No reset circuit: `H → M → M` (0 mismatches)")
        show_circuit_image(no_reset.circuit)
    with c2:
        st.caption("Reset + re-apply H circuit: `H → M → reset → H → M` (~50% mismatches)")
        show_circuit_image(with_reset.circuit)

    render_html(
        '<div class="callout"><span class="callout-badge">RESULT</span>'
        f'<div>Without reset, mismatches = <strong>{no_reset.mismatches:,}</strong> (always 00 or 11). '
        f'With reset + re-applying H, mismatches = <strong>{with_reset.mismatches:,}</strong> '
        f'({with_reset.mismatches / with_reset.shots * 100:.1f}% of shots), because the second measurement '
        "samples a brand-new 50/50 superposition.</div></div>"
    )


def render_weighted_coin_section(selected_shots: int) -> None:
    """Mini-project: weighted coin using RY(theta) rotation angle."""
    render_html(
        '<div class="section-kicker">Mini-project 2</div>'
        '<h2 class="section-title">Weighted coin via RY(θ) rotation angle</h2>'
        '<p class="section-sub">Use an <code>RY(θ)</code> rotation gate instead of <code>H</code> '
        "to bias the qubit, then compare simulated shot frequencies against squared amplitudes "
        "<code>cos²(θ/2)</code> and <code>sin²(θ/2)</code>.</p>"
    )

    angle_deg = st.slider(
        "RY(θ) rotation angle (degrees)",
        min_value=0,
        max_value=180,
        value=60,
        step=15,
        key="ry_angle_deg",
    )
    run_btn = st.button(
        f"Run weighted coin RY({angle_deg}°) · {selected_shots:,} shots",
        key="run_weighted_coin_btn",
        type="primary",
        width="stretch",
        wrap=True,
    )

    state_key = "weighted_coin_result"
    wc = st.session_state.get(state_key)
    error: BaseException | None = None
    if run_btn or wc is None or st.session_state.get("weighted_coin_angle") != angle_deg:
        with st.spinner(f"Simulating RY({angle_deg}°) on Qiskit Aer..."):
            try:
                wc = run_weighted_coin(math.radians(angle_deg), selected_shots)
                st.session_state[state_key] = wc
                st.session_state["weighted_coin_angle"] = angle_deg
            except Exception as exc:
                error = exc

    if error is not None:
        render_run_error(error)
        return
    if wc is None:
        return

    left, right = st.columns(2, gap="medium")
    with left:
        st.image(figure_to_png(histogram_figure(wc)), width="stretch")
        show_circuit_image(wc.circuit)
    with right:
        sweep_rows = st.session_state.get("weighted_coin_sweep_rows")
        if sweep_rows is None or run_btn:
            sweep_rows = sweep_weighted_coin(shots=selected_shots)
            st.session_state["weighted_coin_sweep_rows"] = sweep_rows
        st.image(figure_to_png(weighted_coin_sweep_figure(sweep_rows)), width="stretch")
        measured = wc.measured_probabilities()
        render_html(
            '<div class="callout"><span class="callout-badge">BORN RULE CHECK</span>'
            f"<div>Statevector: <strong>{wc.state_label()}</strong> · "
            f'Ideal P(0)/P(1): <strong>{wc.probabilities["0"] * 100:.1f}% / {wc.probabilities["1"] * 100:.1f}%</strong> · '
            f'Shot freq: <strong>{measured["0"] * 100:.1f}% / {measured["1"] * 100:.1f}%</strong></div></div>'
        )


def _prob_bar_html(label: str, probability: float, fill_class: str) -> str:
    """Build one labelled probability bar for the comparison cards."""
    width = max(0.0, min(100.0, probability * 100))
    return (
        '<div class="prob-row">'
        f'<div class="prob-label"><span>{label}</span><span>{width:.1f}%</span></div>'
        '<div class="prob-track">'
        f'<div class="prob-fill {fill_class}" style="width: {width:.1f}%;"></div>'
        "</div>"
        "</div>"
    )


def _compare_cards(results: dict[str, ExperimentResult]) -> str:
    """Build the three comparison cards with probability bars."""
    cards = []
    for key in EXPERIMENT_KEYS:
        meta = EXPERIMENT_META[key]
        result = results[key]
        p_zero = result.probabilities["0"]
        p_one = result.probabilities["1"]
        cards.append(
            '<div class="compare-card" '
            f'style="--accent: {meta["accent"]};">'
            '<div class="compare-top">'
            f'<span class="path-num">{meta["number"]} · {html.escape(meta["short_title"])}</span>'
            f'<span class="gate-pill">{html.escape(meta["gate_short"])}</span>'
            "</div>"
            f'<div class="compare-state">{html.escape(result.symbolic_state)}</div>'
            f'<div class="compare-gate-note">{html.escape(meta["gate_note"])}</div>'
            f'{_prob_bar_html("P(|0⟩) before measurement", p_zero, "fill-cyan")}'
            f'{_prob_bar_html("P(|1⟩) before measurement", p_one, "fill-violet")}'
            '<div class="count-line">'
            f'<span>Measured 0: <b>{result.counts["0"]:,}</b></span>'
            f'<span>Measured 1: <b>{result.counts["1"]:,}</b></span>'
            f'<span class="shots">{result.shots:,} shots</span>'
            "</div>"
            "</div>"
        )
    return f'<div class="compare-grid">{"".join(cards)}</div>'


def _comparison_table(results: dict[str, ExperimentResult]) -> str:
    """Build an HTML table that compares all three experiments."""
    rows = []
    for key in EXPERIMENT_KEYS:
        meta = EXPERIMENT_META[key]
        result = results[key]
        rows.append(
            "<tr>"
            f'<td><strong>{html.escape(meta["short_title"])}</strong></td>'
            f'<td>{html.escape(result.gate_name)}</td>'
            f'<td class="state-cell">{html.escape(result.symbolic_state)}</td>'
            f'<td class="num cyan">{result.probabilities["0"] * 100:.1f}%</td>'
            f'<td class="num violet">{result.probabilities["1"] * 100:.1f}%</td>'
            f'<td class="num">{result.counts["0"]:,}</td>'
            f'<td class="num">{result.counts["1"]:,}</td>'
            f'<td class="num">{result.shots:,}</td>'
            "</tr>"
        )

    return (
        '<div class="table-scroll">'
        '<table class="data-table">'
        "<thead><tr>"
        "<th>Experiment</th><th>Gate</th><th>State after circuit</th>"
        "<th>P(|0⟩)</th><th>P(|1⟩)</th><th>Measured 0</th>"
        "<th>Measured 1</th><th>Shots</th>"
        "</tr></thead>"
        f'<tbody>{"".join(rows)}</tbody>'
        "</table>"
        "</div>"
    )


def render_compare_page(selected_shots: int) -> None:
    """Render the results comparison page."""
    page_header(
        "Results · Side by side",
        "Compare the Three Experiments",
        "Put all three experiments next to each other. Compare what each gate does "
        "to the state, the ideal probabilities, and the measured counts.",
    )

    control_left, control_right = st.columns([1.75, 1], gap="medium")
    with control_left:
        render_html(
            '<div class="run-note"><span class="pulse-dot"></span>'
            f"<span>Selected shot count: <strong>{selected_shots:,}</strong>. "
            "Run all three circuits to refresh the comparison.</span></div>"
        )
    with control_right:
        run_clicked = st.button(
            "Run all 3 experiments",
            key="run_all",
            type="primary",
            width="stretch",
            wrap=True,
        )

    errors: list[tuple[str, BaseException]] = []
    if run_clicked:
        with st.spinner("Running all three circuits on Qiskit Aer..."):
            for key in EXPERIMENT_KEYS:
                _, error = get_result_or_run(key, selected_shots, force_run=True)
                if error is not None:
                    errors.append((key, error))
        if not errors:
            st.toast(f"All 3 experiments finished with {selected_shots:,} shots each.")
    else:
        for key in EXPERIMENT_KEYS:
            _, error = get_result_or_run(key, selected_shots, force_run=False)
            if error is not None:
                errors.append((key, error))

    if errors:
        st.error(
            "At least one experiment could not run. Check the technical details "
            "below, then try again."
        )
        for key, error in errors:
            with st.expander(f"{EXPERIMENT_META[key]['title']} — error details"):
                st.code(html_error_details(error), language="text")
        return

    results = stored_results()
    if any(key not in results for key in EXPERIMENT_KEYS):
        st.error("Some results are missing. Click the button to run all experiments.")
        return

    chart_results = {key: results[key] for key in EXPERIMENT_KEYS}

    # 1. Summary cards with probability bars.
    render_html(_compare_cards(chart_results))

    # 2. Probability comparison chart from the statevectors.
    with st.container(key="compare_chart_panel"):
        render_html(
            '<div class="panel-kicker">Probability chart</div>'
            '<div class="panel-title">Ideal probabilities before measurement</div>'
            '<div class="panel-sub">The statevector gives these probabilities. '
            "The dashed line marks 50%. Hadamard lands exactly on it.</div>"
        )
        try:
            png = figure_to_png(probability_comparison_figure(chart_results))
            st.image(png, width="stretch")
        except Exception as exc:
            st.warning("The comparison chart could not be drawn.")
            show_error_details(exc)

    # 3. Side-by-side table.
    render_html(
        '<div class="section-kicker">Numbers side by side</div>'
        '<h2 class="section-title">State, probability and measured counts</h2>'
        '<p class="section-sub">Ideal probabilities come from the statevector. '
        "Measured counts come from the shots. A new run gives new counts.</p>"
        f"{_comparison_table(chart_results)}"
    )

    # 4. Short explanation of the pattern.
    render_html(
        '<div class="callout"><span class="callout-badge">KEY IDEA</span>'
        "<div><strong>Initial:</strong> the qubit is in |0⟩, so 0 is certain. "
        "<strong>Pauli-X:</strong> the gate flips |0⟩ to |1⟩, so 1 is certain. "
        "<strong>Hadamard:</strong> the gate creates an equal superposition, so "
        "each shot is a 50/50 chance. Measurement gives one bit per shot. Many "
        "shots show the probability pattern.</div></div>"
    )

    # 5. Optional circuit diagrams for reference.
    with st.expander("View the three quantum circuits"):
        for key in EXPERIMENT_KEYS:
            result = chart_results[key]
            st.markdown(
                f"**{EXPERIMENT_META[key]['title']}** · {EXPERIMENT_META[key]['gate_short']}"
            )
            show_circuit_image(result.circuit)
            if key != EXPERIMENT_KEYS[-1]:
                st.divider()


# ---------------------------------------------------------------------------
# Sidebar and main application
# ---------------------------------------------------------------------------
def sidebar() -> tuple[str, int]:
    """Draw the sidebar and return the selected page and shot count."""
    with st.sidebar:
        render_html(
            '<div class="sidebar-brand">'
            '<div class="brand-mark">|ψ⟩</div>'
            "<div>"
            '<div class="brand-name">QUBIT<span>LAB</span></div>'
            '<div class="brand-sub">Quantum Basics Lab</div>'
            "</div>"
            "</div>"
        )

        render_html('<div class="side-caption">Navigation</div>')
        page = st.radio(
            "Navigation",
            PAGES,
            label_visibility="collapsed",
            key="navigation",
        )

        render_html('<div class="side-caption">Simulation settings</div>')
        shots = st.select_slider(
            "Number of shots",
            options=SHOT_OPTIONS,
            value=DEFAULT_SHOTS,
            key="shots",
            label_visibility="collapsed",
        )
        render_html(
            '<div class="side-hint"><strong>'
            f"{int(shots):,} shots</strong> per run. Pick a value, then run an "
            "experiment. More shots give a smoother histogram.</div>"
        )

        render_html('<div class="side-caption">About this lab</div>')
        render_html(
            '<div class="sidebar-note"><strong>Simulator only.</strong> All results '
            "come from Qiskit Aer, a local simulator. No real quantum hardware is "
            "used. Measurement counts change on every run.</div>"
        )
        render_html(
            '<div class="side-footer">Qubit Lab · Beginner internship project<br>'
            "Qiskit · Qiskit Aer · NumPy · Matplotlib · Streamlit</div>"
        )

    return str(page), int(shots)


def render_dependency_error(exc: BaseException) -> None:
    """Show setup instructions when a required package is missing."""
    render_html(
        '<div class="error-shell">'
        '<div class="eyebrow">Setup needed</div>'
        "<h1>Some Python packages are missing</h1>"
        "<p>Qubit Lab needs Qiskit, Qiskit Aer, NumPy, Matplotlib and Streamlit. "
        "Install the project requirements from the project folder, then start the "
        "app again.</p>"
        "</div>"
    )
    st.code(
        "python -m pip install -r requirements.txt\nstreamlit run app.py",
        language="bash",
    )
    show_error_details(exc)


def main() -> None:
    """Start the application."""
    render_html(APP_CSS)

    # Stop early with clear instructions if a dependency is missing.
    if DEPENDENCY_ERROR is not None:
        render_dependency_error(DEPENDENCY_ERROR)
        return

    page, selected_shots = sidebar()

    if page == "Overview":
        render_overview(selected_shots)
    elif page == PAGES[1]:
        render_experiment_page("initial", selected_shots)
    elif page == PAGES[2]:
        render_experiment_page("x_gate", selected_shots)
    elif page == PAGES[3]:
        render_experiment_page("h_gate", selected_shots)
    elif page == PAGES[4]:
        render_measurement_page(selected_shots)
    elif page == PAGES[5]:
        render_compare_page(selected_shots)


if __name__ == "__main__":
    main()
