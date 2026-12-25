# BB84 Quantum Key Distribution (QKD) Simulator

**1M1B Quantum Computing Virtual Internship — Intermediate Level Project**

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Qiskit](https://img.shields.io/badge/Qiskit-2.6.3-6929C4.svg)](https://quantum.cloud.ibm.com/docs/)
[![Qiskit Aer](https://img.shields.io/badge/Qiskit%20Aer-0.18.4-009D9A.svg)](https://qiskit.github.io/qiskit-aer/)
[![Tests](https://img.shields.io/badge/Unit%20Tests-6%2F6%20Passed-10B981.svg)](tests/test_bb84.py)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SaniyaBNadaf/1M1B-Quantum-Intern-/blob/main/BB84_Quantum_Key_Distribution.ipynb)

- **Intern Name:** Saniya B. Nadaf
- **Project Level:** Intermediate Level (Individual Submission)
- **GitHub Repository:** https://github.com/SaniyaBNadaf/1M1B-Quantum-Intern-
- **Presentation:** [BB84_QKD_Project_Presentation.pptx](BB84_QKD_Project_Presentation.pptx) (16 slides covering all 12 required guideline sections)
- **Interactive Notebook:** [BB84_Quantum_Key_Distribution.ipynb](BB84_Quantum_Key_Distribution.ipynb) (executed & Colab-ready)

---

## 1. Problem Statement & Motivation
Classical public-key cryptosystems such as **RSA**, **Diffie–Hellman**, and **ECC** rely on computational hardness assumptions that future fault-tolerant quantum computers running **Shor's algorithm** can break. Moreover, classical channels cannot physically detect passive eavesdropping ("harvest now, decrypt later").

This project implements the **Bennett–Brassard 1984 (BB84) Quantum Key Distribution protocol** in **Qiskit** to establish shared secret keys whose security is enforced by the laws of quantum mechanics — specifically **superposition**, **measurement collapse**, and the **no-cloning theorem**.

## 2. Project Features
- **Real Qiskit Quantum Circuits:** Constructs single-qubit circuits with `X` and `H` gates across rectilinear (`Z` / `+`) and diagonal (`X` / `×`) bases.
- **Authentic Eavesdropper (Eve) Simulation:** Models an intercept-resend attack using Qiskit mid-circuit measurements that collapse the qubit state before forwarding it to Bob.
- **Statistical QBER Security Check:** Computes Quantum Bit Error Rate (QBER) on a sacrificed public sample and enforces the **11% Shor–Preskill security threshold**.
- **Realistic Channel Noise Analysis:** Injects depolarizing gate errors and readout errors using Qiskit Aer's `NoiseModel` to study how hardware noise compares against eavesdropping.
- **Practical One-Time Pad (XOR) Demo:** Encrypts and decrypts a real message (`"Quantum Secure 2026!"`) using the BB84-derived secret key.
- **Automated Testing & Visuals:** Includes 6 physics-invariant unit tests, 6 high-resolution plots, a Colab-ready executed notebook, and an auto-generated 12-section PowerPoint presentation.

---

## 3. Quantum Computing Concepts Used
| Concept / Gate | Role in BB84 |
| :--- | :--- |
| **Pauli-X (`X`)** | Bit-flip gate encoding classical bit `1` (`\|0⟩ → \|1⟩`). |
| **Hadamard (`H`)** | Creates superposition and switches between the Z (`+`) and X (`×`) bases. |
| **Conjugate Bases** | Z basis (`\|0⟩, \|1⟩`) and X basis (`\|+⟩, \|−⟩`) are mutually unbiased. |
| **Measurement Collapse** | Wrong-basis measurement produces 50/50 random outcomes and disturbs the qubit. |
| **No-Cloning Theorem** | Prevents Eve from silently copying unknown quantum states in transit. |
| **QBER & 11% Bound** | Full intercept-resend yields ~25% QBER; keys above 11% QBER are rejected as insecure. |

---

## 4. Key Simulation Results (Qiskit v2.6.3 / Qiskit Aer v0.18.4)

### Protocol Runs (512 Transmitted Qubits, `seed=42`)
| Scenario | Sifted Key | Sifting Rate | Estimated QBER | True Sifted QBER | Security Decision | Final Secret Key |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Clean Channel (No Eve)** | 265 bits | 51.8% | **0.00%** | **0.00%** | `SECURE` | 199 bits (100% match) |
| **Full Eve Intercept-Resend (100%)** | 265 bits | 51.8% | **18.18%** | **24.91%** | `COMPROMISED` | Rejected (> 11%) |

### One-Time Pad Encryption Demo
- **Original Plaintext:** `Quantum Secure 2026!`
- **Ciphertext (HEX):** `7F5829C41E25969430592125E311B18B0C66B081`
- **Decrypted Message:** `Quantum Secure 2026!` (exact recovery using 160 bits of the 199-bit BB84 secret key)

### 1024-Shot Single-Qubit Basis Experiments
| Experiment | `\|0⟩` Counts | `\|1⟩` Counts | Theoretical Expectation |
| :--- | :---: | :---: | :--- |
| Matched Z Basis (No Eve) | **1024** (100.0%) | 0 (0.0%) | 100% `\|0⟩` |
| Matched X Basis (No Eve) | 0 (0.0%) | **1024** (100.0%) | 100% `\|1⟩` |
| Mismatched Basis (No Eve) | 537 (52.4%) | 487 (47.6%) | ~50% / 50% |
| Eve Intercept-Resend (Wrong Basis) | 536 (52.3%) | 488 (47.7%) | ~50% / 50% error |

---

## 5. Visual Outputs

### Qiskit Circuit Diagrams & Bloch Sphere
| BB84 Quantum Circuits | Four BB84 States on the Bloch Sphere |
| :---: | :---: |
| ![BB84 Circuits](outputs/bb84_circuit_diagrams.png) | ![Bloch Sphere](outputs/bloch_sphere_states.png) |

### Measurement Histograms
![Measurement Histograms](outputs/measurement_histograms.png)

### Key Sifting Funnel & Clean vs. Eve QBER
![Key Sifting Summary](outputs/key_sifting_summary.png)

### Eavesdropper Sweep & Realistic Noise Analysis
| QBER vs. Eve Interception Probability | Qiskit Aer NoiseModel vs. Eve |
| :---: | :---: |
| ![Eve Sweep](outputs/qber_eavesdropper_analysis.png) | ![Noise vs Eve](outputs/noise_vs_eavesdropper.png) |

---

## 6. Repository Structure
```text
1M1B-Quantum-Intern-/
├── BB84_Quantum_Key_Distribution.ipynb   # Executed, Colab-ready Jupyter Notebook
├── BB84_QKD_Project_Presentation.pptx    # Complete 12-section PowerPoint presentation
├── run_project.py                        # One-command simulation & plot runner
├── requirements.txt                      # Python dependencies
├── README.md                             # Project documentation
├── src/
│   ├── __init__.py
│   ├── bb84_qkd.py                       # Core BB84 Qiskit circuits, sifting, QBER & OTP demo
│   ├── noise_analysis.py                 # Qiskit Aer NoiseModel & Eve sweep experiments
│   ├── visualizations.py                 # High-resolution matplotlib & Qiskit plots
│   ├── build_notebook.py                 # Generates the Jupyter notebook
│   └── build_presentation.py             # Generates the 12-section PowerPoint (.pptx)
├── tests/
│   └── test_bb84.py                      # 6 automated unit & physics-invariant tests
└── outputs/
    ├── simulation_metrics.json           # Recorded numerical outputs
    ├── bb84_circuit_diagrams.png
    ├── bloch_sphere_states.png
    ├── measurement_histograms.png
    ├── qber_eavesdropper_analysis.png
    ├── noise_vs_eavesdropper.png
    └── key_sifting_summary.png
```

---

## 7. How to Run Locally (Reproducibility)
```bash
# 1. Clone the repository
git clone https://github.com/SaniyaBNadaf/1M1B-Quantum-Intern-.git
cd 1M1B-Quantum-Intern-

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run unit tests (verifies physics invariants & OTP roundtrip)
python -m unittest discover -s tests -v

# 4. Run full BB84 simulations and regenerate all plots & metrics
python run_project.py

# 5. (Optional) Regenerate the Jupyter notebook & 12-section PowerPoint
python src/build_notebook.py
python src/build_presentation.py
```

---

## 8. Challenges Faced & Solutions
1. **NumPy 2.x / Matplotlib ABI conflict:** Installing Qiskit 2.6 upgraded NumPy to `2.5.5`, causing Anaconda's older Matplotlib `3.9.2` C-extension to fail to import. Resolved by upgrading `matplotlib` (`3.11.2`) and `contourpy` (`1.4.0`).
2. **Qiskit little-endian bitstrings:** Two-register classical outcomes (`'eb'`) place Bob's bit rightmost (`c[0]`) and Eve's bit leftmost (`c[1]`). Handled explicitly via `bitstring[-1]` and verified with unit tests.
3. **Simulation speed:** Replaced per-qubit execution with batched `AerSimulator.run(transpiled, shots=1)` so 512 circuits simulate in milliseconds.
4. **Modern Qiskit 2.x compatibility:** Used `transpile()` + `AerSimulator` directly rather than deprecated `execute()` / `Aer.get_backend()` APIs.

---

## 9. References & Transparent Acknowledgments
1. Bennett, C. H., & Brassard, G. (1984). *Quantum Cryptography: Public Key Distribution and Coin Tossing.* Proceedings of IEEE International Conference on Computers, Systems and Signal Processing, pp. 175–179.
2. Shor, P. W., & Preskill, J. (2000). *Simple Proof of Security of the BB84 Quantum Key Distribution Protocol.* Physical Review Letters, 85(2), 441.
3. IBM Quantum & Qiskit Documentation: https://quantum.cloud.ibm.com/docs/
4. Qiskit Aer Documentation: https://qiskit.github.io/qiskit-aer/

### AI Tool Usage Acknowledgment
In accordance with Section 5 of the Quantum Computing Virtual Internship Project Submission Guidelines, AI coding assistance was used to help scaffold code, visualizations, documentation, and presentation formatting. All quantum circuits, noise experiments, and unit tests were executed and verified locally using Python, Qiskit, and Qiskit Aer.
