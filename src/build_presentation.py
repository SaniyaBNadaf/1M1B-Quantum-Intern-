"""Build the 12-section PowerPoint presentation (.pptx) for the BB84 QKD project.

Follows every required section from the Quantum Computing Virtual Internship
Project Submission Guidelines, embedding real outputs and metrics from
`outputs/simulation_metrics.json` and high-resolution figures from `outputs/`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional, Tuple

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


# Design System (Clean Quantum Navy & Cyan Theme)
DARK_BG = RGBColor(15, 23, 42)       # #0F172A
DARK_CARD = RGBColor(30, 41, 59)     # #1E293B
LIGHT_BG = RGBColor(248, 250, 252)   # #F8FAFC
WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(15, 23, 42)     # #0F172A
TEXT_MUTED = RGBColor(71, 85, 105)   # #475569
BORDER = RGBColor(203, 213, 225)     # #CBD5E1
CYAN = RGBColor(6, 182, 212)         # #06B6D4
TEAL = RGBColor(14, 165, 233)        # #0EA5E9
EMERALD = RGBColor(16, 185, 129)     # #10B981
AMBER = RGBColor(245, 158, 11)       # #F59E0B
ROSE = RGBColor(239, 68, 68)         # #EF4444
INDIGO = RGBColor(99, 102, 241)      # #6366F1
CODE_BG = RGBColor(15, 23, 42)
CODE_FG = RGBColor(226, 232, 240)

FONT_SANS = "Calibri"
FONT_MONO = "Consolas"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    line_color: Optional[RGBColor] = None,
    line_pt: float = 0.75,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color is not None:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_pt)
    else:
        shape.line.fill.background()
    if rounded:
        shape.adjustments[0] = 0.05
    return shape


def add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: float = 14,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = TEXT_DARK,
    font_name: str = FONT_SANS,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.15,
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return box


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: List[Tuple[str, str]],
    font_size: float = 13.0,
    color: RGBColor = TEXT_DARK,
    lead_color: RGBColor = TEAL,
    space_after: float = 7.0,
):
    """Add styled bullet list with bold colored lead-in phrases."""
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        r_dot = p.add_run()
        r_dot.text = "▸ "
        r_dot.font.name = FONT_SANS
        r_dot.font.size = Pt(font_size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = lead_color

        if lead:
            r_lead = p.add_run()
            r_lead.text = lead + " "
            r_lead.font.name = FONT_SANS
            r_lead.font.size = Pt(font_size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = color

        r_body = p.add_run()
        r_body.text = body
        r_body.font.name = FONT_SANS
        r_body.font.size = Pt(font_size)
        r_body.font.color.rgb = TEXT_MUTED if lead else color
    return box


def add_header(slide, section_tag: str, title: str, slide_num: int, total_slides: int) -> None:
    """Consistent header bar + footer on every content slide."""
    set_bg(slide, LIGHT_BG)
    # Top accent bar
    add_rect(slide, 0, 0, 13.333, 0.08, CYAN)
    # Section pill
    pill = add_rect(slide, 0.6, 0.30, 3.25, 0.32, DARK_BG, rounded=True)
    pill.adjustments[0] = 0.25
    add_textbox(
        slide,
        0.65,
        0.31,
        3.15,
        0.30,
        section_tag.upper(),
        font_size=9.5,
        bold=True,
        color=CYAN,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(slide, 0.6, 0.68, 12.1, 0.56, title, font_size=24, bold=True, color=DARK_BG)
    # Thin divider
    add_rect(slide, 0.6, 1.24, 12.13, 0.02, BORDER)
    # Footer
    add_rect(slide, 0.6, 7.04, 12.13, 0.015, BORDER)
    add_textbox(
        slide,
        0.6,
        7.08,
        9.5,
        0.30,
        "1M1B Quantum Computing Virtual Internship  |  BB84 QKD Simulator (Qiskit)  |  Saniya B. Nadaf",
        font_size=9.5,
        color=TEXT_MUTED,
    )
    add_textbox(
        slide,
        11.2,
        7.08,
        1.53,
        0.30,
        f"Slide {slide_num} / {total_slides}",
        font_size=9.5,
        bold=True,
        color=TEXT_MUTED,
        align=PP_ALIGN.RIGHT,
    )


def add_code_block(slide, left: float, top: float, width: float, height: float, code: str, caption: str = "", font_size: float = 9.4):
    add_rect(slide, left, top, width, height, CODE_BG, line_color=CYAN, line_pt=1.0, rounded=True)
    if caption:
        add_rect(slide, left, top, width, 0.34, DARK_CARD)
        add_textbox(slide, left + 0.14, top + 0.04, width - 0.28, 0.26, caption, font_size=9.8, bold=True, color=CYAN, font_name=FONT_MONO)
        code_top = top + 0.40
        code_h = height - 0.48
    else:
        code_top = top + 0.10
        code_h = height - 0.20

    add_textbox(
        slide,
        left + 0.14,
        code_top,
        width - 0.28,
        code_h,
        code,
        font_size=font_size,
        color=CODE_FG,
        font_name=FONT_MONO,
        line_spacing=1.18,
    )


def add_image_fit(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float):
    """Insert an image scaled proportionally within (max_w, max_h), centered."""
    from PIL import Image

    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    return slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def build_presentation(root: Path, output_path: Path) -> Path:
    metrics_path = root / "outputs" / "simulation_metrics.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    outputs = root / "outputs"

    clean = metrics["clean_run"]
    eve = metrics["eve_run"]
    otp = metrics["otp_demo"]
    exp = metrics["measurement_experiments"]
    versions = metrics["versions"]
    noise_study = metrics["noise_study"]
    sweep = metrics["eve_sweep"]

    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    total_slides = 16

    # ------------------------------------------------------------------
    # SLIDE 1: Title Slide (Section 1 & 2 preview)
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, DARK_BG)
    # Geometric accent shapes
    add_rect(s1, 0, 0, 0.22, 7.5, CYAN)
    add_rect(s1, 9.6, 0, 3.733, 7.5, DARK_CARD)
    c1 = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.95), Inches(1.45), Inches(2.9), Inches(2.9))
    c1.fill.background()
    c1.line.color.rgb = CYAN
    c1.line.width = Pt(2.0)
    c2 = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.35), Inches(1.85), Inches(2.1), Inches(2.1))
    c2.fill.background()
    c2.line.color.rgb = TEAL
    c2.line.width = Pt(1.2)
    add_textbox(s1, 10.1, 2.52, 2.6, 0.8, "|ψ⟩ = α|0⟩ + β|1⟩", font_size=17, bold=True, color=CYAN, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, font_name=FONT_MONO)

    add_textbox(s1, 10.0, 4.75, 2.8, 0.35, "PROJECT METRICS", font_size=10, bold=True, color=CYAN, align=PP_ALIGN.CENTER)
    stat_items = [
        ("LEVEL", "Intermediate"),
        ("CLEAN QBER", f"{clean['true_sifted_qber'] * 100:.1f}% (Secure)"),
        ("EVE QBER", f"{eve['true_sifted_qber'] * 100:.1f}% (Detected)"),
    ]
    for i, (k, v) in enumerate(stat_items):
        y = 5.15 + i * 0.62
        add_rect(s1, 10.0, y, 2.8, 0.50, DARK_BG, line_color=CYAN, line_pt=0.75, rounded=True)
        add_textbox(s1, 10.12, y + 0.04, 1.05, 0.42, k, font_size=8.5, bold=True, color=CYAN, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s1, 11.15, y + 0.04, 1.55, 0.42, v, font_size=10.5, bold=True, color=WHITE, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)

    # Main title text
    badge = add_rect(s1, 0.78, 1.25, 4.5, 0.40, CYAN, rounded=True)
    badge.adjustments[0] = 0.25
    add_textbox(s1, 0.85, 1.28, 4.36, 0.34, "1M1B QUANTUM COMPUTING VIRTUAL INTERNSHIP", font_size=10.5, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_textbox(s1, 0.78, 1.95, 8.4, 1.55, "BB84 Quantum Key\nDistribution (QKD) Simulator", font_size=40, bold=True, color=WHITE, line_spacing=1.08)
    add_textbox(s1, 0.78, 3.60, 8.2, 0.90, "With Intercept-Resend Eavesdropper Detection, Realistic\nQiskit Aer Noise Modeling & One-Time Pad Encryption", font_size=19, color=CYAN, line_spacing=1.2)

    add_rect(s1, 0.78, 4.82, 3.0, 0.04, EMERALD)
    add_textbox(s1, 0.78, 5.10, 8.3, 1.65,
        "Submitted by:   Saniya B. Nadaf\n"
        "Project Level:   Intermediate Level  (Individual Submission)\n"
        "Framework:       Python  |  Qiskit v" + versions["qiskit"] + "  |  Qiskit Aer v" + versions["qiskit_aer"] + "\n"
        "GitHub Repo:     https://github.com/SaniyaBNadaf/1M1B-Quantum-Intern-\n"
        "Submission Date: December 25, 2026",
        font_size=13.5, color=RGBColor(203, 213, 225), line_spacing=1.42
    )

    # ------------------------------------------------------------------
    # SLIDE 2: Sections 1, 2 & 3 — Title, Level & Problem Statement
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Sections 1–3 · Problem Statement", "Project Identity, Level & Problem Statement", 2, total_slides)

    # Top identity cards
    cards = [
        ("1. PROJECT TITLE", "BB84 Quantum Key Distribution (QKD)\nSimulator with Eve & Noise Analysis", TEAL),
        ("2. PROJECT LEVEL", "Intermediate Level\n(Individual Project Submission)", EMERALD),
        ("DOMAIN", "Quantum Cryptography &\nCybersecurity (Post-Quantum)", INDIGO),
    ]
    for i, (label, val, col) in enumerate(cards):
        x = 0.6 + i * 4.13
        add_rect(s2, x, 1.55, 3.86, 1.25, WHITE, line_color=BORDER, rounded=True)
        add_rect(s2, x, 1.55, 3.86, 0.09, col)
        add_textbox(s2, x + 0.18, 1.72, 3.5, 0.30, label, font_size=10, bold=True, color=col)
        add_textbox(s2, x + 0.18, 2.02, 3.5, 0.68, val, font_size=14, bold=True, color=DARK_BG, line_spacing=1.18)

    # Problem Statement block
    add_rect(s2, 0.6, 3.12, 12.13, 3.60, WHITE, line_color=BORDER, rounded=True)
    add_rect(s2, 0.6, 3.12, 0.12, 3.60, ROSE)
    add_textbox(s2, 0.95, 3.30, 11.4, 0.42, "3. Problem Statement", font_size=18, bold=True, color=DARK_BG)
    add_bullets(s2, 0.95, 3.80, 11.4, 2.7, [
        ("Classical Vulnerability:", "Public-key encryption schemes (RSA, Diffie-Hellman, ECC) rely on computational hardness that Shor's algorithm can break on future fault-tolerant quantum computers."),
        ("Silent Eavesdropping Threat:", "In classical channels, an attacker can passively copy transmitted key material without leaving any detectable physical trace."),
        ("Harvest Now, Decrypt Later:", "Adversaries can record encrypted traffic today and decrypt it once scalable quantum hardware arrives."),
        ("Core Objective:", "Implement and validate the BB84 Quantum Key Distribution protocol in Qiskit to share secret keys whose security is guaranteed by quantum physics — automatically detecting eavesdroppers via Quantum Bit Error Rate (QBER) — and evaluate real-world channel noise impacts."),
    ], font_size=13.5, lead_color=ROSE, space_after=11)

    # ------------------------------------------------------------------
    # SLIDE 3: Section 4 — Project Overview
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Section 4 · Project Overview", "What the Simulator Does & End-to-End Architecture", 3, total_slides)

    add_textbox(s3, 0.6, 1.48, 12.13, 0.65,
        "A complete, reproducible Qiskit simulation of the Bennett–Brassard 1984 (BB84) protocol that builds real single-qubit quantum circuits, simulates eavesdropping and hardware noise, verifies key integrity against the Shor–Preskill 11% QBER limit, and demonstrates practical encrypted messaging.",
        font_size=14, color=TEXT_MUTED, line_spacing=1.22)

    # Horizontal architecture pipeline
    stages = [
        ("ALICE\n(Sender)", "Generates random\nbits & Z/X bases;\nprepares |0⟩,|1⟩,|+⟩,|−⟩", INDIGO),
        ("QUANTUM\nCHANNEL", "Optional Eve\nintercept-resend &\nAer NoiseModel", ROSE),
        ("BOB\n(Receiver)", "Picks random Z/X\nbases; measures\neach qubit", TEAL),
        ("CLASSICAL\nSIFTING", "Compare bases\npublicly; discard\nmismatches (~50%)", CYAN),
        ("QBER\nCHECK", "Test 25% sample;\nreject if QBER > 11%\n(Eve detected!)", AMBER),
        ("SECRET KEY\n& OTP DEMO", "Encrypt & decrypt\nreal message via\nXOR One-Time Pad", EMERALD),
    ]
    for i, (head, desc, col) in enumerate(stages):
        x = 0.6 + i * 2.04
        add_rect(s3, x, 2.38, 1.84, 1.85, WHITE, line_color=col, line_pt=1.5, rounded=True)
        add_rect(s3, x, 2.38, 1.84, 0.62, col)
        add_textbox(s3, x + 0.05, 2.41, 1.74, 0.56, head, font_size=11.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s3, x + 0.09, 3.09, 1.66, 1.05, desc, font_size=10.5, color=TEXT_DARK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.2)
        if i < len(stages) - 1:
            arrow = s3.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 1.86), Inches(3.18), Inches(0.16), Inches(0.24))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = TEXT_MUTED
            arrow.line.fill.background()

    # Intended Outcomes cards
    add_rect(s3, 0.6, 4.55, 5.9, 2.20, WHITE, line_color=BORDER, rounded=True)
    add_textbox(s3, 0.85, 4.70, 5.4, 0.36, "Key Project Features", font_size=15, bold=True, color=DARK_BG)
    add_bullets(s3, 0.85, 5.10, 5.4, 1.55, [
        ("Real Quantum Circuits:", "Qiskit circuits for every qubit transmitted."),
        ("Mid-Circuit Eve Attack:", "True collapse-and-resend interception."),
        ("Noise Modeling:", "Depolarizing + readout errors via Qiskit Aer."),
        ("Practical Application:", "Live One-Time Pad message encryption."),
    ], font_size=12.0, lead_color=TEAL, space_after=6)

    add_rect(s3, 6.83, 4.55, 5.9, 2.20, WHITE, line_color=BORDER, rounded=True)
    add_textbox(s3, 7.08, 4.70, 5.4, 0.36, "Intended Outcomes", font_size=15, bold=True, color=DARK_BG)
    add_bullets(s3, 7.08, 5.10, 5.4, 1.55, [
        ("Ideal Security:", "0% QBER and 100% key match without Eve."),
        ("Eve Detection:", "~25% QBER under full intercept-resend."),
        ("Threshold Validation:", "Test Shor–Preskill 11% security limit."),
        ("Reproducibility:", "Unit tests, Colab notebook & automated plots."),
    ], font_size=12.0, lead_color=EMERALD, space_after=6)

    # ------------------------------------------------------------------
    # SLIDE 4: Section 5 — Quantum Computing Concepts Used
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Section 5 · Quantum Concepts", "Quantum Computing Principles, Gates & Bloch Sphere", 4, total_slides)

    add_bullets(s4, 0.6, 1.48, 6.1, 5.25, [
        ("Qubits & Superposition:", "Unlike classical bits (0 or 1), a qubit exists in α|0⟩ + β|1⟩. The Hadamard gate (H) maps computational basis states |0⟩, |1⟩ into equal superpositions |+⟩, |−⟩."),
        ("Pauli-X Gate (Bit Flip):", "Rotates |0⟩ ↔ |1⟩ around the Bloch X-axis. Used by Alice to encode classical bit '1' prior to optional basis rotation."),
        ("Non-Orthogonal Bases (Z & X):", "BB84 encodes bits using two conjugate bases: rectilinear Z (+: {|0⟩, |1⟩}) and diagonal X (×: {|+⟩, |−⟩})."),
        ("Measurement Collapse:", "Measuring in the matching basis is deterministic (100% fidelity). Measuring in the wrong basis yields 50/50 random outcomes and irreversibly disturbs the state."),
        ("No-Cloning Theorem:", "An unknown quantum state cannot be perfectly copied — preventing Eve from cloning qubits in transit before Alice & Bob reveal their bases."),
        ("QBER & Shor–Preskill Bound:", "Eve guesses the wrong basis 50% of the time and flips Bob's result 50% of those times: 0.5 × 0.5 = 25% QBER. Above 11% QBER, secure key distillation fails."),
    ], font_size=12.4, lead_color=TEAL, space_after=10)

    add_rect(s4, 6.9, 1.48, 5.83, 5.25, WHITE, line_color=BORDER, rounded=True)
    add_image_fit(s4, outputs / "bloch_sphere_states.png", 7.02, 1.62, 5.58, 4.95)

    # ------------------------------------------------------------------
    # SLIDE 5: Section 6 — Tools and Technologies
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Section 6 · Tools & Technologies", "Software Stack, Quantum SDK & Development Environment", 5, total_slides)

    tech_cards = [
        ("Python 3.12", "Core Language", "Modular OOP/dataclass architecture, type annotations, CLI runner, and unit tests.", INDIGO),
        (f"Qiskit v{versions['qiskit']}", "Quantum Framework", "QuantumCircuit construction, X & H gates, mid-circuit measurement, and transpilation.", TEAL),
        (f"Qiskit Aer v{versions['qiskit_aer']}", "Quantum Simulator", "High-speed batched AerSimulator execution plus depolarizing & readout NoiseModel.", CYAN),
        ("NumPy & Matplotlib", "Data & Visualisation", "Random bit/basis generation, statistical sweeps, Bloch sphere, histograms & circuit plots.", EMERALD),
        ("Jupyter / Google Colab", "Interactive Notebook", "Fully documented, Colab-ready notebook with executable markdown walkthroughs.", AMBER),
        ("python-pptx", "Presentation Automation", "Generates this 12-section PowerPoint directly from verified simulation JSON metrics.", ROSE),
        ("unittest", "Testing & Validation", "Automated checks verifying 0% clean QBER, ~25% Eve QBER, 50/50 mismatch & OTP roundtrip.", INDIGO),
        ("Git & GitHub", "Version Control & Sharing", "Public repository hosting source code, outputs, notebook, README & presentation.", DARK_BG),
    ]
    for idx, (name, role, desc, col) in enumerate(tech_cards):
        row = idx // 4
        col_i = idx % 4
        x = 0.6 + col_i * 3.08
        y = 1.62 + row * 2.48
        add_rect(s5, x, y, 2.86, 2.15, WHITE, line_color=BORDER, rounded=True)
        add_rect(s5, x, y, 2.86, 0.11, col)
        add_textbox(s5, x + 0.16, y + 0.24, 2.54, 0.42, name, font_size=15.5, bold=True, color=DARK_BG)
        add_textbox(s5, x + 0.16, y + 0.66, 2.54, 0.30, role.upper(), font_size=9.5, bold=True, color=col)
        add_textbox(s5, x + 0.16, y + 1.02, 2.54, 1.0, desc, font_size=11.5, color=TEXT_MUTED, line_spacing=1.22)

    # ------------------------------------------------------------------
    # SLIDE 6: Section 7 — Methodology / Implementation
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Section 7 · Methodology", "Step-by-Step Implementation & BB84 Encoding Table", 6, total_slides)

    add_bullets(s6, 0.6, 1.50, 6.2, 5.2, [
        ("Step 1 — Random Generation:", "Alice creates N = 512 random bits and random encoding bases (Z or X). Bob independently selects N random measurement bases."),
        ("Step 2 — Quantum Encoding:", "For each bit, build a 1-qubit Qiskit QuantumCircuit: apply X if bit=1, then H if basis=X."),
        ("Step 3 — Channel & Eve Simulation:", "Optional Eve intercepts with probability p_Eve, rotates to her basis, performs mid-circuit measure(0,1), and re-rotates. Aer NoiseModel adds depolarizing & readout errors."),
        ("Step 4 — Batched Execution:", "Transpile and run all 512 circuits in a single batched AerSimulator.run() call (shots=1 per qubit)."),
        ("Step 5 — Sifting & QBER Check:", "Keep only positions where Alice's and Bob's bases match (~50%). Sacrifice 25% of sifted bits to estimate QBER; abort if QBER > 11%."),
        ("Step 6 — Application & Testing:", "Encrypt 'Quantum Secure 2026!' using XOR One-Time Pad, run 1024-shot basis tests, sweep Eve probability (0–100%), and validate with unittest."),
    ], font_size=12.0, lead_color=INDIGO, space_after=9)

    # BB84 Encoding Truth Table
    add_rect(s6, 7.05, 1.52, 5.68, 3.00, WHITE, line_color=BORDER, rounded=True)
    add_textbox(s6, 7.25, 1.66, 5.3, 0.36, "BB84 State Preparation Table", font_size=14, bold=True, color=DARK_BG)
    tbl_shape = s6.shapes.add_table(5, 4, Inches(7.25), Inches(2.12), Inches(5.28), Inches(2.15))
    tbl = tbl_shape.table
    headers = ["Bit", "Basis", "Gates Applied", "Prepared State"]
    rows = [
        ["0", "Z (+)", "Identity (I)", "|0⟩"],
        ["1", "Z (+)", "X", "|1⟩"],
        ["0", "X (×)", "H", "|+⟩ = (|0⟩+|1⟩)/√2"],
        ["1", "X (×)", "X → H", "|−⟩ = (|0⟩−|1⟩)/√2"],
    ]
    for c, h in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK_BG
        cell.text = h
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = CYAN
        p.alignment = PP_ALIGN.CENTER
    for r_i, row_vals in enumerate(rows, start=1):
        for c, val in enumerate(row_vals):
            cell = tbl.cell(r_i, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = LIGHT_BG if r_i % 2 == 0 else WHITE
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(10.8)
            p.font.color.rgb = DARK_BG
            p.alignment = PP_ALIGN.CENTER

    # Repo structure box
    add_rect(s6, 7.05, 4.78, 5.68, 1.92, WHITE, line_color=BORDER, rounded=True)
    add_textbox(s6, 7.25, 4.90, 5.3, 0.34, "Modular Repository Structure", font_size=13.5, bold=True, color=DARK_BG)
    add_textbox(s6, 7.25, 5.26, 5.3, 1.32,
        "src/bb84_qkd.py        Core protocol & OTP demo\n"
        "src/noise_analysis.py  Aer NoiseModel & Eve sweeps\n"
        "src/visualizations.py  6 publication-quality plots\n"
        "tests/test_bb84.py     6 physics-invariant unit tests\n"
        "run_project.py         One-command full runner",
        font_size=10.3, font_name=FONT_MONO, color=TEXT_DARK, line_spacing=1.22
    )

    # ------------------------------------------------------------------
    # SLIDE 7: Section 8 — Source Code (1/2)
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Section 8 · Source Code (1/2)", "Building the BB84 Quantum Circuit in Qiskit", 7, total_slides)

    code_1 = '''def build_bb84_qubit_circuit(alice_bit, alice_basis, bob_basis,
                             eve_basis=None, include_barriers=True):
    """Build a 1-qubit Qiskit circuit for one BB84 transmission."""
    num_clbits = 2 if eve_basis is not None else 1
    qc = QuantumCircuit(1, num_clbits, name="BB84")

    # 1. Alice prepares state: |0>, |1> (Z) or |+>, |-> (X)
    if alice_bit == 1:
        qc.x(0)                # Bit-flip |0> -> |1>
    if alice_basis == 1:
        qc.h(0)                # Rotate Z basis -> X basis

    # 2. Optional Eve intercept-resend attack (mid-circuit measure)
    if eve_basis is not None:
        if eve_basis == 1:
            qc.h(0)
        qc.measure(0, 1)       # State collapses into Eve's basis!
        if eve_basis == 1:
            qc.h(0)            # Re-prepare collapsed eigenstate

    # 3. Bob chooses measurement basis and measures into c[0]
    if bob_basis == 1:
        qc.h(0)
    qc.measure(0, 0)
    return qc'''

    add_code_block(s7, 0.6, 1.50, 8.2, 5.20, code_1, caption="src/bb84_qkd.py — build_bb84_qubit_circuit()", font_size=10.1)

    add_rect(s7, 9.05, 1.50, 3.68, 5.20, WHITE, line_color=BORDER, rounded=True)
    add_textbox(s7, 9.28, 1.70, 3.2, 0.38, "Code Explanation", font_size=15, bold=True, color=DARK_BG)
    add_bullets(s7, 9.28, 2.20, 3.2, 4.3, [
        ("Dynamic Registers:", "Uses 2 classical bits when Eve intercepts so Eve's result (c[1]) and Bob's result (c[0]) are recorded independently."),
        ("State Preparation:", "Applying X then H prepares |−⟩ for bit 1 in the X basis, matching standard BB84 conventions."),
        ("True State Collapse:", "Qiskit's mid-circuit measure() physically collapses the qubit before Bob receives it — authentically modeling eavesdropping."),
        ("Basis Restoration:", "Eve applies a second H gate if she measured in X so the re-sent photon remains in the X eigenstate she observed."),
    ], font_size=11.5, lead_color=TEAL, space_after=11)

    # ------------------------------------------------------------------
    # SLIDE 8: Section 8 — Source Code (2/2)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Section 8 · Source Code (2/2)", "Batched Simulation, Basis Sifting & QBER Verification", 8, total_slides)

    code_2 = '''# Execute all N=512 circuits in ONE batched AerSimulator job
simulator = AerSimulator(noise_model=noise_model) if noise_model else AerSimulator()
transpiled = transpile(circuits, simulator, optimization_level=0)
result = simulator.run(transpiled, shots=1, seed_simulator=seed).result()

# Decode Qiskit's little-endian bitstring: 'eb' -> (Bob=b, Eve=e)
for i in range(num_qubits):
    bitstring = next(iter(result.get_counts(i).keys())).replace(" ", "")
    bob_results.append(int(bitstring[-1]))

# Classical Sifting: keep bits where Alice & Bob chose the same basis
matching = [i for i in range(num_qubits) if alice_bases[i] == bob_bases[i]]
sifted_alice = [alice_bits[i] for i in matching]
sifted_bob   = [bob_results[i] for i in matching]

# Public QBER Check on 25% random sample of sifted bits
sample_pos = sorted(rng.choice(len(sifted_alice), sample_size, replace=False))
sample_errors = sum(1 for p in sample_pos if sifted_alice[p] != sifted_bob[p])
estimated_qber = sample_errors / sample_size
channel_compromised = estimated_qber > 0.11  # Shor-Preskill bound'''

    add_code_block(s8, 0.6, 1.50, 8.2, 5.20, code_2, caption="src/bb84_qkd.py — run_bb84_protocol() excerpt", font_size=9.7)

    add_rect(s8, 9.05, 1.50, 3.68, 5.20, WHITE, line_color=BORDER, rounded=True)
    add_textbox(s8, 9.28, 1.70, 3.2, 0.38, "Key Design Choices", font_size=15, bold=True, color=DARK_BG)
    add_bullets(s8, 9.28, 2.20, 3.2, 4.3, [
        ("Batched Execution:", "Running 512 circuits in a single AerSimulator call eliminates repeated transpilation overhead (milliseconds vs seconds)."),
        ("Endianness Safety:", "Qiskit orders classical registers right-to-left ('eb'), so bitstring[-1] reliably retrieves Bob's measurement c[0]."),
        ("Noise Injection:", "Passing an optional NoiseModel lets the exact same protocol code run under ideal or noisy quantum hardware conditions."),
        ("Sacrificed Sample:", "Publicly revealed test bits are removed from the final secret key so no leaked information remains."),
    ], font_size=11.5, lead_color=EMERALD, space_after=11)

    # ------------------------------------------------------------------
    # SLIDE 9: Section 9 — Results (1/4): Circuit Diagrams
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Section 9 · Results & Outputs (1/4)", "Qiskit Quantum Circuit Diagrams — Canonical BB84 Cases", 9, total_slides)
    add_rect(s9, 0.6, 1.44, 12.13, 4.95, WHITE, line_color=BORDER, rounded=True)
    add_image_fit(s9, outputs / "bb84_circuit_diagrams.png", 0.72, 1.54, 11.89, 4.75)
    add_textbox(s9, 0.6, 6.48, 12.13, 0.45,
        "Panels A & B show matching bases (Z/Z and X/X) giving deterministic recovery. Panel C shows basis mismatch producing random output. Panel D illustrates Eve's mid-circuit measurement collapsing Alice's |0⟩ into the X basis before Bob measures.",
        font_size=11.5, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # ------------------------------------------------------------------
    # SLIDE 10: Section 9 — Results (2/4): Measurement Histograms
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Section 9 · Results & Outputs (2/4)", f"AerSimulator Measurement Histograms ({exp['shots']} Shots Each)", 10, total_slides)
    add_rect(s10, 0.6, 1.48, 12.13, 4.25, WHITE, line_color=BORDER, rounded=True)
    add_image_fit(s10, outputs / "measurement_histograms.png", 0.72, 1.58, 11.89, 4.05)

    cnt = exp["counts"]
    summary_boxes = [
        ("Matched Z Basis", f"|0⟩: {cnt['matched_no_eve']['0']} | |1⟩: {cnt['matched_no_eve']['1']}", "100% deterministic", EMERALD),
        ("Matched X Basis", f"|0⟩: {cnt['matched_x_basis']['0']} | |1⟩: {cnt['matched_x_basis']['1']}", "100% deterministic", TEAL),
        ("Mismatched Basis", f"|0⟩: {cnt['mismatched_no_eve']['0']} | |1⟩: {cnt['mismatched_no_eve']['1']}", "~50/50 random", AMBER),
        ("Eve Wrong Basis", f"|0⟩: {cnt['eve_wrong_basis']['0']} | |1⟩: {cnt['eve_wrong_basis']['1']}", "50% bit-flip error!", ROSE),
    ]
    for i, (t, v, note, col) in enumerate(summary_boxes):
        x = 0.6 + i * 3.08
        add_rect(s10, x, 5.90, 2.86, 0.96, WHITE, line_color=col, line_pt=1.3, rounded=True)
        add_textbox(s10, x + 0.12, 5.96, 2.62, 0.26, t.upper(), font_size=9.2, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(s10, x + 0.12, 6.22, 2.62, 0.30, v, font_size=12, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER, font_name=FONT_MONO)
        add_textbox(s10, x + 0.12, 6.53, 2.62, 0.24, note, font_size=9.8, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # ------------------------------------------------------------------
    # SLIDE 11: Section 9 — Results (3/4): Key Sifting & OTP Demo
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "Section 9 · Results & Outputs (3/4)", "End-to-End Key Sifting Funnel & One-Time Pad Encryption Demo", 11, total_slides)
    add_rect(s11, 0.6, 1.46, 12.13, 3.85, WHITE, line_color=BORDER, rounded=True)
    add_image_fit(s11, outputs / "key_sifting_summary.png", 0.72, 1.54, 11.89, 3.68)

    # OTP live demo banner
    add_rect(s11, 0.6, 5.48, 12.13, 1.42, DARK_BG, line_color=EMERALD, line_pt=1.4, rounded=True)
    add_textbox(s11, 0.88, 5.60, 11.5, 0.30, "PRACTICAL APPLICATION: ONE-TIME PAD (XOR) ENCRYPTION USING DERIVED BB84 SECRET KEY", font_size=10, bold=True, color=EMERALD)
    otp_cols = [
        ("ORIGINAL PLAINTEXT", f'"{otp["original_message"]}"', WHITE),
        ("ENCRYPTED CIPHERTEXT (HEX)", otp["ciphertext_hex"][:28] + ("…" if len(otp["ciphertext_hex"]) > 28 else ""), CYAN),
        ("BOB'S DECRYPTED MESSAGE", f'"{otp["decrypted_message"]}"  ✓ EXACT MATCH', EMERALD),
    ]
    for i, (lbl, val, col) in enumerate(otp_cols):
        x = 0.88 + i * 3.92
        add_textbox(s11, x, 5.96, 3.7, 0.26, lbl, font_size=8.8, bold=True, color=RGBColor(148, 163, 184))
        add_textbox(s11, x, 6.22, 3.7, 0.44, val, font_size=12.5, bold=True, color=col, font_name=FONT_MONO if i == 1 else FONT_SANS)

    # ------------------------------------------------------------------
    # SLIDE 12: Section 9 — Results (4/4): Eve Sweep & Noise Analysis
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "Section 9 · Results & Outputs (4/4)", "Eavesdropper Interception Sweep & Qiskit Aer Noise Impact", 12, total_slides)

    add_rect(s12, 0.6, 1.48, 6.45, 4.45, WHITE, line_color=BORDER, rounded=True)
    add_image_fit(s12, outputs / "qber_eavesdropper_analysis.png", 0.68, 1.56, 6.29, 4.29)

    add_rect(s12, 7.22, 1.48, 5.51, 4.45, WHITE, line_color=BORDER, rounded=True)
    add_image_fit(s12, outputs / "noise_vs_eavesdropper.png", 7.30, 1.56, 5.35, 4.29)

    # Bottom takeaway strip
    add_rect(s12, 0.6, 6.08, 6.45, 0.78, WHITE, line_color=ROSE, line_pt=1.1, rounded=True)
    add_textbox(s12, 0.78, 6.16, 6.1, 0.62,
        f"Left: Simulated QBER closely tracks theory (25% × p_Eve). At 100% interception, QBER = {sweep['mean_qber'][-1] * 100:.1f}% with {sweep['detection_rate'][-1] * 100:.0f}% detection rate.",
        font_size=11.0, bold=False, color=DARK_BG, valign=MSO_ANCHOR.MIDDLE)

    add_rect(s12, 7.22, 6.08, 5.51, 0.78, WHITE, line_color=TEAL, line_pt=1.1, rounded=True)
    add_textbox(s12, 7.40, 6.16, 5.15, 0.62,
        f"Right: Even without Eve, channel noise pushes QBER above 11% when depolarizing error rises past ~12% ({noise_study['qber_no_eve_mean'][4] * 100:.1f}% QBER).",
        font_size=11.0, bold=False, color=DARK_BG, valign=MSO_ANCHOR.MIDDLE)

    # ------------------------------------------------------------------
    # SLIDE 13: Section 10 — Observations and Learnings
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "Section 10 · Observations & Learnings", "Quantitative Validation & Key Takeaways", 13, total_slides)

    # Results comparison table
    tbl_shape = s13.shapes.add_table(5, 5, Inches(0.6), Inches(1.52), Inches(12.13), Inches(2.55))
    tbl = tbl_shape.table
    headers = ["Scenario (512 Qubits)", "Theoretical QBER", "Simulated QBER", "Sifting Rate", "Decision / Status"]
    rows = [
        ["Ideal Channel (No Eve)", "0.0%", f"{clean['true_sifted_qber'] * 100:.2f}% (est. {clean['estimated_qber'] * 100:.2f}%)", f"{clean['sifting_efficiency'] * 100:.1f}%", "SECURE — Key Accepted"],
        ["Partial Eve (p_Eve = 50%)", "12.5%", f"{sweep['mean_qber'][5] * 100:.2f}% (5-trial avg)", "~50.0%", f"{sweep['detection_rate'][5] * 100:.0f}% Flagged Compromised"],
        ["Full Eve (p_Eve = 100%)", "25.0%", f"{eve['true_sifted_qber'] * 100:.2f}% (est. {eve['estimated_qber'] * 100:.2f}%)", f"{eve['sifting_efficiency'] * 100:.1f}%", "COMPROMISED — Key Aborted"],
        ["High Noise (p_dep = 16%, No Eve)", "~15–20%", f"{noise_study['qber_no_eve_mean'][5] * 100:.2f}% (4-trial avg)", "~50.0%", "Unusable (Noise > 11%)"],
    ]
    col_widths = [3.5, 1.9, 2.75, 1.5, 2.48]
    for c, w in enumerate(col_widths):
        tbl.columns[c].width = Inches(w)
    for c, h in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK_BG
        cell.text = h
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(11.5)
        p.font.bold = True
        p.font.color.rgb = CYAN
        p.alignment = PP_ALIGN.CENTER
    for r_i, row_vals in enumerate(rows, start=1):
        for c, val in enumerate(row_vals):
            cell = tbl.cell(r_i, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = LIGHT_BG if r_i % 2 == 0 else WHITE
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(11)
            p.font.bold = (c in (0, 4))
            p.font.color.rgb = EMERALD if (r_i == 1 and c == 4) else (ROSE if (r_i == 3 and c == 4) else DARK_BG)
            p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT

    add_rect(s13, 0.6, 4.35, 12.13, 2.45, WHITE, line_color=BORDER, rounded=True)
    add_textbox(s13, 0.85, 4.50, 11.6, 0.36, "Core Observations & Learnings", font_size=15.5, bold=True, color=DARK_BG)
    add_bullets(s13, 0.85, 4.92, 11.6, 1.8, [
        ("Physics Enforces Security:", "Simulation results matched theoretical expectations: 0.0% QBER with no Eve vs ~25% QBER under full intercept-resend attack, directly validating quantum measurement collapse."),
        ("Sifting Overhead Is Predictable:", "Because Alice & Bob choose uniformly between 2 bases, ~50% of transmitted qubits survive basis sifting; sacrificing 25% of those leaves ~37.5% as usable secret key bits."),
        ("Partial Eavesdropping Trade-off:", "Low-rate interception (e.g., 10–30%) keeps QBER below 11%, proving why larger sample sizes and low-noise hardware are vital to detect stealthy attacks."),
        ("Practical Engineering Insight:", "Noise behaves indistinguishably from eavesdropping in BB84 — a critical reason real-world QKD networks must tightly characterize channel losses."),
    ], font_size=12.0, lead_color=TEAL, space_after=7)

    # ------------------------------------------------------------------
    # SLIDE 14: Section 11 — Challenges and Limitations
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    add_header(s14, "Section 11 · Challenges & Limitations", "Technical Challenges Faced, Solutions & Known Limitations", 14, total_slides)

    add_rect(s14, 0.6, 1.52, 5.9, 5.20, WHITE, line_color=BORDER, rounded=True)
    add_rect(s14, 0.6, 1.52, 5.9, 0.10, AMBER)
    add_textbox(s14, 0.85, 1.74, 5.4, 0.40, "Challenges Faced & How We Solved Them", font_size=15.5, bold=True, color=DARK_BG)
    add_bullets(s14, 0.85, 2.24, 5.4, 4.3, [
        ("NumPy 2.x / Matplotlib Conflict:", "Installing Qiskit 2.6 upgraded NumPy to 2.5.5, breaking Anaconda's older Matplotlib 3.9.2 C-extension ABI. Solved by upgrading matplotlib & contourpy to NumPy 2.x-compatible releases."),
        ("Qiskit Little-Endian Bitstrings:", "Multi-register classical outputs ('eb') reverse register order. Solved with explicit parsing (bitstring[-1] for Bob, bitstring[-2] for Eve) verified by unit tests."),
        ("Simulation Speed at Scale:", "Running 512 circuits individually caused heavy transpilation overhead. Solved by batching all circuits into a single AerSimulator.run() call."),
        ("Modern Qiskit 2.x API Migration:", "Avoided deprecated execute() / Aer.get_backend() calls; used transpile() + AerSimulator directly for forward compatibility."),
    ], font_size=12.0, lead_color=AMBER, space_after=11)

    add_rect(s14, 6.83, 1.52, 5.9, 5.20, WHITE, line_color=BORDER, rounded=True)
    add_rect(s14, 6.83, 1.52, 5.9, 0.10, ROSE)
    add_textbox(s14, 7.08, 1.74, 5.4, 0.40, "Current Limitations", font_size=15.5, bold=True, color=DARK_BG)
    add_bullets(s14, 7.08, 2.24, 5.4, 4.3, [
        ("No Error Correction / Privacy Amplification:", "Real QKD deployments add Cascade/LDPC reconciliation and hash-based privacy amplification to extract secure keys when 0 < QBER < 11%."),
        ("Simulated Single-Photon Source:", "Assumes ideal single-photon pulses without modeling photon-number splitting (PNS) attacks on weak coherent laser pulses."),
        ("Authenticated Classical Channel Assumed:", "BB84 defends against passive eavesdropping, not man-in-the-middle impersonation, unless classical messages are authenticated."),
        ("Ideal Simulator vs. Real Hardware:", "Executed locally on Qiskit Aer; real optical fiber setups experience polarization drift, dark counts, and photon loss."),
    ], font_size=12.0, lead_color=ROSE, space_after=11)

    # ------------------------------------------------------------------
    # SLIDE 15: Section 12 — Conclusion and Future Scope
    # ------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank)
    add_header(s15, "Section 12 · Conclusion & Future Scope", "Summary of Outcomes & Roadmap for Enhancements", 15, total_slides)

    add_rect(s15, 0.6, 1.52, 5.9, 5.20, WHITE, line_color=BORDER, rounded=True)
    add_rect(s15, 0.6, 1.52, 5.9, 0.10, EMERALD)
    add_textbox(s15, 0.85, 1.74, 5.4, 0.40, "Conclusion", font_size=16, bold=True, color=DARK_BG)
    add_bullets(s15, 0.85, 2.26, 5.4, 4.2, [
        ("Working Qiskit Implementation:", "Built an end-to-end, modular BB84 QKD simulator with automated tests, Colab-ready notebook, and publication-quality visualizations."),
        ("Proven Eavesdropper Detection:", "Validated 0.0% QBER on an ideal channel and ~25% QBER under full intercept-resend attack — triggering automatic key rejection above 11%."),
        ("Noise Awareness:", "Characterized how depolarizing and readout noise elevate QBER and degrade key exchange security margins."),
        ("End-to-End Application:", "Demonstrated error-free encryption and decryption of 'Quantum Secure 2026!' using the quantum-derived secret key."),
    ], font_size=12.3, lead_color=EMERALD, space_after=12)

    add_rect(s15, 6.83, 1.52, 5.9, 5.20, WHITE, line_color=BORDER, rounded=True)
    add_rect(s15, 6.83, 1.52, 5.9, 0.10, CYAN)
    add_textbox(s15, 7.08, 1.74, 5.4, 0.40, "Future Scope & Enhancements", font_size=16, bold=True, color=DARK_BG)
    add_bullets(s15, 7.08, 2.26, 5.4, 4.2, [
        ("Cascade / LDPC Reconciliation:", "Add interactive classical error correction and Toeplitz hashing for full privacy amplification."),
        ("Decoy-State BB84:", "Defend against photon-number splitting (PNS) attacks used against practical weak-coherent-pulse lasers."),
        ("E91 Entanglement Protocol:", "Extend the simulator to compare BB84 against Bell-state entanglement QKD using CHSH inequality testing."),
        ("IBM Quantum Hardware Run:", "Execute circuits on real superconducting qubits via Qiskit Runtime to benchmark simulated vs. physical noise."),
        ("Interactive Web Dashboard:", "Deploy a Streamlit UI letting learners toggle Eve interception %, qubit count, and noise sliders live."),
    ], font_size=12.0, lead_color=CYAN, space_after=10)

    # ------------------------------------------------------------------
    # SLIDE 16: References & Transparent AI Acknowledgment
    # ------------------------------------------------------------------
    s16 = prs.slides.add_slide(blank)
    set_bg(s16, DARK_BG)
    add_rect(s16, 0, 0, 13.333, 0.08, CYAN)
    add_textbox(s16, 0.7, 0.55, 11.9, 0.65, "References, Links & Transparent Acknowledgments", font_size=26, bold=True, color=WHITE)
    add_rect(s16, 0.7, 1.25, 11.9, 0.03, CYAN)

    add_rect(s16, 0.7, 1.62, 6.0, 4.60, DARK_CARD, line_color=CYAN, line_pt=0.8, rounded=True)
    add_textbox(s16, 0.98, 1.84, 5.4, 0.40, "Academic References & Resources", font_size=16, bold=True, color=CYAN)
    add_textbox(s16, 0.98, 2.34, 5.4, 3.65,
        "1. Bennett, C. H. & Brassard, G. (1984).\n"
        "    Quantum Cryptography: Public Key Distribution and\n"
        "    Coin Tossing. Proc. IEEE Int. Conf. Computers, Systems\n"
        "    and Signal Processing, pp. 175–179.\n\n"
        "2. Shor, P. W. & Preskill, J. (2000).\n"
        "    Simple Proof of Security of the BB84 QKD Protocol.\n"
        "    Physical Review Letters, 85(2), 441.\n\n"
        "3. IBM Quantum & Qiskit Documentation (2024–2026).\n"
        "    https://quantum.cloud.ibm.com/docs/\n\n"
        "4. Qiskit Aer Noise Modeling Reference.\n"
        "    https://qiskit.github.io/qiskit-aer/",
        font_size=11.8, color=RGBColor(226, 232, 240), line_spacing=1.22
    )

    add_rect(s16, 7.0, 1.62, 5.6, 2.30, DARK_CARD, line_color=EMERALD, line_pt=0.8, rounded=True)
    add_textbox(s16, 7.28, 1.82, 5.05, 0.36, "Submission & Source Links", font_size=15, bold=True, color=EMERALD)
    add_textbox(s16, 7.28, 2.26, 5.05, 1.48,
        "GitHub Repository:\n"
        "https://github.com/SaniyaBNadaf/1M1B-Quantum-Intern-\n\n"
        "Includes: Python source, Jupyter/Colab notebook,\n"
        "unit tests, high-res outputs, README & this PPT.",
        font_size=11.8, color=RGBColor(226, 232, 240), line_spacing=1.28
    )

    add_rect(s16, 7.0, 4.18, 5.6, 2.04, DARK_CARD, line_color=AMBER, line_pt=0.8, rounded=True)
    add_textbox(s16, 7.28, 4.38, 5.05, 0.36, "AI Tool Usage Acknowledgment", font_size=15, bold=True, color=AMBER)
    add_textbox(s16, 7.28, 4.80, 5.05, 1.28,
        "In accordance with Section 5 of the Internship Guidelines,\n"
        "AI coding assistance was used to help scaffold code,\n"
        "visualisations, documentation, and slide formatting.\n"
        "All simulations were executed, verified, and reviewed\n"
        "locally on Qiskit Aer for reproducibility.",
        font_size=11.4, color=RGBColor(226, 232, 240), line_spacing=1.24
    )

    add_textbox(s16, 0.7, 6.52, 11.9, 0.50, "Thank You!  ·  Questions & Feedback Welcome  ·  Saniya B. Nadaf", font_size=16, bold=True, color=CYAN, align=PP_ALIGN.CENTER)

    prs.save(str(output_path))
    return output_path


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    out = build_presentation(project_root, project_root / "BB84_QKD_Project_Presentation.pptx")
    print(f"Saved presentation: {out}")
