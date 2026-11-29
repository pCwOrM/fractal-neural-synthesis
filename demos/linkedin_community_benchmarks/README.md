# FNS Community Engineering Benchmarks & Reproducible Demos

Runnable, zero-bloat Python benchmarks built directly in response to systems, hardware, and numerical-analysis questions from engineers and researchers on LinkedIn.

## 1. Per-Inference Op Counts & Wider-Layer Energy Scaling
- **Script:** [`bench_01_opcount_scaling.py`](bench_01_opcount_scaling.py)
- **Questions addressed:** *faizan ahmed* & *David Leon* (memory-traffic vs. compute trade-off, iterations per generated weight, wider layers).
- **Key finding:** On the Universal Cusp (`zoom=45.0`), early-escape keeps mean iterations at `14.94` (`max_iter=16`) to `18.13` (`max_iter=100`), or `104.6–126.9` FP64 ops/pixel vs. `~53.3` FP64-equivalent ops for a 4-byte DRAM fetch. On a strict 1:1 per-weight basis without caching, compute exceeds DRAM fetch energy by `~1.96x–2.37x` — meaning the FNS boundary kernel wins specifically when Flash/SRAM capacity cannot hold static weights (24 B vs. 524 KB at `W=2048`) or when one synthesized patch/quadtree is amortized across batches/channels.

![Op Count & Wider Layer Scaling](../../figures/bench_01_opcount_scaling.png)

## 2. Equal-Byte-Budget Control: FNS (24B) vs. Seeded-PRNG & ELM
- **Script:** [`bench_02_fns_vs_prng_elm.py`](bench_02_fns_vs_prng_elm.py)
- **Questions addressed:** *Maura Clark* & *David MARTIN* (benchmarks beyond Two-Moons against equal-readout `Seeded-PRNG` and `ELM` baselines).
- **Key finding:** With an identical `H=64` tanh hidden layer + Ridge readout, `FNS (5-zoom sweep)` reaches **`99.44%`** on 64D spatial patterns (vs. `98.61%` PRNG, `99.22%` ELM), while isotropic `Seeded-PRNG` (`98.80%` / `97.73%`) outperforms a single correlated quadtree-tiled FNS projection (`87.33%` / `71.67%`) on low-D `Two-Moons` and `2-Spiral`.

![FNS vs PRNG & ELM](../../figures/bench_02_fns_vs_prng_elm.png)

## 3. Cross-Chip Determinism: Float64 FMA Drift vs. Int64 Q30 Fixed-Point
- **Script:** [`bench_03_fixed_point_determinism.py`](bench_03_fixed_point_determinism.py)
- **Questions addressed:** *Victor Yampolskiy* & *Salvatore Vaia* (cross-compiler FMA drift, chaotic orbit divergence, fixed-point integer determinism).
- **Key finding:** A 1-ULP FMA perturbation in `float64` produces exponential RMS orbit drift across `100` iterations (`0.000%` escape-time flip at `zoom=45.0`), whereas `int64 Q30` exhibits `14.18%–26.94%` quantization difference vs. `float64` near the boundary while guaranteeing **`0.000%` bit-exact cross-chip drift** between any two integer ALUs.

![Fixed-Point Determinism](../../figures/bench_03_fixed_point_determinism.png)

## 4. Deep-Sleep SRAM Retention vs. On-Wake Recompute
- **Script:** [`bench_04_sleep_retention_vs_wake.py`](bench_04_sleep_retention_vs_wake.py)
- **Questions addressed:** *Sarvex Jatasra* (keeping SRAM bank powered during deep sleep vs. power-gating SRAM and recomputing from 24 B on wake).
- **Key finding:** At a `59.40 uJ` wake-recompute budget (`3.3 mW x 18 ms` Cortex-M4 profile; `9.22 ms` host median), power-gating SRAM and recomputing from the 24-byte seed wins whenever sleep exceeds **`3.30 s`** (`18 uW` leaky SRAM), **`6.60 s`** (`9 uW` typical SRAM), or **`13.20 s`** (`4.5 uW` ultra-low SRAM).

![Sleep Retention vs Wake Recompute](../../figures/bench_04_sleep_retention_vs_wake.png)

## 5. High-Dimensional Continuous Biosignal Scaling (512-D to 4096-D)
- **Script:** [`bench_05_biosignal_scaling.py`](bench_05_biosignal_scaling.py)
- **Questions addressed:** *Atul Shukla* (scaling beyond low-D tabular data to multi-channel continuous biosignals).
- **Key finding:** Generator storage stays constant at **24 bytes** (`128 KB -> 1024 KB` saved at `4096-D`, `0.0035–0.0118 ms/window`), while single-layer `H=64` burst accuracy drops from `63.33%` (`512-D`) to `53.33%` (`4096-D`) without a compact per-channel pooling/spectral front-end — showing clearly where a lightweight feature extractor should sit before the 24-byte layer.

![Biosignal Scaling](../../figures/bench_05_biosignal_scaling.png)

## 6. In-Envelope Governed Topology Adaptation Simulation
- **Script:** [`bench_06_governed_topology_sim.py`](bench_06_governed_topology_sim.py)
- **Questions addressed:** *Dr. Thomas R. Glück* (keeping `GROW`, `PRUNE`, and `REWIRE` versioned, auditable, collision-free, and formally enclosed).
- **Key finding:** Over a 10-step structural adaptation sequence using 24-byte `(cx, cy, zoom)` module descriptors, disjoint aperture partitions (`P0..P7`), and an invariant-preserving commit gate, **7** safe transitions commit with a chained `SHA-256` ledger while **3** unsafe edits (partition collision, stability-corridor violation, locked-core prune) roll back cleanly inside the envelope with **`0.000000` L2 drift** on verified core modules.

![Governed Topology Simulation](../../figures/bench_06_governed_topology_sim.png)
