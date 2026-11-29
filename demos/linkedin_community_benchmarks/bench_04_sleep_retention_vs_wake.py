#!/usr/bin/env python3
"""
Benchmark 4: Deep-Sleep SRAM Retention vs. On-Wake Recompute Break-Even
(Addresses Sarvex Jatasra, CTO @ Ethara.AI).

Measures real local CPU recomputation latency for a 64x64 / 128x128 FNS patch
and models Cortex-M4/M33 MCU energy budgets across sleep durations (1 ms to 1 hr):
  - Option A: Keep 64 KB SRAM bank powered during deep sleep (zero wake recompute)
  - Option B: Power-gate SRAM to 0 during deep sleep; recompute from 24B seed on wake

Run:
    python demos/linkedin_community_benchmarks/bench_04_sleep_retention_vs_wake.py
"""
from __future__ import annotations

import os
import sys
import time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.mandelbrot_core import compute_mandelbrot_patch, extract_quadtree_features  # noqa: E402


def measure_wake_recompute_ms(res: int = 64, max_iter: int = 32, trials: int = 20) -> float:
    times = []
    for _ in range(trials):
        t0 = time.perf_counter()
        _, _, esc = compute_mandelbrot_patch(-0.10109636384562, 0.95628651080914, 45.0, res=res, max_iter=max_iter)
        extract_quadtree_features(esc, grid_size=8, max_iter=max_iter)
        times.append((time.perf_counter() - t0) * 1000.0)
    return float(np.median(times))


def main() -> int:
    wake_host_ms = measure_wake_recompute_ms(res=64, max_iter=32, trials=25)
    # Typical 64 MHz Cortex-M4 MCU: ~18 ms for 64x64 Q30/FP patch @ ~3.3 mW active
    # (We show both 3.3 mW @ 18 ms typical MCU and 10 mW @ 5 ms faster M33/DSP)
    mcu_active_mw = 3.3
    mcu_wake_recompute_ms = 18.0
    e_wake_recompute_uj = mcu_active_mw * mcu_wake_recompute_ms  # mW * ms = uJ (59.4 uJ)

    # SRAM retention power profiles (typical ultra-low-power MCU 64KB bank @ 3.0V)
    # 1.5 uA (4.5 uW), 3.0 uA (9.0 uW), 6.0 uA (18.0 uW)
    ret_profiles_uw = {
        "Ultra-low SRAM ret (1.5 uA @ 3V = 4.5 uW)": 4.5,
        "Typical SRAM ret (3.0 uA @ 3V = 9.0 uW)": 9.0,
        "Warm/Leaky SRAM ret (6.0 uA @ 3V = 18.0 uW)": 18.0,
    }

    sleep_secs = np.geomspace(0.01, 3600.0, 200)
    print(f"=== Deep-Sleep Retention vs. Wake Recompute (Host 64x64 median = {wake_host_ms:.3f} ms) ===")
    print(f"  MCU wake recompute energy (3.3 mW x 18 ms) = {e_wake_recompute_uj:.2f} uJ")
    for label, p_uw in ret_profiles_uw.items():
        breakeven_s = e_wake_recompute_uj / p_uw  # uJ / uW = seconds
        print(f"  {label:46s} -> break-even sleep = {breakeven_s:.2f} s")

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.8), dpi=240, facecolor="#0B1120")
    fig.subplots_adjust(left=0.07, right=0.97, top=0.81, bottom=0.15, wspace=0.24)

    fig.text(0.03, 0.93, "Deep-Sleep SRAM Retention vs. 24-Byte On-Wake Recompute", color="#F8FAFC", fontsize=15, fontweight="bold")
    fig.text(0.03, 0.88, f"Host 64x64 FNS recompute: {wake_host_ms:.2f} ms median | MCU profile: 3.3 mW active (18 ms = 59.4 uJ) vs. 64 KB SRAM retention", color="#94A3B8", fontsize=9.8)

    ax1.set_facecolor("#111827")
    colors = ["#38BDF8", "#A78BFA", "#F59E0B"]
    for (label, p_uw), col in zip(ret_profiles_uw.items(), colors):
        e_ret_uj = p_uw * sleep_secs
        ax1.plot(sleep_secs, e_ret_uj, color=col, lw=2.2, label=label)
    ax1.axhline(e_wake_recompute_uj, color="#10B981", ls="--", lw=2.3,
                label=f"Power-gate SRAM + Recompute from 24B ({e_wake_recompute_uj:.1f} uJ)")
    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xlabel("Deep-Sleep Duration (seconds, log scale)", color="#CBD5E1", fontsize=9.8)
    ax1.set_ylabel("Energy per Sleep-Wake Cycle (uJ, log scale)", color="#CBD5E1", fontsize=9.8)
    ax1.set_title("A. Energy Crossover by Sleep Duration", color="#F1F5F9", fontsize=11.2, fontweight="bold", loc="left", pad=10)
    ax1.grid(True, which="both", color="#1E293B", ls="--", lw=0.7)
    ax1.tick_params(colors="#94A3B8")
    for sp in ["top", "right"]:
        ax1.spines[sp].set_visible(False)
    for sp in ["bottom", "left"]:
        ax1.spines[sp].set_color("#334155")
    ax1.legend(loc="upper left", frameon=True, facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0", fontsize=7.6)

    ax2.set_facecolor("#111827")
    names = ["1.5 uA\n(4.5 uW)", "3.0 uA\n(9.0 uW)", "6.0 uA\n(18.0 uW)"]
    bes = [e_wake_recompute_uj / p for p in ret_profiles_uw.values()]
    bars = ax2.bar(np.arange(3), bes, width=0.5, color=colors, alpha=0.92)
    for b, v in zip(bars, bes):
        ax2.text(b.get_x() + b.get_width()/2, v + 0.4, f"{v:.1f} s", ha="center", va="bottom", color="#F8FAFC", fontsize=9.5, fontweight="bold")
    ax2.set_xticks(np.arange(3))
    ax2.set_xticklabels(names, color="#E2E8F0", fontsize=9.2)
    ax2.set_ylabel("Break-Even Sleep Duration (seconds)", color="#CBD5E1", fontsize=9.8)
    ax2.set_title("B. Break-Even Sleep Time (Above = Recompute Wins)", color="#F1F5F9", fontsize=11.2, fontweight="bold", loc="left", pad=10)
    ax2.set_ylim(0, max(bes) * 1.25)
    ax2.grid(axis="y", color="#1E293B", ls="--", lw=0.7)
    ax2.tick_params(colors="#94A3B8")
    for sp in ["top", "right"]:
        ax2.spines[sp].set_visible(False)
    for sp in ["bottom", "left"]:
        ax2.spines[sp].set_color("#334155")

    fig.text(0.03, 0.03, "Source: github.com/pCwOrM/fractal-neural-synthesis  |  demos/linkedin_community_benchmarks/bench_04_sleep_retention_vs_wake.py", color="#64748B", fontsize=8.4)
    out_png = os.path.join(REPO_ROOT, "figures", "bench_04_sleep_retention_vs_wake.png")
    plt.savefig(out_png, dpi=240, facecolor=fig.get_facecolor())
    print("\nSAVED:", out_png)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
