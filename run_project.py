"""One-command runner for the BB84 Quantum Key Distribution (QKD) project.

Executes all Qiskit Aer simulations, runs a One-Time Pad (XOR) message encryption
demo, generates every high-resolution visual in `outputs/`, and saves reproducible
metrics to `outputs/simulation_metrics.json`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import qiskit
import qiskit_aer

from src.bb84_qkd import (
    format_basis_symbols,
    run_basis_measurement_experiments,
    run_bb84_protocol,
    xor_encrypt_decrypt,
)
from src.noise_analysis import (
    run_eve_interception_sweep,
    run_noise_vs_eve_experiment,
)
from src.visualizations import (
    plot_bb84_bloch_sphere,
    plot_bb84_circuits,
    plot_key_sifting_summary,
    plot_measurement_histograms,
    plot_noise_vs_eve,
    plot_qber_eavesdropper_sweep,
)


def main() -> None:
    outputs_dir = ROOT / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 72)
    print("  BB84 QUANTUM KEY DISTRIBUTION (QKD) SIMULATOR — QISKIT PROJECT")
    print(f"  Qiskit v{qiskit.__version__} | Qiskit Aer v{qiskit_aer.__version__}")
    print("=" * 72)

    # 1. Clean BB84 run (No eavesdropper)
    print("\n[1/6] Running BB84 simulation without Eve (512 qubits)...")
    clean_res = run_bb84_protocol(num_qubits=512, eve_present=False, sample_fraction=0.25, seed=42)
    print(f"      Sifted Key Length : {len(clean_res.sifted_alice_key)} ({clean_res.sifting_efficiency * 100:.1f}%)")
    print(f"      Sample QBER       : {clean_res.estimated_qber * 100:.2f}% (Threshold: 11.0%)")
    print(f"      Channel Status    : {'COMPROMISED' if clean_res.channel_compromised else 'SECURE'}")
    print(f"      Final Secret Key  : {len(clean_res.final_alice_key)} bits | Match Rate: {clean_res.final_key_match_rate * 100:.2f}%")

    # Preview first 16 qubits
    print("\n      Preview (first 16 transmitted qubits):")
    print(f"        Alice Bits  : {''.join(str(b) for b in clean_res.alice_bits[:16])}")
    print(f"        Alice Bases : {format_basis_symbols(clean_res.alice_bases[:16])}")
    print(f"        Bob Bases   : {format_basis_symbols(clean_res.bob_bases[:16])}")
    print(f"        Bob Results : {''.join(str(b) for b in clean_res.bob_results[:16])}")

    # 2. One-Time Pad Encryption Demo with the BB84 Secret Key
    demo_message = "Quantum Secure 2026!"
    ciphertext_hex, decrypted_msg = xor_encrypt_decrypt(demo_message, clean_res.final_alice_key)
    print("\n[2/6] Demonstrating One-Time Pad (XOR) encryption with BB84 key...")
    print(f"      Original Message  : {demo_message}")
    print(f"      Ciphertext (HEX)  : {ciphertext_hex}")
    print(f"      Decrypted Message : {decrypted_msg}")
    assert decrypted_msg == demo_message, "OTP decryption mismatch!"

    # 3. Full Eve intercept-resend run
    print("\n[3/6] Running BB84 simulation WITH Eve (100% intercept-resend, 512 qubits)...")
    eve_res = run_bb84_protocol(
        num_qubits=512,
        eve_present=True,
        eve_intercept_prob=1.0,
        sample_fraction=0.25,
        seed=42,
    )
    print(f"      Sifted Key Length : {len(eve_res.sifted_alice_key)} ({eve_res.sifting_efficiency * 100:.1f}%)")
    print(f"      Sample QBER       : {eve_res.estimated_qber * 100:.2f}% (True: {eve_res.true_sifted_qber * 100:.2f}%)")
    print(f"      Channel Status    : {'COMPROMISED (Eve Detected!)' if eve_res.channel_compromised else 'SECURE'}")

    # 4. High-shot single-qubit measurement histograms
    shots = 1024
    print(f"\n[4/6] Running single-qubit basis experiments ({shots} shots each)...")
    exp_counts = run_basis_measurement_experiments(shots=shots, seed=42)
    for case, counts in exp_counts.items():
        print(f"      {case:20s}: {counts}")

    # 5. Sweeps: Eve interception probability & Aer NoiseModel
    print("\n[5/6] Running Eve interception sweep (0%-100%) and Qiskit Aer noise study...")
    eve_sweep = run_eve_interception_sweep(num_qubits=512, trials_per_point=5, base_seed=100)
    noise_study = run_noise_vs_eve_experiment(num_qubits=512, trials_per_point=4, base_seed=500)

    # 6. Generate visuals & save JSON metrics
    print("\n[6/6] Saving high-resolution visualisations and simulation metrics...")
    generated_files = [
        plot_bb84_circuits(outputs_dir / "bb84_circuit_diagrams.png"),
        plot_bb84_bloch_sphere(outputs_dir / "bloch_sphere_states.png"),
        plot_measurement_histograms(exp_counts, shots, outputs_dir / "measurement_histograms.png"),
        plot_qber_eavesdropper_sweep(eve_sweep, outputs_dir / "qber_eavesdropper_analysis.png"),
        plot_noise_vs_eve(noise_study, outputs_dir / "noise_vs_eavesdropper.png"),
        plot_key_sifting_summary(clean_res, eve_res, outputs_dir / "key_sifting_summary.png"),
    ]

    metrics = {
        "versions": {
            "qiskit": qiskit.__version__,
            "qiskit_aer": qiskit_aer.__version__,
            "python": sys.version.split()[0],
        },
        "clean_run": clean_res.summary(),
        "clean_preview": {
            "alice_bits": "".join(str(b) for b in clean_res.alice_bits[:16]),
            "alice_bases": format_basis_symbols(clean_res.alice_bases[:16]),
            "bob_bases": format_basis_symbols(clean_res.bob_bases[:16]),
            "bob_results": "".join(str(b) for b in clean_res.bob_results[:16]),
        },
        "eve_run": eve_res.summary(),
        "otp_demo": {
            "original_message": demo_message,
            "ciphertext_hex": ciphertext_hex,
            "decrypted_message": decrypted_msg,
            "key_bits_used": len(demo_message.encode("utf-8")) * 8,
            "key_bits_available": len(clean_res.final_alice_key),
        },
        "measurement_experiments": {
            "shots": shots,
            "counts": exp_counts,
        },
        "eve_sweep": eve_sweep,
        "noise_study": noise_study,
    }

    metrics_path = outputs_dir / "simulation_metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    for path in generated_files:
        print(f"      Saved: {path.relative_to(ROOT)}")
    print(f"      Saved: {metrics_path.relative_to(ROOT)}")
    print("\nAll simulations and visualisations completed successfully!")


if __name__ == "__main__":
    main()
