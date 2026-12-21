"""Build the internship project PPT (project_presentation.pptx).

The deck follows the 12 sections listed in the Quantum Computing Internship
Project Submission Guidelines. It uses the screenshots saved in the
``screenshots`` folder, which come from real Qiskit Aer simulator runs.

Usage:
    python generate_presentation.py

Requires the optional package ``python-pptx``:
    pip install python-pptx
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
SHOTS = ROOT / "screenshots"
OUTPUT = ROOT / "project_presentation.pptx"

# Dark theme colours (same palette as the app).
BG = RGBColor(0x05, 0x08, 0x16)
PANEL = RGBColor(0x0B, 0x12, 0x26)
CYAN = RGBColor(0x22, 0xD3, 0xEE)
VIOLET = RGBColor(0xA7, 0x8B, 0xFA)
WHITE = RGBColor(0xE6, 0xEE, 0xFB)
MUTED = RGBColor(0x93, 0xA7, 0xC6)

FONT = "Segoe UI"
FOOTER = "Representing Qubit States and Measurement Basics · Quantum Computing Internship"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def _set_background(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG


def _textbox(slide, left, top, width, height, text, size, color=WHITE, bold=False,
             align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    line = frame.paragraphs[0]
    line.alignment = align
    run = line.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = FONT
    return box


def _new_slide(title: str, kicker: str = ""):
    slide = prs.slides.add_slide(BLANK)
    _set_background(slide)
    # Thin cyan accent bar on the left edge.
    bar = slide.shapes.add_shape(1, Inches(0.0), Inches(0.0), Inches(0.09), Inches(7.5))
    bar.fill.solid()
    bar.fill.fore_color.rgb = CYAN
    bar.line.fill.background()
    if kicker:
        _textbox(slide, 0.6, 0.32, 12.0, 0.35, kicker.upper(), 11, CYAN, bold=True)
        _textbox(slide, 0.6, 0.62, 12.2, 0.7, title, 28, WHITE, bold=True)
    else:
        _textbox(slide, 0.6, 0.45, 12.2, 0.8, title, 28, WHITE, bold=True)
    _textbox(slide, 0.6, 7.05, 12.2, 0.3, FOOTER, 9, MUTED)
    return slide


def _bullets(slide, items, left=0.7, top=1.45, width=11.9, height=5.3, size=17):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_after = Pt(8)
        level = 0
        text = item
        if isinstance(item, tuple):
            level, text = item
        prefix = "• " if level == 0 else "– "
        run = paragraph.add_run()
        run.text = prefix + text
        run.font.size = Pt(size if level == 0 else size - 3)
        run.font.color.rgb = WHITE if level == 0 else MUTED
        run.font.name = FONT
        paragraph.level = level
    return box


def _code_block(slide, code: str, left=0.7, top=4.6, width=11.9, height=2.2):
    panel = slide.shapes.add_shape(1, Inches(left), Inches(top), Inches(width), Inches(height))
    panel.fill.solid()
    panel.fill.fore_color.rgb = PANEL
    panel.line.color.rgb = CYAN
    panel.line.width = Pt(0.75)
    frame = panel.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.2)
    frame.margin_top = Inches(0.12)
    for index, line in enumerate(code.strip("\n").split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        run = paragraph.add_run()
        run.text = line
        run.font.size = Pt(12)
        run.font.name = "Consolas"
        run.font.color.rgb = WHITE


def _picture_fit(slide, path: Path, left, top, max_w, max_h):
    """Add a picture scaled to fit inside the given box, centred."""
    pic = slide.shapes.add_picture(str(path), Inches(left), Inches(top))
    # Read the native size from the image file, not from pic.width/pic.height:
    # python-pptx updates the other side when one side is assigned, so setting
    # both in a row changes the aspect ratio and shrinks the picture.
    px_w, px_h = pic.image.size
    ratio = min(Inches(max_w) / px_w, Inches(max_h) / px_h)
    new_w = max(1, int(px_w * ratio))
    new_h = max(1, int(px_h * ratio))
    pic._element.cx = new_w
    pic._element.cy = new_h
    pic.left = Inches(left) + int((Inches(max_w) - new_w) / 2)
    pic.top = Inches(top) + int((Inches(max_h) - new_h) / 2)
    return pic


def _frame(slide, left, top, width, height, border=CYAN):
    panel = slide.shapes.add_shape(1, Inches(left), Inches(top), Inches(width), Inches(height))
    panel.fill.solid()
    panel.fill.fore_color.rgb = PANEL
    panel.line.color.rgb = border
    panel.line.width = Pt(0.75)
    return panel


def _card(slide, left, top, width, height, heading, body, accent=CYAN):
    _frame(slide, left, top, width, height, accent)
    _textbox(slide, left + 0.2, top + 0.15, width - 0.4, 0.45, heading, 16, accent, bold=True)
    _textbox(slide, left + 0.2, top + 0.65, width - 0.4, height - 0.8, body, 13, WHITE)


def _table(slide, rows, col_widths, left=0.7, top=1.5, size=13):
    height = 0.42 * len(rows)
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(left), Inches(top),
                                   Inches(sum(col_widths)), Inches(height))
    table = shape.table
    for col, width in enumerate(col_widths):
        table.columns[col].width = Inches(width)
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = PANEL if r == 0 else BG
            cell.margin_left = Inches(0.1)
            cell.margin_right = Inches(0.1)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            frame = cell.text_frame
            frame.word_wrap = True
            paragraph = frame.paragraphs[0]
            run = paragraph.add_run()
            run.text = str(value)
            run.font.size = Pt(size)
            run.font.name = FONT
            run.font.bold = r == 0
            run.font.color.rgb = CYAN if r == 0 else WHITE
    return table


# ---------------------------------------------------------------------------
# Slide 1: Project title
# ---------------------------------------------------------------------------
slide = prs.slides.add_slide(BLANK)
_set_background(slide)
bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
bar.fill.solid()
bar.fill.fore_color.rgb = CYAN
bar.line.fill.background()
_textbox(slide, 0.9, 1.35, 11.5, 0.4, "QUANTUM COMPUTING VIRTUAL INTERNSHIP · PROJECT PRESENTATION",
         13, CYAN, bold=True)
_textbox(slide, 0.9, 1.95, 11.6, 1.9, "Representing Qubit States &\nMeasurement Basics",
         44, WHITE, bold=True)
_textbox(slide, 0.9, 4.15, 11.5, 0.5,
         "Beginner Level · Handbook Project 4 · Interactive Qiskit + Streamlit app",
         18, VIOLET, bold=True)
_textbox(slide, 0.9, 4.85, 11.5, 0.45,
         "Built with Python, Qiskit, Qiskit Aer, NumPy, Matplotlib and Streamlit",
         15, MUTED)
_textbox(slide, 0.9, 5.75, 11.5, 0.4, "Presented by: [Your Name]", 16, WHITE, bold=True)
_textbox(slide, 0.9, 6.2, 11.5, 0.4,
         "All quantum results come from the local Qiskit Aer simulator. No real quantum hardware is used.",
         12, MUTED)

# ---------------------------------------------------------------------------
# Slide 2: Project level and problem statement
# ---------------------------------------------------------------------------
slide = _new_slide("Project Level & Problem Statement", "Sections 2 and 3")
_card(slide, 0.7, 1.55, 3.4, 2.2, "PROJECT LEVEL", "Beginner (Foundations)\n\nHandbook Project 4\n\nIndividual project", CYAN)
_card(slide, 4.4, 1.55, 8.2, 2.2, "PROBLEM STATEMENT",
      "Beginners often confuse quantum amplitudes with probabilities, and assume a "
      "measured qubit keeps its superposition.\n\nGoal: a free, interactive app that shows the "
      "difference between a definite state and a superposition, using real quantum circuits "
      "and real simulator results - not fake numbers.", VIOLET)
_bullets(slide, [
    "Amplitudes (alpha, beta) are not probabilities. Probabilities come from |alpha|² and |beta|².",
    "Measurement returns one classical bit and collapses the superposition.",
    "Real quantum hardware is not freely available to every beginner.",
    "Textbooks are hard to picture without running an experiment.",
], top=4.05, height=2.6, size=16)

# ---------------------------------------------------------------------------
# Slide 3: Project overview
# ---------------------------------------------------------------------------
slide = _new_slide("Project Overview", "Section 4")
_bullets(slide, [
    "Interactive dark-theme Streamlit dashboard with six pages and a sidebar.",
    "Runs three one-qubit experiments on real Qiskit circuits and Qiskit Aer:",
    (1, "Initial state |0⟩ - definite state, 100% zeros"),
    (1, "Pauli-X gate - flips |0⟩ to |1⟩, 100% ones"),
    (1, "Hadamard gate - equal superposition, 50% / 50% ideal probabilities"),
    "Measurement Lab - 1,024 shots by default, histogram, collapse cards and a measure-twice test.",
    "Compare Results page - cards, probability chart, table and all three circuits.",
    "Every experiment shows state, probabilities, counts, circuit, histogram and five beginner explanations.",
    "Results come from live Aer runs and stay fixed between page changes until the user clicks Run.",
], top=1.45, height=3.5, size=17)
for i, (title, text) in enumerate([
    ("Qubit |0⟩ and |1⟩", "Statevector and probabilities before measurement"),
    ("Gates X and H", "Bit flip and equal superposition"),
    ("Measurement", "Collapse, counts and random sampling"),
    ("Compare", "All three experiments side by side"),
]):
    _card(slide, 0.7 + i * 3.05, 5.05, 2.85, 1.65, title, text, [CYAN, VIOLET, CYAN, VIOLET][i])

# ---------------------------------------------------------------------------
# Slide 4: Quantum computing concepts used
# ---------------------------------------------------------------------------
slide = _new_slide("Quantum Computing Concepts Used", "Section 5")
_bullets(slide, [
    "Qubit and Dirac notation: |ψ⟩ = α|0⟩ + β|1⟩, with |α|² + |β|² = 1.",
    "Statevector: Qiskit Aer returns [α, β] for an unmeasured circuit.",
    "Born rule: P(0) = |α|² and P(1) = |β|². The Hadamard state gives 0.5 and 0.5.",
    "Pauli-X: quantum NOT gate. X|0⟩ = |1⟩ and X|1⟩ = |0⟩.",
    "Hadamard: H|0⟩ = (|0⟩ + |1⟩)/√2, an equal superposition.",
    "Computational-basis measurement: returns one classical bit and collapses the state.",
    (1, "A second measurement of the same collapsed qubit repeats the same bit."),
    "Shots and sampling: 1,024 shots at p = 0.5 give about 512 +- 16 counts per outcome.",
], top=1.45, height=5.3, size=17)

# ---------------------------------------------------------------------------
# Slide 5: Tools and technologies
# ---------------------------------------------------------------------------
slide = _new_slide("Tools and Technologies", "Section 6")
_table(slide, [
    ["Tool / Library", "Version tested", "Role in the project"],
    ["Python", "3.13.14 (needs 3.10+)", "Programming language"],
    ["Qiskit", "2.6.3", "Quantum circuits, gates, measurements, circuit diagrams"],
    ["Qiskit Aer", "0.18.4", "Local ideal simulator: statevector and shot counts"],
    ["NumPy", "2.5.5", "Statevector storage and |amplitude|² probabilities"],
    ["Matplotlib", "3.11.2", "Histograms, comparison chart and circuit drawing"],
    ["Streamlit", "1.68.0", "Interactive web dashboard, sidebar, session state"],
    ["pylatexenc", "2.11", "Helper for Qiskit's Matplotlib circuit drawer"],
], [2.6, 3.0, 6.2], top=1.5, size=14)
_textbox(slide, 0.7, 5.75, 11.9, 0.8,
         "All tools are free and open source. No paid API, cloud account or real quantum hardware is used. "
         "Qiskit Aer is a classical simulator: it follows quantum rules, but it is not a quantum computer.",
         14, MUTED)

# ---------------------------------------------------------------------------
# Slide 6: Methodology
# ---------------------------------------------------------------------------
slide = _new_slide("Methodology / Implementation", "Section 7")
steps = [
    ("1. Requirement analysis", "List the three experiments, measurement lab, comparison page and explanations."),
    ("2. Learning flow", "Overview → Initial → Pauli-X → Hadamard → Measurement Lab → Compare."),
    ("3. Quantum engine", "quantum_experiments.py: build Qiskit circuits, run on Aer, apply the Born rule."),
    ("4. Visual layer", "quantum_visuals.py: dark Matplotlib histograms, chart and circuit diagrams."),
    ("5. Interface", "app.py: Streamlit pages, Run buttons, shot slider, cards and lesson text."),
    ("6. Testing and docs", "CLI checks, chart generation, headless AppTest, browser tests, README and report."),
]
for i, (heading, body) in enumerate(steps):
    col, row = i % 2, i // 2
    _card(slide, 0.7 + col * 6.15, 1.5 + row * 1.7, 5.95, 1.5, heading, body,
          CYAN if i % 2 == 0 else VIOLET)
_code_block(slide,
            "Experiment name + shots -> build circuit with Qiskit -> AerSimulator.run() -> counts\n"
            "                        -> unmeasured circuit with save_statevector() -> statevector -> P = |amplitude|²\n"
            "Rule followed: no hard-coded measurement results.",
            top=6.2, height=0.85)

# ---------------------------------------------------------------------------
# Slide 7: Code (engine)
# ---------------------------------------------------------------------------
slide = _new_slide("Code - Quantum Engine (quantum_experiments.py)", "Section 8")
_bullets(slide, [
    "build_circuit(): one qubit, one classical bit, optional X or H gate, barrier, measure(0, 0).",
    "_build_state_circuit(): separate unmeasured circuit with save_statevector(), because measurement collapses the state.",
    "_counts_from_aer(): runs the measured circuit on AerSimulator() for the chosen shots and counts 0 and 1.",
    "run_experiment(): gets the statevector, applies the Born rule, runs the measured circuit, returns ExperimentResult.",
    "run_repeat_measurement(): applies H once, then measures the same qubit twice to show post-measurement collapse.",
    "Validation: _validate_shots() and count checks raise clear ValueError or RuntimeError messages.",
], top=1.45, height=2.9, size=16)
_code_block(slide, """
# Separate circuits: one keeps the superposition, one measures it
statevector = _statevector_from_aer(experiment)        # AerSimulator(method="statevector")
probabilities = np.abs(statevector) ** 2               # Born rule
counts = _counts_from_aer(build_circuit(experiment), shots)   # AerSimulator()
""", top=4.55, height=1.75)

# ---------------------------------------------------------------------------
# Slide 8: Code (app and visuals)
# ---------------------------------------------------------------------------
slide = _new_slide("Code - App and Visuals (app.py, quantum_visuals.py)", "Section 8")
_bullets(slide, [
    "app.py: custom dark CSS, sidebar navigation, six pages and four Run buttons.",
    "stored_results() keeps each ExperimentResult in st.session_state, so navigation never re-runs the circuits.",
    "Run buttons call get_result_or_run(..., force_run=True); counts change only on a click.",
    "render_measurement_page() shows collapse cards and the measure-twice section.",
    "quantum_visuals.py: histogram_figure(), probability_comparison_figure(), circuit_figure() with Qiskit displaycolor styling.",
    "Error handling: missing-package setup page, friendly error messages, text-circuit and chart fallbacks.",
], top=1.45, height=2.9, size=16)
_code_block(slide, """
# app.py - a new simulation runs only when the user clicks Run
if clicked:
    result, error = get_result_or_run("h_gate", selected_shots, force_run=True)
else:
    result, error = get_result_or_run("h_gate", selected_shots)   # reuse stored result
""", top=4.55, height=1.75)

# ---------------------------------------------------------------------------
# Slide 9: Results - simulated numbers
# ---------------------------------------------------------------------------
slide = _new_slide("Results and Outputs - Simulated Data", "Section 9")
_table(slide, [
    ["Experiment", "Gate", "Statevector", "P(0)", "P(1)", "Counts 0", "Counts 1"],
    ["Initial qubit", "None", "1.00|0⟩", "100.0%", "0.0%", "1,024", "0"],
    ["Pauli-X", "X", "1.00|1⟩", "0.0%", "100.0%", "0", "1,024"],
    ["Hadamard", "H", "0.71|0⟩ + 0.71|1⟩", "50.0%", "50.0%", "532", "492"],
    ["H, measure twice", "H", "collapsed pair", "-", "-", "00 only", "11 only"],
], [2.1, 1.0, 2.75, 1.1, 1.1, 1.5, 1.5], top=1.55, size=14)
_bullets(slide, [
    "Numbers come from Qiskit Aer runs saved in screenshots/sample_results.txt (1,024 shots).",
    "Measured Hadamard percentages: 52.0% zeros and 48.0% ones. Ideal: exactly 50% and 50%.",
    "Repeat-measurement run (H, measure, measure): 562 pairs of 00, 462 pairs of 11 and 0 mismatches (01 or 10).",
    "Other Hadamard runs gave 503/521, 506/518, 509/515, 524/500 and 529/495. Random sampling changes counts each run.",
    "These are simulated results, not results from real quantum hardware.",
], top=3.95, height=2.8, size=16)

# ---------------------------------------------------------------------------
# Slide 10: Results - charts
# ---------------------------------------------------------------------------
slide = _new_slide("Results and Outputs - Charts", "Section 9")
for i, (img, caption) in enumerate([
    ("03_hadamard_histogram.png", "Hadamard histogram (1,024 shots)"),
    ("04_probability_comparison.png", "Ideal probabilities: |0⟩, Pauli-X and Hadamard"),
]):
    left = 0.7 + i * 6.15
    _frame(slide, left, 1.5, 5.95, 4.55)
    _picture_fit(slide, SHOTS / img, left + 0.15, 1.65, 5.65, 4.1)
    _textbox(slide, left + 0.2, 6.15, 5.55, 0.4, caption, 13, MUTED, align=PP_ALIGN.CENTER)
_textbox(slide, 0.7, 6.65, 11.9, 0.35,
         "Charts are drawn with Matplotlib in the same dark theme as the app.", 12, MUTED)

# ---------------------------------------------------------------------------
# Slide 11: Results - circuit diagrams
# ---------------------------------------------------------------------------
slide = _new_slide("Results and Outputs - Circuit Diagrams", "Section 9")
for i, (img, caption) in enumerate([
    ("05_circuit_initial.png", "Initial: no gate + measure"),
    ("06_circuit_pauli_x.png", "Pauli-X: X + measure"),
    ("07_circuit_hadamard.png", "Hadamard: H + measure"),
]):
    left = 0.7 + i * 4.1
    _frame(slide, left, 1.6, 3.9, 3.6)
    _picture_fit(slide, SHOTS / img, left + 0.15, 1.75, 3.6, 3.25)
    _textbox(slide, left + 0.1, 5.3, 3.7, 0.4, caption, 13, MUTED, align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------------------
# Slide 12: Results - app screenshots
# ---------------------------------------------------------------------------
slide = _new_slide("Results and Outputs - App Screenshots", "Section 9")
_frame(slide, 0.7, 1.5, 5.95, 4.65)
_picture_fit(slide, SHOTS / "app_01_overview.png", 0.85, 1.6, 5.65, 4.45)
_frame(slide, 6.7, 1.5, 5.95, 4.65)
_picture_fit(slide, SHOTS / "app_04_hadamard.png", 6.85, 1.6, 5.65, 4.45)
_textbox(slide, 0.7, 6.25, 5.95, 0.4, "Overview dashboard", 13, MUTED, align=PP_ALIGN.CENTER)
_textbox(slide, 6.7, 6.25, 5.95, 0.4, "Hadamard experiment page with state, probabilities, counts, circuit and histogram",
         13, MUTED, align=PP_ALIGN.CENTER)
_textbox(slide, 0.7, 6.65, 11.9, 0.35,
         "Dark futuristic theme: black/dark navy background with cyan, electric blue and violet highlights. Screenshots come from separate live runs.",
         12, MUTED)

# ---------------------------------------------------------------------------
# Slide 12b: Mini-projects from Handbook p. 9
# ---------------------------------------------------------------------------
slide = _new_slide("Results and Outputs - Handbook Mini-Projects", "Section 9 (Project 4 Extras)")
_frame(slide, 0.7, 1.5, 5.95, 4.35)
_picture_fit(slide, SHOTS / "10_reset_vs_no_reset.png", 0.85, 1.6, 5.65, 4.15)
_frame(slide, 6.7, 1.5, 5.95, 4.35)
_picture_fit(slide, SHOTS / "13_weighted_coin_sweep.png", 6.85, 1.6, 5.65, 4.15)
_textbox(slide, 0.7, 5.95, 5.95, 0.45,
         "Reset vs. No-Reset: 0 mismatches without reset · 511 mismatches with reset + H",
         12.5, MUTED, align=PP_ALIGN.CENTER)
_textbox(slide, 6.7, 5.95, 5.95, 0.45,
         "Weighted Coin RY(θ): Aer shot frequencies match cos²(θ/2) and sin²(θ/2)",
         12.5, MUTED, align=PP_ALIGN.CENTER)
_textbox(slide, 0.7, 6.55, 11.9, 0.35,
         "All core steps and both mini-projects are also packaged in project4_representing_qubit_states.ipynb (Google Colab ready).",
         12, CYAN, bold=True)

# ---------------------------------------------------------------------------
# Slide 13: Observations and learnings
# ---------------------------------------------------------------------------
slide = _new_slide("Observations and Learnings", "Section 10")
_bullets(slide, [
    "A definite state gives a definite result: |0⟩ returned 0 in all 1,024 shots, and X returned 1 in all 1,024 shots.",
    "Superposition appears in probabilities, not in a single shot. H gave 50/50 ideal probabilities and one bit per shot.",
    "Repeated shots reveal the pattern. Six Hadamard runs all landed near 512/512, within the expected spread of about 16.",
    "More shots give a steadier percentage. At 2,048 shots one run gave 984/1,064.",
    "Measurement collapses the state: measuring twice without re-preparing gave only 00 and 11 pairs, never 01 or 10.",
    "The statevector circuit and the measured circuit must be separate; one cannot both keep and measure a superposition.",
    "The Born rule links amplitudes to counts: 0.707 squared is 0.5, and 0.5 x 1,024 = 512.",
    "Streamlit reruns the whole script on each click, so results must live in st.session_state.",
    "A simulator follows quantum rules on a classical computer. It is not real quantum hardware.",
], top=1.45, height=5.4, size=16)

# ---------------------------------------------------------------------------
# Slide 14: Challenges and limitations
# ---------------------------------------------------------------------------
slide = _new_slide("Challenges and Limitations", "Section 11")
_bullets(slide, [
    "Reading a statevector without collapsing it: solved with a separate unmeasured save_statevector() circuit.",
    "Qiskit circuit style: unsupported drawing keys kept default colours; solved with supported fields and displaycolor.",
    "Aer returns a statevector object, not a list: solved with np.asarray(..., dtype=complex) and shape checks.",
    "Counts changing on every Streamlit rerun: solved with session state and Run-only simulations.",
    "Missing packages or failed runs: solved with an import guard, friendly messages and text/chart fallbacks.",
    "Button label cut to an ellipsis at tablet width: solved with wrap=True and streamlit>=1.63.",
], top=1.45, height=3.2, size=16)
_frame(slide, 0.7, 4.8, 11.9, 1.9, VIOLET)
_textbox(slide, 0.95, 4.95, 11.4, 0.4, "LIMITATIONS", 16, VIOLET, bold=True)
_textbox(slide, 0.95, 5.4, 11.4, 1.2,
         "Simulator only, with no noise model or real hardware · single-qubit scope (X, H, and RY gates) · no Bloch sphere · "
         "counts are random on each run · local single-user app with no login, database or export button · "
         "Google Fonts need an internet connection (system fonts are used offline).",
         14, WHITE)

# ---------------------------------------------------------------------------
# Slide 15: Conclusion and future scope
# ---------------------------------------------------------------------------
slide = _new_slide("Conclusion and Future Scope", "Section 12")
_card(slide, 0.7, 1.5, 5.95, 5.1, "CONCLUSION",
      "• The app meets its objective: an interactive, beginner-friendly lab for qubit "
      "states, Pauli-X, Hadamard, superposition and measurement.\n\n"
      "• Real Qiskit circuits run on Qiskit Aer; no result is hard-coded or fake.\n\n"
      "• |0⟩ gives 100% zeros, X gives 100% ones, H gives 50/50 ideal probabilities and "
      "measured counts near 512/512.\n\n"
      "• Measuring twice showed collapse (00/11 only) vs. reset + H (all 4 pairs ~25%).\n\n"
      "• RY(θ) weighted coin matched cos²(θ/2) and sin²(θ/2) across 0°–180°.\n\n"
      "• Includes interactive Streamlit app, PPT, report, and Colab-ready notebook.\n\n"
      "• All results remain simulated. No real quantum hardware is used.", CYAN)
_card(slide, 6.85, 1.5, 5.75, 5.1, "FUTURE SCOPE",
      "1. Interactive 3D Bloch sphere.\n"
      "2. More single-qubit gates: Y, Z, S, T, RX, RY, RZ.\n"
      "3. Multi-qubit experiments: CNOT and Bell states.\n"
      "4. Noise model comparison or optional IBM Quantum runs.\n"
      "5. Custom circuit builder.\n"
      "6. Single-shot mode next to the histogram.\n"
      "7. Export counts as CSV and charts as PNG.\n"
      "8. Quiz mode after each experiment.\n"
      "9. Online deployment for students.\n"
      "10. Accessibility options and translations.", VIOLET)

# ---------------------------------------------------------------------------
# Slide 16: References and acknowledgements
# ---------------------------------------------------------------------------
slide = _new_slide("References & Acknowledgements", "Thank you")
_bullets(slide, [
    "Quantum Computing Internship Handbook, Project 4: Representing Qubit States & Measurement Basics.",
    "Qiskit Community Textbook: representing-qubit-states.ipynb (reference notebook for the handbook project).",
    "Qiskit documentation: https://quantum.cloud.ibm.com/docs",
    "Qiskit Aer: https://github.com/Qiskit/qiskit-aer",
    "Streamlit documentation: https://docs.streamlit.io",
    "Matplotlib: https://matplotlib.org/stable/ and NumPy: https://numpy.org/doc/",
    "Nielsen, M. A., and Chuang, I. L. Quantum Computation and Quantum Information, Cambridge University Press, 2010.",
    "AI assistant tools were used to help write, debug and document the code. The intern reviewed and tested the work and can explain the implementation and results.",
    "All quantum results in this project come from the local Qiskit Aer simulator, not from real quantum hardware.",
], top=1.45, height=5.2, size=15)

prs.save(OUTPUT)
print(f"Saved {OUTPUT.name} with {len(prs.slides)} slides.")
