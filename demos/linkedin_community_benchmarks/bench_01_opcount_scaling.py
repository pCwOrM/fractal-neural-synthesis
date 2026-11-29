#!/usr/bin/env python3
"""
Benchmark 1: Per-Inference Op Counts, Iteration Counts & Wider-Layer Scaling
(Addresses faizan ahmed & David Leon on memory-traffic vs. compute trade-offs).

Uses real vectorized Mandelbrot escape dynamics from src/mandelbrot_core.py and
compares:
  - Stored-Weight FP32 / INT8 MLP baseline (DRAM/Flash read energy + MACs)
  - FNS 24-byte seed generator at max_iter in {16, 32, 64, 100}

Run:
    python demos/linkedin_community_benchmarks/bench_01_opcount_scaling.py
"""
from __future__ import annotations

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.mandelbrot_core import compute_mandelbrot_patch  # noqa: E402

# Standard 45nm/28nm-normalized Horowitz energy constants (pJ) for analytical comparison
E_FP64_OP_PJ = 12.0   # ~64-bit FP arithmetic op
E_FP32_MAC_PJ = 4.6   # 32-bit FP add + mul
E_DRAM_BYTE_PJ = 160.0  # ~640 pJ per 32-bit word (160 pJ/byte) off-chip DRAM fetch
E_SRAM_BYTE_PJ = 1.25   # ~5 pJ per 32-bit word on-chip SRAM fetch


def measure_avg_iters(cx: float = -0.10109636384562, cy: float = 0.95628651080914,
                      zoom: float = 45.0, res: int = 128, max_iter: int = 32) -> float:
    _, _, esc = compute_mandelbrot_patch(cx, cy, zoom, res=res, max_iter=max_iter)
    # esc[i,j] is 0-indexed escape step for escaped pixels, max_iter for bounded pixels
    actual_iters = np.where(esc < max_iter, esc + 1, max_iter)
    return float(np.mean(actual_iters))


def main() -> int:
    iter_budgets = [16, 32, 64, 100]
    avg_iters_map = {m: measure_avg_iters(max_iter=m) for m in iter_budgets}

    widths = [32, 128, 512, 2048]
    in_dim = 64
    ops_per_iter = 7  # z_r^2 - z_i^2 + c_r, 2*z_r*z_i + c_i, r^2 + i^2 > 4

    print("=== FNS Measured Average Iterations (Cusp Patch 128x128) ===")
    for m, avg in avg_iters_map.items():
        print(f"  max_iter={m:3d} -> mean_iters/pixel = {avg:.2f} | ops/weight = {avg * ops_per_iter:.1f}")

    print("\n=== Wider-Layer Per-Inference Comparison (in_dim=64) ===")
    stored_dram_pj = []
    fns_pj_by_m = {m: [] for m in iter_budgets}
    stored_ops = []
    fns_ops_32 = []

    for w in widths:
        n_weights = in_dim * w
        macs = n_weights  # 1 MAC per weight
        stored_bytes = n_weights * 4  # FP32 stored weights
        e_stored = macs * E_FP32_MAC_PJ + stored_bytes * E_DRAM_BYTE_PJ
        stored_dram_pj.append(e_stored / 1e6)  # uJ
        stored_ops.append(macs * 2)  # mul + add

        for m in iter_budgets:
            # Suppose 16x16 patch pixels (or direct per-weight synthesis) scaled to n_weights
            # Here we report exact per-weight synthesis cost + MACs (honest worst-case: 1 pixel/weight)
            mean_it = avg_iters_map[m]
            gen_ops = n_weights * mean_it * ops_per_iter
            e_fns = (macs * E_FP32_MAC_PJ) + (gen_ops * E_FP64_OP_PJ) + (24 * E_DRAM_BYTE_PJ)
            fns_pj_by_m[m].append(e_fns / 1e6)  # uJ
            if m == 32:
                fns_ops_32.append(gen_ops + macs * 2)

        print(
            f"  width={w:4d} (weights={n_weights:6d}) | Stored FP32+DRAM={stored_dram_pj[-1]:8.3f} uJ "
            f"| FNS(m=16)={fns_pj_by_m[16][-1]:8.3f} uJ | FNS(m=32)={fns_pj_by_m[32][-1]:8.3f} uJ "
            f"| FNS(m=100)={fns_pj_by_m[100][-1]:8.3f} uJ"
        )

    # Plot 2-panel figure
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.8), dpi=240, facecolor="#0B1120")
    fig.subplots_adjust(left=0.07, right=0.97, top=0.81, bottom=0.15, wspace=0.25)

    fig.text(0.03, 0.93, "FNS Op-Count, Iteration Budget & Wider-Layer Energy Scaling", color="#F8FAFC", fontsize=15, fontweight="bold")
    fig.text(0.03, 0.88, "Measured mean iterations on src/mandelbrot_core.py (Horowitz 45nm energy model: 160 pJ/B DRAM vs. 12 pJ/op FP64)", color="#94A3B8", fontsize=9.8)

    # Panel A: Energy vs layer width
    ax1.set_facecolor("#111827")
    ax1.plot(widths, stored_dram_pj, "o-", color="#F43F5E", lw=2.5, ms=7, label="Stored FP32 (DRAM fetch + MAC)")
    palette = {16: "#10B981", 32: "#38BDF8", 64: "#A78BFA", 100: "#F59E0B"}
    for m in iter_budgets:
        ax1.plot(widths, fns_pj_by_m[m], "s--", color=palette[m], lw=2.0, ms=6,
                 label=f"FNS 24B (max_iter={m}, mean={avg_iters_map[m]:.1f})")
    ax1.set_xscale("log", base=2)
    ax1.set_yscale("log")
    ax1.set_xticks(widths)
    ax1.set_xticklabels([str(w) for w in widths], color="#E2E8F0")
    ax1.set_xlabel("Hidden Layer Width W (in_dim = 64)", color="#CBD5E1", fontsize=9.8)
    ax1.set_ylabel("Estimated Energy per Inference (uJ, log)", color="#CBD5E1", fontsize=9.8)
    ax1.set_title("A. Wider-Layer Energy: DRAM vs. Iteration Budget", color="#F1F5F9", fontsize=11.2, fontweight="bold", loc="left", pad=10)
    ax1.grid(True, which="both", color="#1E293B", ls="--", lw=0.7)
    ax1.tick_params(colors="#94A3B8")
    for sp in ["top", "right"]:
        ax1.spines[sp].set_visible(False)
    for sp in ["bottom", "left"]:
        ax1.spines[sp].set_color("#334155")
    ax1.legend(loc="upper left", frameon=True, facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0", fontsize=8.0)

    # Panel B: Measured mean iters & ops/weight by max_iter
    ax2.set_facecolor("#111827")
    x = np.arange(len(iter_budgets))
    means = [avg_iters_map[m] for m in iter_budgets]
    ops_w = [avg_iters_map[m] * ops_per_iter for m in iter_budgets]
    bars = ax2.bar(x, ops_w, width=0.52, color=[palette[m] for m in iter_budgets], alpha=0.9)
    ax2.axhline(4 * E_DRAM_BYTE_PJ / E_FP64_OP_PJ, color="#F43F5E", ls=":", lw=1.8,
                label=f"Break-even vs FP32 DRAM fetch (~{4*E_DRAM_BYTE_PJ/E_FP64_OP_PJ:.1f} FP64 ops)")
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"max_iter={m}" for m in iter_budgets], color="#E2E8F0", fontsize=9.2)
    ax2.set_ylabel("Measured Arithmetic Ops / Generated Weight", color="#CBD5E1", fontsize=9.8)
    ax2.set_title("B. Measured Ops/Weight vs. DRAM Break-Even", color="#F1F5F9", fontsize=11.2, fontweight="bold", loc="left", pad=10)
    ax2.grid(axis="y", color="#1E293B", ls="--", lw=0.7)
    ax2.tick_params(colors="#94A3B8")
    for sp in ["top", "right"]:
        ax2.spines[sp].set_visible(False)
    for sp in ["bottom", "left"]:
        ax2.spines[sp].set_color("#334155")
    for b, m_it, ow in zip(bars, means, ops_w):
        ax2.text(b.get_x() + b.get_width()/2, ow + 8, f"{ow:.0f} ops\n({m_it:.1f} iters)",
                 ha="center", va="bottom", color="#F8FAFC", fontsize=8.3, fontweight="bold")
    ax2.set_ylim(0, max(ops_w) * 1.24)
    ax2.legend(loc="upper left", frameon=True, facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0", fontsize=8.2)

    fig.text(0.03, 0.03, "Source: github.com/pCwOrM/fractal-neural-synthesis  |  demos/linkedin_community_benchmarks/bench_01_opcount_scaling.py", color="#64748B", fontsize=8.4)
    out_png = os.path.join(REPO_ROOT, "figures", "bench_01_opcount_scaling.png")
    plt.savefig(out_png, dpi=240, facecolor=fig.get_facecolor())
    print("\nSAVED:", out_png)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
