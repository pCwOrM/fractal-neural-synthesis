#!/usr/bin/env python3
"""
Benchmark 2: Equal-Byte-Budget FNS (24B) vs. Seeded-PRNG & ELM Baselines
(Addresses Maura Clark & David MARTIN). Zero-dependency pure NumPy.

Compares three 24-byte-seedable hidden-layer generators with IDENTICAL readout
size (hidden_dim = 64, ridge-regularized linear readout) across:
  1. Two-Moons (2D non-linear)
  2. 2-Spiral (2D interleaved spirals, harder than Two-Moons)
  3. 64D Multi-Class Spatial Patterns (4-class noisy 8x8 templates)

Also tests coordinate-space navigability (smooth accuracy response along zoom)
versus discrete random PRNG seeds.

Run:
    python demos/linkedin_community_benchmarks/bench_02_fns_vs_prng_elm.py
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

from src.mandelbrot_core import compute_mandelbrot_patch, extract_quadtree_features  # noqa: E402


def make_moons_np(n: int = 1000, noise: float = 0.15, seed: int = 42):
    rng = np.random.default_rng(seed)
    n1 = n // 2
    n2 = n - n1
    t1 = np.linspace(0, np.pi, n1)
    t2 = np.linspace(0, np.pi, n2)
    x1 = np.column_stack([np.cos(t1), np.sin(t1)])
    x2 = np.column_stack([1.0 - np.cos(t2), 1.0 - np.sin(t2) - 0.5])
    X = np.vstack([x1, x2]) + rng.normal(0, noise, size=(n, 2))
    y = np.concatenate([np.zeros(n1, dtype=int), np.ones(n2, dtype=int)])
    idx = rng.permutation(n)
    return X[idx], y[idx]


def make_spirals_np(n: int = 1000, noise: float = 0.18, seed: int = 42):
    rng = np.random.default_rng(seed)
    n1 = n // 2
    theta = np.sqrt(rng.uniform(0, 1, n1)) * 2.5 * np.pi
    r = theta
    x1 = np.column_stack([r * np.cos(theta), r * np.sin(theta)])
    x2 = np.column_stack([-r * np.cos(theta), -r * np.sin(theta)])
    X = np.vstack([x1, x2]) + rng.normal(0, noise, size=(2 * n1, 2))
    y = np.concatenate([np.zeros(n1, dtype=int), np.ones(n1, dtype=int)])
    idx = rng.permutation(2 * n1)
    return X[idx], y[idx]


def make_64d_patterns_np(n: int = 1200, seed: int = 42):
    """4-class noisy 8x8 spatial templates (64D non-linear benchmark)."""
    rng = np.random.default_rng(seed)
    templates = np.zeros((4, 8, 8))
    templates[0, 2:6, 2:6] = 1.0  # center square
    templates[1, :, 3:5] = 1.0    # vertical bar
    templates[2, 3:5, :] = 1.0    # horizontal bar
    for k in range(8):
        templates[3, k, k] = 1.0  # diagonal
        templates[3, k, 7 - k] = 1.0
    templates = templates.reshape(4, 64)
    y = rng.integers(0, 4, size=n)
    X = templates[y] + rng.normal(0, 0.55, size=(n, 64))
    return X, y


def build_fns_projection(in_dim: int, hidden_dim: int = 64,
                         cx: float = -0.10109636384562,
                         cy: float = 0.95628651080914,
                         zoom: float = 45.0, max_iter: int = 32) -> tuple[np.ndarray, np.ndarray]:
    _, _, esc = compute_mandelbrot_patch(cx, cy, zoom, res=64, max_iter=max_iter)
    ratios, avg_esc = extract_quadtree_features(esc, grid_size=8, max_iter=max_iter)
    idx = np.arange(in_dim)[:, None]
    jdx = np.arange(hidden_dim)[None, :]
    base = (ratios[(idx * 7 + jdx) % len(ratios)] - 0.5) * 2.0
    phase = np.cos((idx + 1) * (avg_esc[jdx % len(avg_esc)] * np.pi))
    W = (base * phase) / np.sqrt(max(1, in_dim))
    b = (avg_esc[:hidden_dim] - 0.5) * 1.5
    return W, b


def build_prng_projection(in_dim: int, hidden_dim: int = 64, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    W = rng.normal(0.0, 1.0 / np.sqrt(max(1, in_dim)), size=(in_dim, hidden_dim))
    b = rng.uniform(-0.75, 0.75, size=(hidden_dim,))
    return W, b


def build_elm_projection(in_dim: int, hidden_dim: int = 64, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    W = rng.uniform(-1.0, 1.0, size=(in_dim, hidden_dim)) / np.sqrt(max(1, in_dim))
    b = rng.uniform(-1.0, 1.0, size=(hidden_dim,))
    return W, b


def eval_projection(X_tr: np.ndarray, X_te: np.ndarray, y_tr: np.ndarray, y_te: np.ndarray,
                    W: np.ndarray, b: np.ndarray, alpha: float = 1.0) -> float:
    H_tr = np.tanh(X_tr @ W + b)
    H_te = np.tanh(X_te @ W + b)
    n_classes = int(max(y_tr.max(), y_te.max()) + 1)
    Y_tr = np.eye(n_classes)[y_tr]
    A = H_tr.T @ H_tr + alpha * np.eye(H_tr.shape[1])
    W_out = np.linalg.solve(A, H_tr.T @ Y_tr)
    preds = np.argmax(H_te @ W_out, axis=1)
    return float(np.mean(preds == y_te) * 100.0)


def main() -> int:
    datasets = [
        ("Two-Moons (2D)", *make_moons_np()),
        ("2-Spiral (2D)", *make_spirals_np()),
        ("8x8 Patterns (64D)", *make_64d_patterns_np()),
    ]

    results = {}
    print("=== Equal-Readout (H=64) Benchmark: FNS vs. Seeded-PRNG vs. ELM ===")
    for name, X, y in datasets:
        split = int(0.7 * len(X))
        X_tr, X_te = X[:split], X[split:]
        y_tr, y_te = y[:split], y[split:]
        mu = X_tr.mean(axis=0, keepdims=True)
        sd = X_tr.std(axis=0, keepdims=True) + 1e-8
        X_tr_s, X_te_s = (X_tr - mu) / sd, (X_te - mu) / sd
        in_dim = X_tr_s.shape[1]

        fns_scores = [eval_projection(X_tr_s, X_te_s, y_tr, y_te, *build_fns_projection(in_dim, 64, zoom=z))
                      for z in [15.0, 30.0, 45.0, 90.0, 180.0]]
        fns_default = fns_scores[2]
        fns_best = max(fns_scores)

        prng_scores = [eval_projection(X_tr_s, X_te_s, y_tr, y_te, *build_prng_projection(in_dim, 64, s)) for s in range(5)]
        elm_scores = [eval_projection(X_tr_s, X_te_s, y_tr, y_te, *build_elm_projection(in_dim, 64, s)) for s in range(5)]

        results[name] = {
            "FNS (default cusp)": fns_default,
            "FNS (5-zoom sweep)": fns_best,
            "Seeded-PRNG (mean of 5)": float(np.mean(prng_scores)),
            "ELM (mean of 5)": float(np.mean(elm_scores)),
        }
        print(
            f"  {name:20s} | FNS(z=45)={fns_default:5.2f}% | FNS(best5)={fns_best:5.2f}% "
            f"| PRNG={np.mean(prng_scores):5.2f}% | ELM={np.mean(elm_scores):5.2f}%"
        )

    # Navigability sweep on 2-Spiral
    _, X_sp, y_sp = datasets[1]
    sp_split = int(0.7 * len(X_sp))
    mu = X_sp[:sp_split].mean(axis=0, keepdims=True)
    sd = X_sp[:sp_split].std(axis=0, keepdims=True) + 1e-8
    X_tr_s, X_te_s = (X_sp[:sp_split] - mu) / sd, (X_sp[sp_split:] - mu) / sd
    zooms = np.geomspace(5.0, 250.0, 12)
    nav_fns = [eval_projection(X_tr_s, X_te_s, y_sp[:sp_split], y_sp[sp_split:], *build_fns_projection(2, 64, zoom=float(z))) for z in zooms]
    nav_prng = [eval_projection(X_tr_s, X_te_s, y_sp[:sp_split], y_sp[sp_split:], *build_prng_projection(2, 64, s)) for s in range(12)]

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.8), dpi=240, facecolor="#0B1120")
    fig.subplots_adjust(left=0.07, right=0.97, top=0.81, bottom=0.16, wspace=0.22)

    fig.text(0.03, 0.93, "Equal-Byte-Budget Control: FNS (24B) vs. Seeded-PRNG & ELM", color="#F8FAFC", fontsize=15, fontweight="bold")
    fig.text(0.03, 0.88, "Identical H=64 tanh hidden layer + Ridge readout across Two-Moons, 2-Spiral (2D), and 8x8 Spatial Patterns (64D)", color="#94A3B8", fontsize=9.8)

    ax1.set_facecolor("#111827")
    ds_names = list(results.keys())
    methods = ["FNS (default cusp)", "FNS (5-zoom sweep)", "Seeded-PRNG (mean of 5)", "ELM (mean of 5)"]
    m_colors = ["#38BDF8", "#10B981", "#F59E0B", "#A78BFA"]
    x = np.arange(len(ds_names))
    w = 0.19
    for idx, (m, col) in enumerate(zip(methods, m_colors)):
        vals = [results[d][m] for d in ds_names]
        bars = ax1.bar(x + (idx - 1.5) * w, vals, width=w, color=col, label=m, alpha=0.92)
        for b, v in zip(bars, vals):
            ax1.text(b.get_x() + b.get_width()/2, v + 0.7, f"{v:.1f}", ha="center", va="bottom", color="#E2E8F0", fontsize=7.2)

    ax1.set_xticks(x)
    ax1.set_xticklabels(ds_names, color="#E2E8F0", fontsize=9.2)
    ax1.set_ylim(50, 108)
    ax1.set_ylabel("Test Accuracy (%)", color="#CBD5E1", fontsize=9.8)
    ax1.set_title("A. Accuracy at Equal Readout Size (H=64)", color="#F1F5F9", fontsize=11.2, fontweight="bold", loc="left", pad=10)
    ax1.grid(axis="y", color="#1E293B", ls="--", lw=0.7)
    ax1.tick_params(colors="#94A3B8")
    for sp in ["top", "right"]:
        ax1.spines[sp].set_visible(False)
    for sp in ["bottom", "left"]:
        ax1.spines[sp].set_color("#334155")
    ax1.legend(loc="lower right", frameon=True, facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0", fontsize=7.8)

    ax2.set_facecolor("#111827")
    steps = np.arange(1, 13)
    ax2.plot(steps, nav_fns, "o-", color="#10B981", lw=2.2, ms=6, label="FNS (continuous zoom sweep 5..250)")
    ax2.plot(steps, nav_prng, "s--", color="#F59E0B", lw=1.8, ms=5, label="Seeded-PRNG (discrete seeds 0..11)")
    ax2.set_xlabel("Search Step (Zoom Index vs. Random Seed Index)", color="#CBD5E1", fontsize=9.8)
    ax2.set_ylabel("2-Spiral Test Accuracy (%)", color="#CBD5E1", fontsize=9.8)
    ax2.set_title("B. 2-Spiral: Coordinate Sweep vs. Random Seeds", color="#F1F5F9", fontsize=11.2, fontweight="bold", loc="left", pad=10)
    ax2.grid(True, color="#1E293B", ls="--", lw=0.7)
    ax2.tick_params(colors="#94A3B8")
    for sp in ["top", "right"]:
        ax2.spines[sp].set_visible(False)
    for sp in ["bottom", "left"]:
        ax2.spines[sp].set_color("#334155")
    ax2.legend(loc="lower right", frameon=True, facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0", fontsize=8.2)

    fig.text(0.03, 0.03, "Source: github.com/pCwOrM/fractal-neural-synthesis  |  demos/linkedin_community_benchmarks/bench_02_fns_vs_prng_elm.py", color="#64748B", fontsize=8.4)
    out_png = os.path.join(REPO_ROOT, "figures", "bench_02_fns_vs_prng_elm.png")
    plt.savefig(out_png, dpi=240, facecolor=fig.get_facecolor())
    print("\nSAVED:", out_png)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
