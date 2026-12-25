"""Visualization generators for the BB84 QKD project.

Creates high-resolution PNG figures stored in `outputs/`:
1. bb84_circuit_diagrams.png    - Qiskit quantum circuits for key BB84 scenarios
2. bloch_sphere_states.png      - The 4 BB84 qubit states on the Bloch sphere
3. measurement_histograms.png   - Shot counts: matched vs mismatched vs Eve attack
4. qber_eavesdropper_analysis.png - QBER & detection rate vs Eve interception prob
5. noise_vs_eavesdropper.png    - Depolarizing/readout noise with and without Eve
6. key_sifting_summary.png      - Protocol bit-funnel & key security comparison
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

from src.bb84_qkd import BB84Result, build_bb84_qubit_circuit, SHOR_PRESKILL_QBER_THRESHOLD


# Cohesive scientific color palette
NAVY = "#0F172A"
SLATE = "#334155"
TEAL = "#0EA5E9"
CYAN = "#06B6D4"
EMERALD = "#10B981"
AMBER = "#F59E0B"
ROSE = "#EF4444"
INDIGO = "#6366F1"
LIGHT_BG = "#F8FAFC"


def _apply_clean_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.facecolor": "#FFFFFF",
            "figure.facecolor": "#FFFFFF",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
            "axes.grid": True,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.linewidth": 0.6,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10.5,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
        }
    )


def plot_bb84_circuits(output_path: Path) -> Path:
    """Render four canonical BB84 Qiskit quantum circuits in a 2x2 grid."""
    _apply_clean_style()
    specs = [
        ("A. Z-Basis Match (Bit=0, Alice=+, Bob=+)", build_bb84_qubit_circuit(0, 0, 0)),
        ("B. X-Basis Match (Bit=1, Alice=x, Bob=x)", build_bb84_qubit_circuit(1, 1, 1)),
        ("C. Basis Mismatch (Bit=0, Alice=+, Bob=x)", build_bb84_qubit_circuit(0, 0, 1)),
        ("D. Eve Intercept-Resend (Alice=+, Eve=x, Bob=+)", build_bb84_qubit_circuit(0, 0, 0, eve_basis=1)),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 6.8), dpi=200)
    fig.suptitle(
        "BB84 Quantum Key Distribution — Qiskit Circuit Diagrams",
        fontsize=14.5,
        fontweight="bold",
        color=NAVY,
        y=0.98,
    )

    for ax, (title, qc) in zip(axes.flat, specs):
        qc.draw(output="mpl", ax=ax, fold=-1)
        ax.set_title(title, fontsize=10.8, fontweight="bold", color=SLATE, pad=10)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return output_path


def plot_bb84_bloch_sphere(output_path: Path) -> Path:
    """Plot the four BB84 states (|0>, |1>, |+>, |->) on a 3D Bloch sphere."""
    _apply_clean_style()
    fig = plt.figure(figsize=(8.6, 6.4), dpi=200)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor("#FFFFFF")

    # Wireframe unit sphere
    u = np.linspace(0, 2 * np.pi, 48)
    v = np.linspace(0, np.pi, 24)
    xs = np.outer(np.cos(u), np.sin(v))
    ys = np.outer(np.sin(u), np.sin(v))
    zs = np.outer(np.ones_like(u), np.cos(v))
    ax.plot_wireframe(xs, ys, zs, color="#CBD5E1", alpha=0.35, linewidth=0.6)

    # Equatorial & meridian circles
    t = np.linspace(0, 2 * np.pi, 100)
    ax.plot(np.cos(t), np.sin(t), np.zeros_like(t), color="#94A3B8", linestyle="--", linewidth=0.9)
    ax.plot(np.cos(t), np.zeros_like(t), np.sin(t), color="#94A3B8", linestyle=":", linewidth=0.9)
    ax.plot(np.zeros_like(t), np.cos(t), np.sin(t), color="#94A3B8", linestyle=":", linewidth=0.9)

    # Coordinate axes
    axis_lim = 1.25
    ax.plot([-axis_lim, axis_lim], [0, 0], [0, 0], color="#475569", linewidth=1.0)
    ax.plot([0, 0], [-axis_lim, axis_lim], [0, 0], color="#475569", linewidth=1.0)
    ax.plot([0, 0], [0, 0], [-axis_lim, axis_lim], color="#475569", linewidth=1.0)
    ax.text(1.36, 0, 0, "X", color=SLATE, fontsize=10, fontweight="bold")
    ax.text(0, 1.36, 0, "Y", color=SLATE, fontsize=10, fontweight="bold")
    ax.text(0, 0, 1.36, "Z", color=SLATE, fontsize=10, fontweight="bold")

    # Four BB84 states
    states = [
        ((0, 0, 1), "|0⟩  (Z basis, bit 0)", TEAL, (0.08, 0.08, 1.08)),
        ((0, 0, -1), "|1⟩  (Z basis, bit 1)", TEAL, (0.08, 0.08, -1.16)),
        ((1, 0, 0), "|+⟩  (X basis, bit 0)", ROSE, (1.12, -0.22, -0.28)),
        ((-1, 0, 0), "|−⟩  (X basis, bit 1)", ROSE, (-1.28, -0.1, 0.14)),
    ]

    for (vx, vy, vz), label, color, (tx, ty, tz) in states:
        ax.quiver(0, 0, 0, vx, vy, vz, color=color, linewidth=3.0, arrow_length_ratio=0.14)
        ax.scatter([vx], [vy], [vz], color=color, s=65, zorder=5)
        ax.text(tx, ty, tz, label, color=color, fontsize=9.8, fontweight="bold")

    legend_handles = [
        mpatches.Patch(color=TEAL, label="Rectilinear / Z Basis (+)  :  |0⟩, |1⟩"),
        mpatches.Patch(color=ROSE, label="Diagonal / X Basis (×)  :  |+⟩ = H|0⟩, |−⟩ = HX|0⟩"),
    ]
    ax.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.5, -0.06), frameon=True, fontsize=9.5)
    ax.set_title("The Four BB84 Qubit Encoding States on the Bloch Sphere", fontsize=13.5, fontweight="bold", color=NAVY, pad=12)

    ax.set_box_aspect([1, 1, 1])
    ax.set_xlim([-1.35, 1.35])
    ax.set_ylim([-1.35, 1.35])
    ax.set_zlim([-1.35, 1.35])
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([])
    ax.view_init(elev=22, azim=35)

    plt.tight_layout()
    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return output_path


def plot_measurement_histograms(
    exp_counts: Dict[str, Dict[str, int]],
    shots: int,
    output_path: Path,
) -> Path:
    """Plot shot-count histograms comparing matched, mismatched, and Eve-attacked circuits."""
    _apply_clean_style()
    panels = [
        ("matched_no_eve", "Matched Z Basis (No Eve)\nAlice: |0⟩ (+), Bob: (+)", EMERALD, "Expected: 100% |0⟩"),
        ("matched_x_basis", "Matched X Basis (No Eve)\nAlice: |−⟩ (×), Bob: (×)", TEAL, "Expected: 100% |1⟩"),
        ("mismatched_no_eve", "Mismatched Basis (No Eve)\nAlice: |0⟩ (+), Bob: (×)", AMBER, "Expected: ~50% / 50%"),
        ("eve_wrong_basis", "Eve Intercept-Resend\nAlice: |0⟩ (+), Eve: (×), Bob: (+)", ROSE, "Expected: ~50% / 50% Error!"),
    ]

    fig, axes = plt.subplots(1, 4, figsize=(15.0, 4.4), dpi=200, sharey=True)
    fig.suptitle(
        f"Qiskit Aer Measurement Histograms ({shots} Shots Each) — Basis & Eavesdropping Effects",
        fontsize=13.5,
        fontweight="bold",
        color=NAVY,
        y=1.02,
    )

    for ax, (key, title, color, note) in zip(axes, panels):
        counts = exp_counts[key]
        labels = ["|0⟩", "|1⟩"]
        vals = [counts.get("0", 0), counts.get("1", 0)]
        bars = ax.bar(labels, vals, color=color, width=0.56, edgecolor=NAVY, linewidth=0.7, alpha=0.92)
        ax.set_title(title, fontsize=10, fontweight="bold", color=SLATE)
        ax.set_ylim(0, shots * 1.27)
        ax.grid(axis="x", visible=False)
        ax.set_xlabel("Bob's Outcome")
        if ax is axes[0]:
            ax.set_ylabel("Measurement Counts")

        for bar, v in zip(bars, vals):
            pct = 100.0 * v / shots
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                v + shots * 0.025,
                f"{v}\n({pct:.1f}%)",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
                color=NAVY,
            )

        ax.text(
            0.5,
            0.96,
            note,
            transform=ax.transAxes,
            ha="center",
            va="top",
            fontsize=8.2,
            color=SLATE,
            bbox=dict(boxstyle="round,pad=0.25", facecolor=LIGHT_BG, edgecolor="#CBD5E1"),
        )

    plt.tight_layout()
    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return output_path


def plot_qber_eavesdropper_sweep(sweep_data: Dict[str, List[float]], output_path: Path) -> Path:
    """Plot QBER and eavesdropper detection rate as Eve intercepts 0%–100% of qubits."""
    _apply_clean_style()
    probs_pct = [p * 100 for p in sweep_data["intercept_probs"]]
    mean_pct = [q * 100 for q in sweep_data["mean_qber"]]
    std_pct = [s * 100 for s in sweep_data["std_qber"]]
    theo_pct = [t * 100 for t in sweep_data["theoretical_qber"]]
    det_pct = [d * 100 for d in sweep_data["detection_rate"]]
    thresh_pct = sweep_data["threshold"] * 100

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.1), dpi=200)
    fig.suptitle(
        "BB84 Eavesdropper Detection Analysis — Intercept-Resend Attack Sweep",
        fontsize=13.8,
        fontweight="bold",
        color=NAVY,
        y=1.01,
    )

    # Left: QBER vs Eve Interception Probability
    ax1.errorbar(
        probs_pct,
        mean_pct,
        yerr=std_pct,
        fmt="o-",
        color=ROSE,
        ecolor="#FCA5A5",
        elinewidth=2,
        capsize=4,
        linewidth=2.3,
        markersize=6.5,
        label="Simulated QBER (Mean ± Std)",
    )
    ax1.plot(probs_pct, theo_pct, "--", color=NAVY, linewidth=1.8, label="Theoretical: QBER = 25% × p_Eve")
    ax1.axhline(thresh_pct, color=AMBER, linestyle="-.", linewidth=2.0, label=f"Shor-Preskill Threshold ({thresh_pct:.0f}%)")
    ax1.axhspan(thresh_pct, 32, color="#FEF2F2", alpha=0.55, zorder=0)
    ax1.text(56, 29.0, "Unsafe Zone — Key Rejected", color="#B91C1C", fontsize=8.8, fontweight="bold")
    ax1.text(56, 2.0, "Safe Zone — Key Accepted", color="#047857", fontsize=8.8, fontweight="bold")
    ax1.set_title("QBER vs. Eve Interception Probability", color=SLATE)
    ax1.set_xlabel("Eve Interception Probability (%)")
    ax1.set_ylabel("Quantum Bit Error Rate — QBER (%)")
    ax1.set_xlim(-3, 103)
    ax1.set_ylim(-1, 32)
    ax1.legend(loc="upper left", fontsize=8.6, frameon=True)

    # Right: Detection Rate (%)
    bars = ax2.bar(probs_pct, det_pct, width=7.5, color=[EMERALD if d < 50 else ROSE for d in det_pct], edgecolor=NAVY, linewidth=0.6, alpha=0.9)
    ax2.set_title("Eve Detection Rate (Flagged QBER > 11%)", color=SLATE)
    ax2.set_xlabel("Eve Interception Probability (%)")
    ax2.set_ylabel("Runs Flagged as Compromised (%)")
    ax2.set_xlim(-6, 106)
    ax2.set_ylim(0, 118)
    ax2.set_xticks(probs_pct[::2])
    ax2.grid(axis="x", visible=False)
    for bar, d in zip(bars, det_pct):
        if d > 0:
            ax2.text(
                bar.get_x() + bar.get_width() / 2,
                d + 2.5,
                f"{d:.0f}%",
                ha="center",
                va="bottom",
                fontsize=8.2,
                fontweight="bold",
                color=NAVY,
            )

    plt.tight_layout()
    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return output_path


def plot_noise_vs_eve(noise_data: Dict[str, object], output_path: Path) -> Path:
    """Plot QBER under Qiskit Aer depolarizing + readout noise with and without Eve."""
    _apply_clean_style()
    dep_pct = [p * 100 for p in noise_data["depolarizing_probs"]]  # type: ignore[index]
    no_eve = [q * 100 for q in noise_data["qber_no_eve_mean"]]  # type: ignore[index]
    no_eve_std = [s * 100 for s in noise_data["qber_no_eve_std"]]  # type: ignore[index]
    with_eve = [q * 100 for q in noise_data["qber_with_eve_mean"]]  # type: ignore[index]
    with_eve_std = [s * 100 for s in noise_data["qber_with_eve_std"]]  # type: ignore[index]
    thresh = float(noise_data["threshold"]) * 100  # type: ignore[arg-type]

    fig, ax = plt.subplots(figsize=(9.6, 5.4), dpi=200)
    ax.errorbar(
        dep_pct,
        no_eve,
        yerr=no_eve_std,
        fmt="s-",
        color=TEAL,
        ecolor="#BAE6FD",
        elinewidth=2,
        capsize=4,
        linewidth=2.4,
        markersize=7,
        label="No Eve (Hardware / Channel Noise Only)",
    )
    ax.errorbar(
        dep_pct,
        with_eve,
        yerr=with_eve_std,
        fmt="o-",
        color=ROSE,
        ecolor="#FECACA",
        elinewidth=2,
        capsize=4,
        linewidth=2.4,
        markersize=7,
        label="With Full Eve Intercept-Resend + Noise",
    )
    ax.axhline(thresh, color=AMBER, linestyle="--", linewidth=2.0, label=f"Security Threshold ({thresh:.0f}% QBER)")
    ax.axhspan(0, thresh, color="#ECFDF5", alpha=0.55, zorder=0)
    ax.text(13.5, 2.2, "Secure Key Extraction Possible", color="#047857", fontsize=9, fontweight="bold", ha="center")
    ax.text(13.8, 39.2, "Noise Masks Eve\nAbove High Error Rates", color="#991B1B", fontsize=8.8, fontweight="bold", ha="center")

    ax.set_title("Impact of Realistic Quantum Channel Noise (Qiskit Aer NoiseModel) on BB84 QBER", fontsize=12.8, fontweight="bold", color=NAVY, pad=12)
    ax.set_xlabel("Gate Depolarizing Error Rate (%)  [+ Readout Error = 0.25× Depolarizing]")
    ax.set_ylabel("Quantum Bit Error Rate — QBER (%)")
    ax.set_xlim(-0.8, 21.0)
    ax.set_ylim(-1, 46)
    ax.legend(loc="upper left", fontsize=9.3, frameon=True)

    plt.tight_layout()
    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return output_path


def plot_key_sifting_summary(
    clean_result: BB84Result,
    eve_result: BB84Result,
    output_path: Path,
) -> Path:
    """Visualize the BB84 protocol bit-funnel and clean vs compromised QBER comparison."""
    _apply_clean_style()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 4.9), dpi=200)
    fig.suptitle(
        f"End-to-End BB84 Protocol Summary ({clean_result.num_qubits} Transmitted Qubits)",
        fontsize=13.6,
        fontweight="bold",
        color=NAVY,
        y=1.01,
    )

    # Left: Key sifting funnel (No Eve run)
    stages = ["Raw Qubits\nSent", "Sifted Key\n(Same Basis)", "Public Sample\n(Sacrificed)", "Final Secret\nKey"]
    counts = [
        clean_result.num_qubits,
        len(clean_result.sifted_alice_key),
        len(clean_result.sample_indices),
        len(clean_result.final_alice_key),
    ]
    colors = [INDIGO, TEAL, AMBER, EMERALD]
    bars = ax1.bar(stages, counts, color=colors, width=0.58, edgecolor=NAVY, linewidth=0.7)
    ax1.set_title("Protocol Key-Sifting Funnel (Secure Channel)", color=SLATE)
    ax1.set_ylabel("Number of Bits / Qubits")
    ax1.set_ylim(0, clean_result.num_qubits * 1.18)
    ax1.grid(axis="x", visible=False)
    for bar, c in zip(bars, counts):
        pct = 100.0 * c / clean_result.num_qubits
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            c + clean_result.num_qubits * 0.025,
            f"{c}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9.2,
            fontweight="bold",
            color=NAVY,
        )

    # Right: Clean vs Full Eve QBER comparison
    labels = ["No Eve\n(Secure Channel)", "With Full Eve\n(Intercept-Resend)"]
    est_qber = [clean_result.estimated_qber * 100, eve_result.estimated_qber * 100]
    true_qber = [clean_result.true_sifted_qber * 100, eve_result.true_sifted_qber * 100]

    x = np.arange(len(labels))
    w = 0.34
    b1 = ax2.bar(x - w / 2, est_qber, width=w, color=CYAN, edgecolor=NAVY, linewidth=0.7, label="Estimated QBER (Public Sample)")
    b2 = ax2.bar(x + w / 2, true_qber, width=w, color=ROSE, edgecolor=NAVY, linewidth=0.7, label="True Sifted QBER")
    ax2.axhline(SHOR_PRESKILL_QBER_THRESHOLD * 100, color=AMBER, linestyle="--", linewidth=2.0, label="11% Security Threshold")

    for bars_group in (b1, b2):
        for bar in bars_group:
            h = bar.get_height()
            ax2.text(
                bar.get_x() + bar.get_width() / 2,
                h + 0.8,
                f"{h:.1f}%",
                ha="center",
                va="bottom",
                fontsize=9.2,
                fontweight="bold",
                color=NAVY,
            )

    ax2.set_title("QBER Comparison: Clean vs. Eavesdropped Channel", color=SLATE)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels)
    ax2.set_ylabel("Quantum Bit Error Rate (%)")
    ax2.set_ylim(0, max(max(est_qber), max(true_qber), 25) + 9)
    ax2.grid(axis="x", visible=False)
    ax2.legend(loc="upper left", fontsize=8.6, frameon=True)

    plt.tight_layout()
    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return output_path
