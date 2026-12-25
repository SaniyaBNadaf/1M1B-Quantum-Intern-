"""Core BB84 Quantum Key Distribution (QKD) protocol implementation using Qiskit.

Demonstrates:
- Superposition and basis encoding in the rectilinear (Z) and diagonal (X) bases
- Quantum measurement collapse and the no-cloning theorem
- Eavesdropper (Eve) intercept-resend attack and QBER statistical detection
- Key sifting, sample-based security verification, and One-Time Pad (XOR) messaging
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple
import numpy as np

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel


# Theoretical Shor-Preskill upper bound on QBER for secure BB84 key extraction
# under one-way error correction and privacy amplification.
SHOR_PRESKILL_QBER_THRESHOLD = 0.11


@dataclass
class BB84Result:
    """Container for all artifacts and metrics from a single BB84 protocol run."""

    num_qubits: int
    eve_present: bool
    eve_intercept_prob: float
    sample_fraction: float
    qber_threshold: float
    seed: Optional[int]

    # Alice and Bob raw choices
    alice_bits: List[int]
    alice_bases: List[int]  # 0 = Z basis (+), 1 = X basis (x)
    bob_bases: List[int]
    bob_results: List[int]

    # Eve metadata (populated when eve_present=True)
    eve_bases: List[Optional[int]]
    eve_results: List[Optional[int]]
    eve_intercepted_count: int

    # Sifting and security verification
    matching_indices: List[int]
    sifted_alice_key: List[int]
    sifted_bob_key: List[int]
    sifting_efficiency: float
    sample_indices: List[int]
    sample_errors: int
    estimated_qber: float
    true_sifted_qber: float
    channel_compromised: bool

    # Final remaining key after sacrificing the public test sample
    final_alice_key: List[int]
    final_bob_key: List[int]
    final_key_match_rate: float

    def summary(self) -> Dict[str, object]:
        """Return a JSON-serializable summary dictionary without bulky per-bit lists."""
        return {
            "num_qubits": self.num_qubits,
            "eve_present": self.eve_present,
            "eve_intercept_prob": self.eve_intercept_prob,
            "eve_intercepted_count": self.eve_intercepted_count,
            "sifted_key_length": len(self.sifted_alice_key),
            "sifting_efficiency": round(self.sifting_efficiency, 4),
            "sample_size": len(self.sample_indices),
            "sample_errors": self.sample_errors,
            "estimated_qber": round(self.estimated_qber, 4),
            "true_sifted_qber": round(self.true_sifted_qber, 4),
            "qber_threshold": self.qber_threshold,
            "channel_compromised": self.channel_compromised,
            "final_key_length": len(self.final_alice_key),
            "final_key_match_rate": round(self.final_key_match_rate, 4),
            "seed": self.seed,
        }

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def build_bb84_qubit_circuit(
    alice_bit: int,
    alice_basis: int,
    bob_basis: int,
    eve_basis: Optional[int] = None,
    include_barriers: bool = True,
) -> QuantumCircuit:
    """Build a single-qubit Qiskit QuantumCircuit for one BB84 transmission.

    Basis convention:
    - 0 (Z / rectilinear basis '+'): |0> for bit 0, |1> for bit 1
    - 1 (X / diagonal basis 'x'):    |+> for bit 0, |-> for bit 1

    When `eve_basis` is provided, Eve executes an intercept-resend measurement
    mid-channel using Qiskit's mid-circuit measurement (preserving state collapse
    so the re-sent qubit is projected into Eve's chosen basis).
    """
    if alice_bit not in (0, 1) or alice_basis not in (0, 1) or bob_basis not in (0, 1):
        raise ValueError("Bits and bases must be 0 or 1.")
    if eve_basis is not None and eve_basis not in (0, 1):
        raise ValueError("eve_basis must be None, 0, or 1.")

    num_clbits = 2 if eve_basis is not None else 1
    qc = QuantumCircuit(1, num_clbits, name="BB84")

    # 1. Alice prepares the qubit state
    if alice_bit == 1:
        qc.x(0)
    if alice_basis == 1:
        qc.h(0)

    if include_barriers:
        qc.barrier(label="Alice")

    # 2. Optional Eve intercept-resend attack
    if eve_basis is not None:
        if eve_basis == 1:
            qc.h(0)
        qc.measure(0, 1)  # Store Eve's classical outcome in c[1]
        if eve_basis == 1:
            qc.h(0)  # Re-prepare collapsed eigenstate in Eve's basis
        if include_barriers:
            qc.barrier(label="Eve")

    # 3. Bob selects measurement basis and measures
    if bob_basis == 1:
        qc.h(0)
    qc.measure(0, 0)  # Store Bob's outcome in c[0]

    return qc


def _extract_bitstring_outcomes(counts: Dict[str, int], has_eve: bool) -> Tuple[int, Optional[int]]:
    """Decode Qiskit's little-endian measurement bitstring for a single shot.

    - Without Eve: bitstring is 'b' -> (bob_bit, None)
    - With Eve:    bitstring is 'eb' (c[1] is leftmost, c[0] is rightmost)
    """
    bitstring = next(iter(counts.keys())).replace(" ", "")
    bob_bit = int(bitstring[-1])
    eve_bit = int(bitstring[-2]) if has_eve else None
    return bob_bit, eve_bit


def run_bb84_protocol(
    num_qubits: int = 512,
    eve_present: bool = False,
    eve_intercept_prob: float = 1.0,
    sample_fraction: float = 0.25,
    qber_threshold: float = SHOR_PRESKILL_QBER_THRESHOLD,
    noise_model: Optional[NoiseModel] = None,
    seed: Optional[int] = 42,
) -> BB84Result:
    """Execute a full BB84 QKD protocol simulation on Qiskit's AerSimulator.

    Args:
        num_qubits: Number of qubits Alice transmits to Bob.
        eve_present: Whether Eve performs an intercept-resend attack.
        eve_intercept_prob: Probability that Eve intercepts each qubit (0.0 to 1.0).
        sample_fraction: Fraction of sifted key publicly compared to estimate QBER.
        qber_threshold: QBER threshold above which the key is rejected as insecure.
        noise_model: Optional Qiskit Aer NoiseModel simulating hardware/channel noise.
        seed: Random seed for reproducible experiments.

    Returns:
        BB84Result with complete protocol trace and security metrics.
    """
    if num_qubits < 8:
        raise ValueError("num_qubits must be at least 8.")
    if not (0.0 <= eve_intercept_prob <= 1.0):
        raise ValueError("eve_intercept_prob must be between 0.0 and 1.0.")
    if not (0.05 <= sample_fraction <= 0.5):
        raise ValueError("sample_fraction must be between 0.05 and 0.5.")

    rng = np.random.default_rng(seed)

    # Step 1: Alice generates random bits and bases; Bob chooses random bases
    alice_bits = rng.integers(0, 2, size=num_qubits).tolist()
    alice_bases = rng.integers(0, 2, size=num_qubits).tolist()
    bob_bases = rng.integers(0, 2, size=num_qubits).tolist()

    # Step 2: Optionally determine which qubits Eve intercepts
    eve_bases: List[Optional[int]] = [None] * num_qubits
    if eve_present and eve_intercept_prob > 0.0:
        for i in range(num_qubits):
            if rng.random() < eve_intercept_prob:
                eve_bases[i] = int(rng.integers(0, 2))

    # Step 3: Build Qiskit circuits for all transmitted qubits
    circuits = [
        build_bb84_qubit_circuit(
            alice_bit=alice_bits[i],
            alice_basis=alice_bases[i],
            bob_basis=bob_bases[i],
            eve_basis=eve_bases[i],
            include_barriers=False,
        )
        for i in range(num_qubits)
    ]

    # Step 4: Execute batched simulation on AerSimulator (single-shot per qubit)
    simulator = AerSimulator(noise_model=noise_model) if noise_model else AerSimulator()
    transpiled = transpile(circuits, simulator, optimization_level=0)
    run_kwargs = {"shots": 1}
    if seed is not None:
        run_kwargs["seed_simulator"] = int(seed)
    job = simulator.run(transpiled, **run_kwargs)
    result = job.result()

    bob_results: List[int] = []
    eve_results: List[Optional[int]] = []
    for i in range(num_qubits):
        counts = result.get_counts(i)
        bob_bit, eve_bit = _extract_bitstring_outcomes(counts, has_eve=(eve_bases[i] is not None))
        bob_results.append(bob_bit)
        eve_results.append(eve_bit)

    # Step 5: Classical basis sifting (Alice & Bob discard mismatched bases)
    matching_indices = [i for i in range(num_qubits) if alice_bases[i] == bob_bases[i]]
    sifted_alice_key = [alice_bits[i] for i in matching_indices]
    sifted_bob_key = [bob_results[i] for i in matching_indices]
    sifting_efficiency = len(matching_indices) / num_qubits

    # Step 6: Public QBER estimation on a random subset of sifted bits
    sifted_len = len(sifted_alice_key)
    if sifted_len > 0:
        sample_size = max(1, int(round(sifted_len * sample_fraction)))
        sample_size = min(sample_size, sifted_len)
        sample_positions = sorted(rng.choice(sifted_len, size=sample_size, replace=False).tolist())
        sample_set = set(sample_positions)

        sample_errors = sum(
            1 for pos in sample_positions if sifted_alice_key[pos] != sifted_bob_key[pos]
        )
        estimated_qber = sample_errors / sample_size
        total_sifted_errors = sum(
            1 for a, b in zip(sifted_alice_key, sifted_bob_key) if a != b
        )
        true_sifted_qber = total_sifted_errors / sifted_len

        final_alice_key = [bit for pos, bit in enumerate(sifted_alice_key) if pos not in sample_set]
        final_bob_key = [bit for pos, bit in enumerate(sifted_bob_key) if pos not in sample_set]
        final_key_match_rate = (
            sum(1 for a, b in zip(final_alice_key, final_bob_key) if a == b) / len(final_alice_key)
            if final_alice_key
            else 0.0
        )
    else:
        sample_positions = []
        sample_errors = 0
        estimated_qber = 0.0
        true_sifted_qber = 0.0
        final_alice_key = []
        final_bob_key = []
        final_key_match_rate = 0.0

    channel_compromised = estimated_qber > qber_threshold
    eve_intercepted_count = sum(1 for b in eve_bases if b is not None)

    return BB84Result(
        num_qubits=num_qubits,
        eve_present=eve_present,
        eve_intercept_prob=eve_intercept_prob,
        sample_fraction=sample_fraction,
        qber_threshold=qber_threshold,
        seed=seed,
        alice_bits=alice_bits,
        alice_bases=alice_bases,
        bob_bases=bob_bases,
        bob_results=bob_results,
        eve_bases=eve_bases,
        eve_results=eve_results,
        eve_intercepted_count=eve_intercepted_count,
        matching_indices=matching_indices,
        sifted_alice_key=sifted_alice_key,
        sifted_bob_key=sifted_bob_key,
        sifting_efficiency=sifting_efficiency,
        sample_indices=[matching_indices[pos] for pos in sample_positions],
        sample_errors=sample_errors,
        estimated_qber=estimated_qber,
        true_sifted_qber=true_sifted_qber,
        channel_compromised=channel_compromised,
        final_alice_key=final_alice_key,
        final_bob_key=final_bob_key,
        final_key_match_rate=final_key_match_rate,
    )


def run_basis_measurement_experiments(shots: int = 1024, seed: int = 42) -> Dict[str, Dict[str, int]]:
    """Run high-shot single-qubit circuits illustrating BB84 measurement statistics.

    Returns measurement counts for three canonical scenarios (encoding bit=0 in Z basis):
    1. Matched basis (Alice Z, Bob Z, no Eve) -> ~100% |0>
    2. Mismatched basis (Alice Z, Bob X, no Eve) -> ~50% |0>, ~50% |1>
    3. Intercepted in wrong basis (Alice Z, Eve X, Bob Z) -> ~50% |0>, ~50% |1> (25% overall QBER)
    """
    simulator = AerSimulator()

    cases = {
        "matched_no_eve": build_bb84_qubit_circuit(0, 0, 0, eve_basis=None, include_barriers=False),
        "mismatched_no_eve": build_bb84_qubit_circuit(0, 0, 1, eve_basis=None, include_barriers=False),
        "eve_wrong_basis": build_bb84_qubit_circuit(0, 0, 0, eve_basis=1, include_barriers=False),
        "matched_x_basis": build_bb84_qubit_circuit(1, 1, 1, eve_basis=None, include_barriers=False),
    }

    transpiled = transpile(list(cases.values()), simulator, optimization_level=0)
    result = simulator.run(transpiled, shots=shots, seed_simulator=seed).result()

    output: Dict[str, Dict[str, int]] = {}
    for idx, name in enumerate(cases.keys()):
        raw_counts = result.get_counts(idx)
        # Collapse Eve's classical register c[1] into Bob's outcome c[0] for fair comparison
        bob_counts: Dict[str, int] = {"0": 0, "1": 0}
        for bitstring, count in raw_counts.items():
            bob_bit = bitstring.replace(" ", "")[-1]
            bob_counts[bob_bit] = bob_counts.get(bob_bit, 0) + int(count)
        output[name] = bob_counts

    return output


def xor_encrypt_decrypt(message: str, key_bits: List[int]) -> Tuple[str, str]:
    """Demonstrate One-Time Pad (XOR) encryption & decryption using a BB84 key.

    Note: The message bytes are converted to bits and XOR'd with the BB84 secret
    key bits (wrapping only if the demo message is longer than the key, with a
    real deployment strictly enforcing len(key) >= len(message_bits)).

    Returns:
        (ciphertext_hex, decrypted_message)
    """
    if not key_bits:
        raise ValueError("Secret key must not be empty.")

    msg_bytes = message.encode("utf-8")
    msg_bits = [int(b) for byte in msg_bytes for b in f"{byte:08b}"]

    # Extend key deterministically ONLY for short classroom demos if insufficient
    used_key = (key_bits * ((len(msg_bits) // len(key_bits)) + 1))[: len(msg_bits)]
    cipher_bits = [m ^ k for m, k in zip(msg_bits, used_key)]

    cipher_bytes = bytes(
        int("".join(str(b) for b in cipher_bits[i : i + 8]), 2)
        for i in range(0, len(cipher_bits), 8)
    )
    ciphertext_hex = cipher_bytes.hex().upper()

    # Bob decrypts using his copy of the BB84 key
    plain_bits = [c ^ k for c, k in zip(cipher_bits, used_key)]
    plain_bytes = bytes(
        int("".join(str(b) for b in plain_bits[i : i + 8]), 2)
        for i in range(0, len(plain_bits), 8)
    )
    decrypted_message = plain_bytes.decode("utf-8", errors="replace")
    return ciphertext_hex, decrypted_message


def format_basis_symbols(bases: List[Optional[int]]) -> str:
    """Convert numeric bases (0, 1, None) into readable symbols (+, x, -)."""
    mapping = {0: "+", 1: "x", None: "-"}
    return "".join(mapping[b] for b in bases)
