"""Generate the Colab-ready Jupyter notebook `BB84_Quantum_Key_Distribution.ipynb`."""

from __future__ import annotations

import json
from pathlib import Path


def md_cell(source: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in source.splitlines()],
    }


def code_cell(source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in source.splitlines()],
    }


def build_notebook(output_path: Path) -> Path:
    cells = [
        md_cell(
            """# BB84 Quantum Key Distribution (QKD) Simulator
**1M1B Quantum Computing Virtual Internship — Intermediate Level Project**

- **Author:** Saniya B. Nadaf
- **Repository:** https://github.com/SaniyaBNadaf/1M1B-Quantum-Intern-
- **Date:** December 25, 2026

## Problem Statement
Classical public-key cryptosystems (RSA, Diffie–Hellman, ECC) rely on mathematical hardness assumptions threatened by Shor's algorithm on future quantum computers, and classical communication channels cannot physically detect passive eavesdropping.

This notebook implements the **BB84 Quantum Key Distribution (QKD)** protocol using **Qiskit** and **Qiskit Aer** to demonstrate:
1. Superposition, basis encoding ($Z$ and $X$), and measurement collapse
2. Intercept-resend eavesdropper (**Eve**) detection via **QBER** and the **11% Shor–Preskill threshold**
3. Realistic hardware/channel noise analysis using Qiskit Aer's `NoiseModel`
4. Practical encrypted messaging using the derived quantum secret key (**One-Time Pad XOR**)"""
        ),
        md_cell("## 1. Environment Setup (Colab & Local Ready)\nUncomment the `pip install` line below when running on Google Colab."),
        code_cell(
            """# Uncomment if running in Google Colab or a fresh environment:
# !pip install -q qiskit qiskit-aer numpy matplotlib scipy pylatexenc

import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import qiskit
import qiskit_aer

print(f"Python:     {sys.version.split()[0]}")
print(f"Qiskit:     {qiskit.__version__}")
print(f"Qiskit Aer: {qiskit_aer.__version__}")"""
        ),
        md_cell(
            """## 2. Core BB84 Circuit Builder & Protocol Helpers
Each qubit is prepared by Alice in one of four states:
- **Z basis (`+`)**: bit `0` → $|0\\rangle$, bit `1` → $X|0\\rangle = |1\\rangle$
- **X basis (`×`)**: bit `0` → $H|0\\rangle = |+\\rangle$, bit `1` → $HX|0\\rangle = |-\\rangle$

When Eve intercepts a qubit mid-channel, she rotates to her guessed basis, performs a **mid-circuit measurement** (collapsing the quantum state), and re-prepares the state before forwarding it to Bob."""
        ),
        code_cell(
            """from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

SHOR_PRESKILL_QBER_THRESHOLD = 0.11

def build_bb84_qubit_circuit(alice_bit, alice_basis, bob_basis, eve_basis=None, include_barriers=True):
    num_clbits = 2 if eve_basis is not None else 1
    qc = QuantumCircuit(1, num_clbits, name="BB84")
    # Alice prepares qubit
    if alice_bit == 1:
        qc.x(0)
    if alice_basis == 1:
        qc.h(0)
    if include_barriers:
        qc.barrier(label="Alice")
    # Optional Eve intercept-resend
    if eve_basis is not None:
        if eve_basis == 1:
            qc.h(0)
        qc.measure(0, 1)
        if eve_basis == 1:
            qc.h(0)
        if include_barriers:
            qc.barrier(label="Eve")
    # Bob measures qubit
    if bob_basis == 1:
        qc.h(0)
    qc.measure(0, 0)
    return qc

def run_bb84(num_qubits=512, eve_present=False, eve_intercept_prob=1.0,
             sample_fraction=0.25, noise_model=None, seed=42):
    rng = np.random.default_rng(seed)
    alice_bits = rng.integers(0, 2, size=num_qubits).tolist()
    alice_bases = rng.integers(0, 2, size=num_qubits).tolist()
    bob_bases = rng.integers(0, 2, size=num_qubits).tolist()
    eve_bases = [
        int(rng.integers(0, 2)) if (eve_present and rng.random() < eve_intercept_prob) else None
        for _ in range(num_qubits)
    ]

    circuits = [
        build_bb84_qubit_circuit(alice_bits[i], alice_bases[i], bob_bases[i], eve_bases[i], include_barriers=False)
        for i in range(num_qubits)
    ]
    sim = AerSimulator(noise_model=noise_model) if noise_model else AerSimulator()
    tqc = transpile(circuits, sim, optimization_level=0)
    result = sim.run(tqc, shots=1, seed_simulator=int(seed)).result()

    bob_results = [
        int(next(iter(result.get_counts(i).keys())).replace(" ", "")[-1])
        for i in range(num_qubits)
    ]

    matching = [i for i in range(num_qubits) if alice_bases[i] == bob_bases[i]]
    sifted_a = [alice_bits[i] for i in matching]
    sifted_b = [bob_results[i] for i in matching]

    sample_size = max(1, int(round(len(sifted_a) * sample_fraction)))
    sample_pos = set(rng.choice(len(sifted_a), size=sample_size, replace=False).tolist())
    sample_err = sum(1 for p in sample_pos if sifted_a[p] != sifted_b[p])
    est_qber = sample_err / sample_size
    true_qber = sum(1 for a, b in zip(sifted_a, sifted_b) if a != b) / len(sifted_a)

    final_a = [bit for p, bit in enumerate(sifted_a) if p not in sample_pos]
    final_b = [bit for p, bit in enumerate(sifted_b) if p not in sample_pos]
    return {
        "sifted_len": len(sifted_a),
        "sifting_eff": len(sifted_a) / num_qubits,
        "sample_size": sample_size,
        "est_qber": est_qber,
        "true_qber": true_qber,
        "compromised": est_qber > SHOR_PRESKILL_QBER_THRESHOLD,
        "final_alice_key": final_a,
        "final_bob_key": final_b,
        "match_rate": sum(1 for a, b in zip(final_a, final_b) if a == b) / len(final_a),
    }"""
        ),
        md_cell("## 3. Visualise Canonical BB84 Quantum Circuits"),
        code_cell(
            """fig, axes = plt.subplots(2, 2, figsize=(13, 6.2))
specs = [
    ("Z-Basis Match (Bit=0, +, +)", build_bb84_qubit_circuit(0, 0, 0)),
    ("X-Basis Match (Bit=1, x, x)", build_bb84_qubit_circuit(1, 1, 1)),
    ("Basis Mismatch (Bit=0, +, x)", build_bb84_qubit_circuit(0, 0, 1)),
    ("Eve Intercept-Resend (+, Eve=x, +)", build_bb84_qubit_circuit(0, 0, 0, eve_basis=1)),
]
for ax, (title, qc) in zip(axes.flat, specs):
    qc.draw(output="mpl", ax=ax, fold=-1)
    ax.set_title(title, fontsize=10.5, fontweight="bold")
plt.tight_layout()
plt.show()"""
        ),
        md_cell("## 4. Run 1024-Shot Basis Measurement Experiments\nVerify that matched bases are deterministic (100% fidelity) whereas mismatched bases and Eve's wrong-basis interception yield ~50/50 random results."),
        code_cell(
            """sim = AerSimulator()
cases = {
    "Matched Z (No Eve)": build_bb84_qubit_circuit(0, 0, 0, include_barriers=False),
    "Matched X (No Eve)": build_bb84_qubit_circuit(1, 1, 1, include_barriers=False),
    "Mismatched (No Eve)": build_bb84_qubit_circuit(0, 0, 1, include_barriers=False),
    "Eve Wrong Basis": build_bb84_qubit_circuit(0, 0, 0, eve_basis=1, include_barriers=False),
}
res = sim.run(transpile(list(cases.values()), sim, optimization_level=0), shots=1024, seed_simulator=42).result()

fig, axes = plt.subplots(1, 4, figsize=(14, 3.8), sharey=True)
colors = ["#10B981", "#0EA5E9", "#F59E0B", "#EF4444"]
for i, ((name, _), color) in enumerate(zip(cases.items(), colors)):
    bob_counts = {"0": 0, "1": 0}
    for k, v in res.get_counts(i).items():
        bob_bit = k.replace(" ", "")[-1]
        bob_counts[bob_bit] = bob_counts.get(bob_bit, 0) + v
    print(f"{name:22s}: {bob_counts}")
    axes[i].bar(["|0>", "|1>"], [bob_counts["0"], bob_counts["1"]], color=color, edgecolor="#0F172A")
    axes[i].set_title(name, fontsize=10, fontweight="bold")
    axes[i].set_ylim(0, 1180)
axes[0].set_ylabel("Counts (1024 shots)")
plt.tight_layout()
plt.show()"""
        ),
        md_cell("## 5. Full BB84 Protocol: No Eve vs. Full Eavesdropper Attack (512 Qubits)"),
        code_cell(
            """clean_run = run_bb84(num_qubits=512, eve_present=False, seed=42)
eve_run = run_bb84(num_qubits=512, eve_present=True, eve_intercept_prob=1.0, seed=42)

print("=== CLEAN CHANNEL (NO EVE) ===")
print(f"Sifted Key: {clean_run['sifted_len']} bits ({clean_run['sifting_eff']*100:.1f}%)")
print(f"Estimated QBER: {clean_run['est_qber']*100:.2f}% | True QBER: {clean_run['true_qber']*100:.2f}%")
print(f"Status: {'COMPROMISED' if clean_run['compromised'] else 'SECURE'}")
print(f"Final Key: {len(clean_run['final_alice_key'])} bits | Match Rate: {clean_run['match_rate']*100:.2f}%")

print("\\n=== EAVESDROPPED CHANNEL (100% EVE) ===")
print(f"Sifted Key: {eve_run['sifted_len']} bits ({eve_run['sifting_eff']*100:.1f}%)")
print(f"Estimated QBER: {eve_run['est_qber']*100:.2f}% | True QBER: {eve_run['true_qber']*100:.2f}%")
print(f"Status: {'COMPROMISED (Eve Detected!)' if eve_run['compromised'] else 'SECURE'}")"""
        ),
        md_cell("## 6. Practical Application: One-Time Pad (XOR) Message Encryption"),
        code_cell(
            """def xor_encrypt_decrypt(message, key_bits):
    msg_bits = [int(b) for byte in message.encode("utf-8") for b in f"{byte:08b}"]
    used_key = (key_bits * ((len(msg_bits) // len(key_bits)) + 1))[:len(msg_bits)]
    cipher_bits = [m ^ k for m, k in zip(msg_bits, used_key)]
    cipher_bytes = bytes(int("".join(str(b) for b in cipher_bits[i:i+8]), 2) for i in range(0, len(cipher_bits), 8))
    plain_bits = [c ^ k for c, k in zip(cipher_bits, used_key)]
    plain_bytes = bytes(int("".join(str(b) for b in plain_bits[i:i+8]), 2) for i in range(0, len(plain_bits), 8))
    return cipher_bytes.hex().upper(), plain_bytes.decode("utf-8")

secret_msg = "Quantum Secure 2026!"
cipher_hex, recovered = xor_encrypt_decrypt(secret_msg, clean_run["final_alice_key"])
print("Original Message :", secret_msg)
print("Ciphertext (HEX) :", cipher_hex)
print("Decrypted Message:", recovered)
assert recovered == secret_msg"""
        ),
        md_cell("## 7. Eve Interception Sweep (0%–100%) & Qiskit Aer Noise Analysis"),
        code_cell(
            """probs = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
qbers_eve = [run_bb84(512, eve_present=(p > 0), eve_intercept_prob=p, seed=100 + i)["true_qber"] * 100 for i, p in enumerate(probs)]

dep_probs = [0.0, 0.04, 0.08, 0.12, 0.16, 0.20]
qbers_noise_clean, qbers_noise_eve = [], []
for idx, p_dep in enumerate(dep_probs):
    nm = None
    if p_dep > 0:
        nm = NoiseModel()
        nm.add_all_qubit_quantum_error(depolarizing_error(p_dep, 1), ["x", "h"])
        p_ro = p_dep * 0.25
        nm.add_all_qubit_readout_error(ReadoutError([[1 - p_ro, p_ro], [p_ro, 1 - p_ro]]))
    qbers_noise_clean.append(run_bb84(512, False, noise_model=nm, seed=500 + idx)["true_qber"] * 100)
    qbers_noise_eve.append(run_bb84(512, True, 1.0, noise_model=nm, seed=600 + idx)["true_qber"] * 100)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.5))
ax1.plot([p * 100 for p in probs], qbers_eve, "o-", color="#EF4444", linewidth=2.2, label="Simulated QBER")
ax1.plot([p * 100 for p in probs], [25 * p for p in probs], "--", color="#0F172A", label="Theory (25% × p_Eve)")
ax1.axhline(11, color="#F59E0B", linestyle="-.", label="11% Threshold")
ax1.set_title("QBER vs. Eve Interception Probability")
ax1.set_xlabel("Eve Interception Probability (%)")
ax1.set_ylabel("QBER (%)")
ax1.legend()
ax1.grid(True, linestyle="--", alpha=0.5)

ax2.plot([p * 100 for p in dep_probs], qbers_noise_clean, "s-", color="#0EA5E9", linewidth=2.2, label="No Eve + Noise")
ax2.plot([p * 100 for p in dep_probs], qbers_noise_eve, "o-", color="#EF4444", linewidth=2.2, label="Full Eve + Noise")
ax2.axhline(11, color="#F59E0B", linestyle="-.", label="11% Threshold")
ax2.set_title("Impact of Qiskit Aer NoiseModel")
ax2.set_xlabel("Depolarizing Error Rate (%)")
ax2.set_ylabel("QBER (%)")
ax2.legend()
ax2.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.show()"""
        ),
        md_cell(
            """## 8. Key Observations & Conclusion
- **Clean channel:** 0.0% QBER and 100% key match after sifting (~50% sifting efficiency).
- **Full Eve intercept-resend:** ~25% QBER, decisively crossing the 11% Shor–Preskill bound and flagging the channel as compromised.
- **Noisy channel:** High depolarizing/readout error raises QBER above 11% even without an attacker, demonstrating why low-noise hardware and error reconciliation are essential in real-world QKD networks.

## References & Acknowledgments
1. Bennett, C. H. & Brassard, G. (1984). *Quantum Cryptography: Public Key Distribution and Coin Tossing.*
2. Shor, P. W. & Preskill, J. (2000). *Simple Proof of Security of the BB84 QKD Protocol.* PRL 85(2), 441.
3. IBM Qiskit & Qiskit Aer documentation.
4. **AI Tool Acknowledgment:** AI coding assistance was used to help structure code, documentation, and visualisations; all quantum simulations and tests were executed and verified locally on Qiskit Aer."""
        ),
    ]

    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.12",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    output_path.write_text(json.dumps(nb, indent=2), encoding="utf-8")
    return output_path


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    out = build_notebook(root / "BB84_Quantum_Key_Distribution.ipynb")
    print(f"Saved notebook: {out}")
