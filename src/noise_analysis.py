"""Quantum noise modeling and eavesdropper detection sweep experiments.

Uses Qiskit Aer's NoiseModel to simulate:
1. Depolarizing gate/channel error (mimicking fiber loss & decoherence)
2. Readout (measurement) error (mimicking imperfect single-photon detectors)
3. Eve intercept-resend probability sweep (0% to 100%)
"""

from __future__ import annotations

from typing import Dict, List
import numpy as np

from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

from src.bb84_qkd import run_bb84_protocol, SHOR_PRESKILL_QBER_THRESHOLD


def create_channel_noise_model(
    depolarizing_prob: float = 0.0,
    readout_error_prob: float = 0.0,
) -> NoiseModel:
    """Create a Qiskit Aer NoiseModel with single-qubit depolarizing & readout errors."""
    noise_model = NoiseModel()

    if depolarizing_prob > 0.0:
        dep_error = depolarizing_error(depolarizing_prob, 1)
        noise_model.add_all_qubit_quantum_error(dep_error, ["x", "h"])

    if readout_error_prob > 0.0:
        p = readout_error_prob
        ro_error = ReadoutError([[1.0 - p, p], [p, 1.0 - p]])
        noise_model.add_all_qubit_readout_error(ro_error)

    return noise_model


def run_eve_interception_sweep(
    num_qubits: int = 512,
    trials_per_point: int = 5,
    base_seed: int = 100,
) -> Dict[str, List[float]]:
    """Sweep Eve's interception probability from 0% to 100% and record QBER statistics."""
    probs = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    mean_qbers: List[float] = []
    std_qbers: List[float] = []
    detection_rates: List[float] = []

    for idx, prob in enumerate(probs):
        trial_qbers = []
        detections = 0
        for t in range(trials_per_point):
            seed = base_seed + idx * 100 + t
            res = run_bb84_protocol(
                num_qubits=num_qubits,
                eve_present=(prob > 0.0),
                eve_intercept_prob=prob,
                sample_fraction=0.25,
                seed=seed,
            )
            trial_qbers.append(res.true_sifted_qber)
            if res.channel_compromised:
                detections += 1

        mean_qbers.append(float(np.mean(trial_qbers)))
        std_qbers.append(float(np.std(trial_qbers)))
        detection_rates.append(detections / trials_per_point)

    theoretical_qbers = [0.25 * p for p in probs]
    return {
        "intercept_probs": probs,
        "mean_qber": mean_qbers,
        "std_qber": std_qbers,
        "theoretical_qber": theoretical_qbers,
        "detection_rate": detection_rates,
        "threshold": SHOR_PRESKILL_QBER_THRESHOLD,
    }


def run_noise_vs_eve_experiment(
    num_qubits: int = 512,
    trials_per_point: int = 4,
    base_seed: int = 500,
) -> Dict[str, object]:
    """Compare QBER under realistic hardware/channel noise with and without Eve."""
    dep_probs = [0.0, 0.02, 0.05, 0.08, 0.12, 0.16, 0.20]
    qber_no_eve_mean: List[float] = []
    qber_no_eve_std: List[float] = []
    qber_with_eve_mean: List[float] = []
    qber_with_eve_std: List[float] = []

    for idx, p_dep in enumerate(dep_probs):
        # Couple mild detector readout error proportional to channel degradation
        p_ro = round(p_dep * 0.25, 4)
        noise_model = create_channel_noise_model(
            depolarizing_prob=p_dep,
            readout_error_prob=p_ro,
        ) if p_dep > 0.0 else None

        no_eve_vals = []
        with_eve_vals = []
        for t in range(trials_per_point):
            seed_a = base_seed + idx * 100 + t * 2
            seed_b = seed_a + 1

            res_clean = run_bb84_protocol(
                num_qubits=num_qubits,
                eve_present=False,
                noise_model=noise_model,
                seed=seed_a,
            )
            res_eve = run_bb84_protocol(
                num_qubits=num_qubits,
                eve_present=True,
                eve_intercept_prob=1.0,
                noise_model=noise_model,
                seed=seed_b,
            )
            no_eve_vals.append(res_clean.true_sifted_qber)
            with_eve_vals.append(res_eve.true_sifted_qber)

        qber_no_eve_mean.append(float(np.mean(no_eve_vals)))
        qber_no_eve_std.append(float(np.std(no_eve_vals)))
        qber_with_eve_mean.append(float(np.mean(with_eve_vals)))
        qber_with_eve_std.append(float(np.std(with_eve_vals)))

    return {
        "depolarizing_probs": dep_probs,
        "readout_probs": [round(p * 0.25, 4) for p in dep_probs],
        "qber_no_eve_mean": qber_no_eve_mean,
        "qber_no_eve_std": qber_no_eve_std,
        "qber_with_eve_mean": qber_with_eve_mean,
        "qber_with_eve_std": qber_with_eve_std,
        "threshold": SHOR_PRESKILL_QBER_THRESHOLD,
    }
