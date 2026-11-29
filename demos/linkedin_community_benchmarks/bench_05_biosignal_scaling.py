#!/usr/bin/env python3
"""
Benchmark 5: High-Dimensional Continuous Biosignal Scaling (24-Byte Generator)
(Addresses Atul Shukla on scaling beyond low-D tabular data to continuous biosignals).

Tests FNS (24-byte coordinate seed + compact ridge readout, H=64) on multi-channel
continuous ECG/EEG-like signal windows across input dimensions:
  - 4 channels x 128 samples  =  512-D
  - 8 channels x 128 samples  = 1024-D
  - 16 channels x 256 samples = 4096-D

Compares two front-ends feeding the exact same 24-byte FNS hidden layer:
  1. Raw unaligned time-domain samples (phase-sensitive)
  2. Shift-invariant spectral-band magnitudes (rFFT bins per channel)

Run:
    python demos/linkedin_community_benchmarks/bench_05_biosignal_scaling.py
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


def make_biosignal_dataset(n_windows: int, n_channels: int, n_samples: int, seed: int = 42):
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 2.0 * np.pi, n_samples)
    X_raw = np.zeros((n_windows, n_channels * n_samples), dtype=np.float64)
    X_spec = np.zeros((n_windows, n_channels * (n_samples // 2 + 1)), dtype=np.float64)
    y = rng.integers(0, 2, size=n_windows)
    for i in range(n_windows):
        freqs = rng.uniform(1.0, 4.0, size=(n_channels, 1))
        phases = rng.uniform(0, 2 * np.pi, size=(n_channels, 1))
        sig = np.sin(freqs * t[None, :] + phases) + 0.25 * rng.normal(size=(n_channels, n_samples))
        if y[i] == 1:
            b_start = int(rng.integers(n_samples // 4, n_samples // 2))
            b_len = n_samples // 6
            ch_sub = rng.choice(n_channels, size=max(1, n_channels // 3), replace=False)
            sig[ch_sub, b_start:b_start + b_len] += 1.6 * np.sin(14.0 * t[b_start:b_start + b_len])
        X_raw[i] = sig.reshape(-1)
        X_spec[i] = np.abs(np.fft.rfft(sig, axis=1)).reshape(-1)
    return X_raw, X_spec, y


def build_fns_projection(in_dim: int, hidden_dim: int = 64) -> tuple[np.ndarray, np.ndarray]:
    _, _, esc = compute_mandelbrot_patch(-0.10109636384562, 0.95628651080914, 45.0, res=64, max_iter=32)
    ratios, avg_esc = extract_quadtree_features(esc, grid_size=8, max_iter=32)
    idx = np.arange(in_dim)[:, None]
    jdx = np.arange(hidden_dim)[None, :]
    base = (ratios[(idx * 11 + jdx * 3) % len(ratios)] - 0.5) * 2.0
    phase = np.cos((idx + 1) * (avg_esc[jdx % len(avg_esc)] * np.pi))
    W = (base * phase) / np.sqrt(max(1, in_dim))
    b = (avg_esc[:hidden_dim] - 0.5) * 1.2
    return W, b


def eval_fns(X: np.ndarray, y: np.ndarray, hidden_dim: int = 64) -> tuple[float, float]:
    split = int(0.7 * len(X))
    X_tr, X_te = X[:split], X[split:]
    y_tr, y_te = y[:split], y[split:]
    mu = X_tr.mean(axis=0, keepdims=True)
    sd = X_tr.std(axis=0, keepdims=True) + 1e-8
    X_tr_s, X_te_s = (X_tr - mu) / sd, (X_te - mu) / sd

    W, b = build_fns_projection(X.shape[1], hidden_dim)
    H_tr = np.tanh(X_tr_s @ W + b)
    Y_tr = np.eye(2)[y_tr]
    W_out = np.linalg.solve(H_tr.T @ H_tr + 1.0 * np.eye(hidden_dim), H_tr.T @ Y_tr)

    t0 = time.perf_counter()
    H_te = np.tanh(X_te_s @ W + b)
    preds = np.argmax(H_te @ W_out, axis=1)
    dt_ms = ((time.perf_counter() - t0) * 1000.0) / len(X_te)
    return float(np.mean(preds == y_te) * 100.0), dt_ms


def main() -> int:
    configs = [
        ("4ch x 128\n(512-D)", 4, 128),
        ("8ch x 128\n(1024-D)", 8, 128),
        ("16ch x 256\n(4096-D)", 16, 256),
    ]
    hidden_dim = 64
    raw_accs, spec_accs, spec_lats, dense_kb = [], [], [], []

    print("=== High-Dimensional Continuous Biosignal Scaling (FNS 24B Generator) ===")
    for _, ch, smp in configs:
        in_dim = ch * smp
        X_raw, X_spec, y = make_biosignal_dataset(600, ch, smp, seed=42 + ch)
        acc_raw, _ = eval_fns(X_raw, y, hidden_dim)
        acc_spec, dt_spec = eval_fns(X_spec, y, hidden_dim)
        kb = (in_dim * hidden_dim * 4) / 1024.0
        raw_accs.append(acc_raw)
        spec_accs.append(acc_spec)
        spec_lats.append(dt_spec)
        dense_kb.append(kb)
        print(
            f"  {in_dim:4d}-D ({ch}ch x {smp}) | Raw Acc={acc_raw:5.2f}% | rFFT+FNS Acc={acc_spec:5.2f}% "
            f"| Dense FP32={kb:6.1f} KB vs FNS=24 B | Latency={dt_spec:.4f} ms/win"
        )

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.8), dpi=240, facecolor="#0B1120")
    fig.subplots_adjust(left=0.07, right=0.97, top=0.81, bottom=0.16, wspace=0.25)

    fig.text(0.03, 0.93, "High-Dimensional Biosignal Scaling with Constant 24-Byte FNS Generator", color="#F8FAFC", fontsize=15, fontweight="bold")
    fig.text(0.03, 0.88, "Multi-channel continuous signal windows (512-D to 4096-D): Raw Waveform vs. rFFT Magnitude into FNS (H=64)", color="#94A3B8", fontsize=9.8)

    x = np.arange(len(configs))
    labels = [c[0] for c in configs]
    w = 0.34

    ax1.set_facecolor("#111827")
    b_raw = ax1.bar(x - w/2, raw_accs, width=w, color="#F59E0B", alpha=0.9, label="Raw Unaligned Waveform -> FNS (24B)")
    b_spec = ax1.bar(x + w/2, spec_accs, width=w, color="#10B981", alpha=0.92, label="rFFT Spectral Front-End -> FNS (24B)")
    for b_bar, a in zip(b_raw, raw_accs):
        ax1.text(b_bar.get_x() + b_bar.get_width()/2, a + 1.0, f"{a:.1f}%", ha="center", va="bottom", color="#FDE68A", fontsize=8.2, fontweight="bold")
    for b_bar, a, l in zip(b_spec, spec_accs, spec_lats):
        ax1.text(b_bar.get_x() + b_bar.get_width()/2, a + 1.0, f"{a:.1f}%\n({l:.3f}ms)", ha="center", va="bottom", color="#A7F3D0", fontsize=8.0, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, color="#E2E8F0", fontsize=9.2)
    ax1.set_ylim(45, 115)
    ax1.set_ylabel("Test Accuracy (%)", color="#CBD5E1", fontsize=9.8)
    ax1.set_title("A. Biosignal Burst Detection (512-D -> 4096-D)", color="#F1F5F9", fontsize=11.2, fontweight="bold", loc="left", pad=10)
    ax1.grid(axis="y", color="#1E293B", ls="--", lw=0.7)
    ax1.tick_params(colors="#94A3B8")
    for sp in ["top", "right"]:
        ax1.spines[sp].set_visible(False)
    for sp in ["bottom", "left"]:
        ax1.spines[sp].set_color("#334155")
    ax1.legend(loc="lower left", frameon=True, facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0", fontsize=8.0)

    ax2.set_facecolor("#111827")
    b_dense = ax2.bar(x - 0.18, dense_kb, width=0.34, color="#F43F5E", alpha=0.9, label="Stored FP32 Hidden Matrix (KB)")
    b_fns = ax2.bar(x + 0.18, [24.0 / 1024.0] * 3, width=0.34, color="#38BDF8", alpha=0.9, label="FNS Generator Seed (0.023 KB = 24 B)")
    for b_bar, kb in zip(b_dense, dense_kb):
        ax2.text(b_bar.get_x() + b_bar.get_width()/2, kb * 1.12, f"{kb:.0f} KB", ha="center", va="bottom", color="#FDA4AF", fontsize=8.5, fontweight="bold")
    for b_bar in b_fns:
        ax2.text(b_bar.get_x() + b_bar.get_width()/2, 0.035, "24 B", ha="center", va="bottom", color="#BAE6FD", fontsize=8.5, fontweight="bold")
    ax2.set_yscale("log")
    ax2.set_ylim(0.01, max(dense_kb) * 3.0)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, color="#E2E8F0", fontsize=9.2)
    ax2.set_ylabel("Hidden Layer Storage (KB, log scale)", color="#CBD5E1", fontsize=9.8)
    ax2.set_title("B. Generator Memory: Stored FP32 vs. 24-Byte Seed", color="#F1F5F9", fontsize=11.2, fontweight="bold", loc="left", pad=10)
    ax2.grid(True, which="both", color="#1E293B", ls="--", lw=0.7)
    ax2.tick_params(colors="#94A3B8")
    for sp in ["top", "right"]:
        ax2.spines[sp].set_visible(False)
    for sp in ["bottom", "left"]:
        ax2.spines[sp].set_color("#334155")
    ax2.legend(loc="upper left", frameon=True, facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0", fontsize=8.2)

    fig.text(0.03, 0.03, "Source: github.com/pCwOrM/fractal-neural-synthesis  |  demos/linkedin_community_benchmarks/bench_05_biosignal_scaling.py", color="#64748B", fontsize=8.4)
    out_png = os.path.join(REPO_ROOT, "figures", "bench_05_biosignal_scaling.png")
    plt.savefig(out_png, dpi=240, facecolor=fig.get_facecolor())
    print("\nSAVED:", out_png)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
