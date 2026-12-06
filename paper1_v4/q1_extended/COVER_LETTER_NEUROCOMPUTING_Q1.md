# Cover Letter - Elsevier Neurocomputing (Regular Article, Subscription Track)

Date: November 26, 2026
To: Editorial Board, Neurocomputing (Elsevier)
Article Type: Regular Article (Subscription Publishing Track)
Manuscript Title: Fractal Neural Synthesis: Constant-Storage Procedural Weight Derivation via Complex Quadratic Boundary Dynamics
Authors: Volkan Dagli (1,2,*), Zerrin Dagli (3), Daghan Dagli (4)
Affiliations:
- (1) Anadolu University, Eskisehir, Turkiye
- (2) ITouch Systems, Cukurova University Technopark, Adana, Turkiye
- (3) Mersin University, Mersin, Turkiye
- (4) Toros University, Mersin, Turkiye

ORCIDs: V. Dagli 0009-0000-1587-8703 | Z. Dagli 0000-0001-9490-6425 | D. Dagli 0009-0003-2492-8313
Corresponding Author: Volkan Dagli (vdagli@aof.anadolu.edu.tr)

---

Dear Editors,

We respectfully submit our original full-length research article, "Fractal Neural Synthesis: Constant-Storage Procedural Weight Derivation via Complex Quadratic Boundary Dynamics," for consideration as a Regular Article in Neurocomputing under the Subscription publishing track.

### Scientific Motivation and Fit with Neurocomputing
Neurocomputing has long served as a premier venue for foundational research on Extreme Learning Machines (ELMs; Huang et al., Neurocomputing 2006; De Falco et al., Neurocomputing 2024; Zang et al., Neurocomputing 2026), randomized feature networks (Singh & Moon, Neurocomputing 2025), TinyML compression, implicit neural representations (Yang et al., Neurocomputing 2026), and low-rank zero-order optimization for black-box neural layers (Chertkov et al., Neurocomputing 2026). On resource-bounded microcontrollers and autonomous edge sensors, storing explicit dense weights incurs linear O(W) non-volatile Flash scaling. In this 21-page full-length manuscript, we formulate, theoretically bound, formally verify in Lean 4, and systematically evaluate Fractal Neural Synthesis (FNS), replacing explicit hidden-layer and 3x3 convolutional kernel matrices with a constant 24-byte IEEE-754 Float64 coordinate seed anchored near the complex quadratic bifurcation boundary of f_c(z) = z^2 + c.

### Relationship to Preliminary Preprint (Substantial Extended Journal Edition)
In full compliance with Elsevier's preprint sharing policy, a shorter foundational preprint (14 pages, covering dense reservoirs, four primary apertures, multi-scale generator ablations, and host Python profiling) is deposited on arXiv (arXiv:2611.32393 [cs.LG]), CERN Zenodo (Concept DOI 10.5281/zenodo.22774934, v4.0 DOI 10.5281/zenodo.24495977), and SSRN (10.2139/ssrn.7659198, revised November 25, 2026). This journal submission substantially extends the preprint (+50% page length to 21 two-column elsarticle pages, ~46% new text, 3 new figures, 9 new tables, 54 verified references, and a zero-dependency Lean 4 verification module) with seven major technical contributions not present in the preprint:

1. 24-Byte Procedural 2D Convolutional Neural Network and 5th Retinal Aperture (Section 6, Fig. 7, Table 6): We formalize a fifth Retinal Center-Surround aperture and synthesize 32 constant-storage 3x3 2D convolutional kernels directly from 24 B via 3x3 Rule-of-Thirds sub-apertures, reaching 97.38% +/- 0.98% on native 8x8 UCI Optical Digits (53.3x convolutional Flash compression vs. explicitly stored FP32 filters, outperforming flattened FNS-Tripod at identical total Flash).
2. Leak-Free Nested Inner-CV Coordinate Adaptation (Section 6.3, Table 7): Under a strictly leak-free nested inner-CV protocol (24 inner evaluations/fold), we benchmark adaptive coordinate hill-climbing against Best-of-24 Seeded-PRNG RFF, candidly exposing both multi-class gains (+0.22 to +0.50 pp) and small-sample inner-validation overfitting.
3. Compiled Pure-Integer ANSI C99 Q16.16 Kernel and ARM Cortex-M4 Object Footprint (Section 7.1, Fig. 8, Table 8): We implement and compile a dependency-free, undefined-behavior-free, zero-FPU, zero-libm ANSI C99 Q16.16 fixed-point engine (fns_q16.c; 231 lines, zero warnings under -Wall -Wextra -Wpedantic -Werror). Cross-compiling for bare-metal ARM Cortex-M4 Thumb-2 (-Os, -fno-unwind-tables -fno-asynchronous-unwind-tables) verifies a relocatable object (.o) footprint of .text = 1,402 B, .rodata = 24 B, .bss = 0 B (1,426 B code+constants; +32 B optional .ARM.exidx index unless discarded by linker script; excluding standard linked __aeabi_[u]ldivmod division helpers). On the host x86_64 CPU (-O3), pure-integer boot synthesis accelerates 4.2x-7.6x (1.06-5.01 ms) with 9.69-23.22 us single-sample host inference, 18-66 KiB in-place SRAM, and -0.15 to +0.17 pp multi-class parity versus FP64.
4. Steganographic Weight Obfuscation and Coordinate Key-Sensitivity Curve (Section 7.2, Fig. 8c): Under a 75%/25% stratified holdout split with the trained INT8 readout exposed to an adversary, perturbing the secret 24-byte seed by ||Delta Theta||_2 = 10^-3 collapses 10-class accuracy from 97.1%-97.2% down to 16.7% on Optical Digits and 14.9% on PenDigits (falling to 10.7% and 11.8% by 10^-2), providing zero-overhead functional obfuscation while maintaining local navigability for ||Delta Theta||_2 <= 10^-5.
5. Zeroth-Order Soft-Escape SPSA-Adam vs. Gradient-Free Hybrid Evolution (Section 8, Fig. 9a, Table 9): Under a strict equal budget (32 evals/gen, 60 gens, M_max = 50, 144 B, 0 B readout), we demonstrate empirically and explain dynamically why gradient-free Elitist Walk (86.00%) and Hybrid Elitist + Rank-1 ES (80.90%) outperform zeroth-order Soft-Escape SPSA-Adam (57.05%-62.65%) by +18.3 to +29.0 pp due to exponential holomorphic derivative blow-up across chaotic boundary filaments.
6. Zero-Dependency Machine-Checked Lean 4 Formal Verification (FNS_Q1_Theorems.lean, Section 9.1, Table 10): Directly accompanying this submission, we verify seven universally quantified theorems plus one storage accounting check in Lean 4 (v4.21.0, zero unproven lemmas, zero custom axioms, SHA-256 prefix 0a77c512): single-step and multi-step inductive escape permanence for R = 256 over exact Q[i], exact separable C^1 Taylor-ramp rank <= 2 factorization and vanishing 3x3 minors, and abstract integer-arithmetic overflow safety for q_escape_potential and universally quantified H <= 256 INT8 readout accumulation - with strict separation between formal models and empirical ML benchmarks.
7. Complete Sensitivity and Holm-Bonferroni Appendix (Appendix A, Fig. 9b-c, Tables A.11-A.14): We verify M_max = 70 as the monotonic accuracy/latency Pareto elbow, bisect 59-66 exterior escape-lemniscate crossings to 10^-12 precision to numerically verify 126,318x jump suppression at R = 256 (matching our analytical O(R^-2 (ln R)^-1) prediction of 131,072x within 3.6%), demonstrate +33.0 pp Two-Spirals readout recovery (58.5% -> 91.5%) via packed INT12 in +33 B, and confirm step-down Holm-Bonferroni superiority over Linear-INT8 across all four datasets (p_Holm <= 0.0254).

### Declarations
- This manuscript is original, is not under consideration by any other journal, and has been approved by all authors.
- All three authors (related family members) are transparently disclosed as co-inventors on pending national patent applications (TURKPATENT TR 2026/016285, TR 2026/016633, TR 2026/020266), alongside Volkan Dagli's leadership and equity relationship with ITouch Systems, in both the manuscript and the accompanying Declaration of Competing Interests.
- AI-assisted editorial and refactoring tools (Google Antigravity / Gemini) used during manuscript preparation are transparently disclosed per Elsevier policy; all proofs, binaries, and experiments were independently verified by the authors.
- All source code (fns_q16.c, FNS_Q1_Theorems.lean, ARM Cortex-M4 cross-compilation harness, self-contained UCI/C99 pytest suite, Python benchmarks) and raw JSON telemetry are provided in the supplementary replication archive for independent academic verification.

Thank you for your time and consideration.

Sincerely,
Volkan Dagli (on behalf of Zerrin Dagli and Daghan Dagli)
Anadolu University & ITouch Systems, Cukurova University Technopark, Turkiye
vdagli@aof.anadolu.edu.tr
