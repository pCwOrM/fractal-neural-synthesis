# Standalone Zero-Dependency Lean 4.21.0 Proofs

This directory mirrors the exact, byte-for-byte frozen Lean 4.21.0 verification files archived with our twin preprints on arXiv and CERN Zenodo. Both files have **zero external imports** (no Mathlib, no Lake cache required) and are verified automatically on every commit by [`.github/workflows/lean4-verify.yml`](../.github/workflows/lean4-verify.yml).

## Verified Inventory

| File | Preprint & Zenodo Archive | Numbered Headline Theorems | Internal Helpers | Total `theorem` Declarations | SHA-256 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| [`XorBoundaryProof.lean`](XorBoundaryProof.lean) | [`arXiv:2612.10752`](https://arxiv.org/abs/2612.10752) · [`10.5281/zenodo.24808068`](https://doi.org/10.5281/zenodo.24808068) | **27** | 2 (`evalAffine` wrapper L43, `ExactRat.den_pos` L106) | **29** (`0 sorry`) | `d76bf5cdfd2dc3bd001bb03e3d5f6e5e661484ee78b35772def1ce5be354fa81` |
| [`WerracleProofV3.lean`](WerracleProofV3.lean) | [`arXiv:2609.33066`](https://arxiv.org/abs/2609.33066) · [`10.5281/zenodo.24856848`](https://doi.org/10.5281/zenodo.24856848) | **20** | 6 (division/recurrence/bound helpers) | **26** (`0 sorry`) | `12b930d5ed3fbe0b463c655a3328bf8388b59f791e7b4009969fc141a15640db` |
| [`PublishedCircuitUnitarity.lean`](PublishedCircuitUnitarity.lean) | Contributed companion to Paper 7 v6.0 · [`10.5281/zenodo.25433516`](https://doi.org/10.5281/zenodo.25433516) | **8** | 42 | **50** (`0 sorry`) | `f7f6ff2564f6a0b1c49f8459e64119c4a76d19707b62544a13203b9e00e7fb48` |

Full line-by-line declaration mapping is published in [`THEOREM_INVENTORY.json`](THEOREM_INVENTORY.json) and checksummed in [`SHA256SUMS.txt`](SHA256SUMS.txt).

## One-Command Local Verification (No Mathlib Required)

With `elan` / Lean `4.21.0` (`lean-toolchain` = `leanprover/lean4:v4.21.0`):

```bash
cd lean
sha256sum -c SHA256SUMS.txt
lean XorBoundaryProof.lean
lean WerracleProofV3.lean
lean PublishedCircuitUnitarity.lean
```

All three files exit with code `0`, emit zero warnings, rely only on standard Lean 4 core axioms (`propext`, `Quot.sound`, `Classical.choice` as audited via `#print axioms`), and use zero `sorry` and zero `Lean.trustCompiler`.

## Scope Separation

- **`XorBoundaryProof.lean` (`arXiv:2612.10752`):** Certifies Minsky-Papert (1969) affine XOR/XNOR impossibility over `Z^4` and `Q^4` and constructive 3-scalar dyadic `Q[i]` single-seed witnesses (`H=7, R=2, den=64, psi_7=8`) for all 16/16 two-input Boolean functions. Continuous `float32/64` noise sweeps and general scaling studies remain separate empirical evaluations.
- **`WerracleProofV3.lean` (`arXiv:2609.33066`):** Certifies `Z/9Z` modular residue ring invariants, `Q16.16` `int64` loop-invariant overflow safety, fixed-risk decision sensitivity, and calibrated EVM opcode gas upper bounds (`<= 22,258` view gas).
- **`PublishedCircuitUnitarity.lean` (companion to Paper 7 v6.0):** Certifies that the published Yang-Baxter / Cayley brickwork preserves inner products up to the explicit positive scale `S = (∏ D(l,k)²) · 2^(L·m)`, for every register of `2m` qubits, every depth `L` and all integer generators. It extends the one-rotation and one-gate Theorems 13 and 10 of `BlackHoleV6.lean` to whole circuits. Floating-point evaluation, entropy and the Page curve remain separate empirical evaluations. Contributed by Dan Hawkley — research and software contributions using Reading Level Test (RLT); CC-BY-4.0.
