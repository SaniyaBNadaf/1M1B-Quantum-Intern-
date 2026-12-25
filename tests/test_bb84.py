"""Unit and physics-invariant tests for the BB84 QKD implementation."""

from __future__ import annotations

import unittest
from src.bb84_qkd import (
    build_bb84_qubit_circuit,
    run_basis_measurement_experiments,
    run_bb84_protocol,
    xor_encrypt_decrypt,
)
from src.noise_analysis import create_channel_noise_model


class TestBB84Protocol(unittest.TestCase):
    def test_ideal_channel_has_zero_qber_and_exact_key_match(self) -> None:
        res = run_bb84_protocol(num_qubits=256, eve_present=False, seed=7)
        self.assertEqual(res.true_sifted_qber, 0.0)
        self.assertEqual(res.estimated_qber, 0.0)
        self.assertFalse(res.channel_compromised)
        self.assertEqual(res.final_key_match_rate, 1.0)
        self.assertEqual(res.final_alice_key, res.final_bob_key)
        self.assertGreater(res.sifting_efficiency, 0.35)
        self.assertLess(res.sifting_efficiency, 0.65)

    def test_full_eve_attack_causes_approx_25_percent_qber(self) -> None:
        res = run_bb84_protocol(num_qubits=600, eve_present=True, eve_intercept_prob=1.0, seed=19)
        self.assertTrue(res.channel_compromised)
        self.assertGreater(res.true_sifted_qber, 0.16)
        self.assertLess(res.true_sifted_qber, 0.34)
        self.assertEqual(res.eve_intercepted_count, 600)

    def test_basis_measurement_statistics(self) -> None:
        counts = run_basis_measurement_experiments(shots=1000, seed=42)
        self.assertEqual(counts["matched_no_eve"]["0"], 1000)
        self.assertEqual(counts["matched_x_basis"]["1"], 1000)
        # Mismatched and Eve wrong-basis cases should be close to 50/50
        self.assertGreater(counts["mismatched_no_eve"]["0"], 420)
        self.assertLess(counts["mismatched_no_eve"]["0"], 580)
        self.assertGreater(counts["eve_wrong_basis"]["1"], 420)
        self.assertLess(counts["eve_wrong_basis"]["1"], 580)

    def test_noisy_channel_increases_qber(self) -> None:
        noise = create_channel_noise_model(depolarizing_prob=0.15, readout_error_prob=0.05)
        res = run_bb84_protocol(num_qubits=400, eve_present=False, noise_model=noise, seed=11)
        self.assertGreater(res.true_sifted_qber, 0.05)

    def test_otp_encryption_roundtrip(self) -> None:
        res = run_bb84_protocol(num_qubits=512, eve_present=False, seed=42)
        msg = "Quantum Safe!"
        cipher_hex, recovered = xor_encrypt_decrypt(msg, res.final_alice_key)
        self.assertNotEqual(cipher_hex, msg.encode("utf-8").hex().upper())
        self.assertEqual(recovered, msg)

    def test_circuit_validation(self) -> None:
        with self.assertRaises(ValueError):
            build_bb84_qubit_circuit(2, 0, 0)
        with self.assertRaises(ValueError):
            build_bb84_qubit_circuit(0, 0, 0, eve_basis=3)


if __name__ == "__main__":
    unittest.main()
