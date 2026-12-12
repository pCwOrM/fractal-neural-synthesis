# Standalone Zero-Dependency Lean 4.21.0 Proofs

This directory mirrors the exact, byte-for-byte frozen Lean 4.21.0 verification files archived with our twin preprints on arXiv and CERN Zenodo. Both files have **zero external imports** (no Mathlib, no Lake cache required) and are verified automatically on every commit by [`.github/workflows/lean4-verify.yml`](../.github/workflows/lean4-verify.yml).

## Verified Inventory

| File | Preprint & Zenodo Archive | Numbered Headline Theorems | Internal Helpers | Total `theorem` Declarations | SHA-256 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| [`XorBoundaryProof.lean`](XorBoundaryProof.lean) | [`arXiv:2612.10752`](https://arxiv.org/abs/2612.10752) · [`10.5281/zenodo.24808068`](https://doi.org/10.5281/zenodo.24808068) | **27** | 2 (`evalAffine` wrapper L43, `ExactRat.den_pos` L106) | **29** (`0 sorry`) | `d76bf5cdfd2dc3bd001bb03e3d5f6e5e661484ee78b35772def1ce5be354fa81` |
| [`WerracleProofV3.lean`](WerracleProofV3.lean) | [`arXiv:2609.33066`](https://arxiv.org/abs/2609.33066) · [`10.5281/zenodo.24856848`](https://doi.org/10.5281/zenodo.24856848) | **20** | 6 (division/recurrence/bound helpers) | **26** (`0 sorry`) | `12b930d5ed3fbe0b463c655a3328bf8388b59f791e7b4009969fc141a15640db` |

Full line-by-line declaration mapping is published in [`THEOREM_INVENTORY.json`](THEOREM_INVENTORY.json) and checksummed in [`SHA256SUMS.txt`](SHA256SUMS.txt).

## One-Command Local Verification (No Mathlib Required)

With `elan` / Lean `4.21.0` (`lean-toolchain` = `leanprover/lean4:v4.21.0`):

```bash
cd lean
sha256sum -c SHA256SUMS.txt
lean XorBoundaryProof.lean
lean WerracleProofV3.lean
```

Both files exit with code `0`, emit zero warnings, rely only on standard Lean 4 core axioms (`propext`, `Quot.sound`, `Classical.choice` as audited via `#print axioms`), and use zero `sorry` and zero `Lean.trustCompiler`.

## Scope Separation

- **`XorBoundaryProof.lean` (`arXiv:2612.10752`):** Certifies Minsky-Papert (1969) affine XOR/XNOR impossibility over `Z^4` and `Q^4` and constructive 3-scalar dyadic `Q[i]` single-seed witnesses (`H=7, R=2, den=64, psi_7=8`) for all 16/16 two-input Boolean functions. Continuous `float32/64` noise sweeps and general scaling studies remain separate empirical evaluations.
- **`WerracleProofV3.lean` (`arXiv:2609.33066`):** Certifies `Z/9Z` modular residue ring invariants, `Q16.16` `int64` loop-invariant overflow safety, fixed-risk decision sensitivity, and calibrated EVM opcode gas upper bounds (`<= 22,258` view gas).
