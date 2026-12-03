# 🎬 FNS & OED Media Showcase, Generator Code & Social Archive

This directory archives the video demonstrations, generator scripts, and public X, LinkedIn, and Hugging Face releases accompanying **Fractal Neural Synthesis (FNS v4.0)** (`arXiv:2611.32393`) and **Orbital Error Dynamics (OED v4.0)** (`arXiv:2609.30115`).

---

## 1. Videos & Generator Scripts (`videos/` & `scripts/`)

| Video | Format | Generator Scripts (`scripts/`) | Description |
| :--- | :--- | :--- | :--- |
| [`fns_1969_xor_gates_53tet.mp4`](videos/fns_1969_xor_gates_53tet.mp4) | `1080p30`, `32s`, `3.07 MB` | [`render_xor_53tet_video.py`](scripts/render_xor_53tet_video.py) | 1969 Minsky–Papert linear barrier vs. 24-byte procedural `AND / OR / NAND / XOR` separation & 4-Quadrant surface, scored in 53-TET (Hicaz → Rast) + Güneş Dili `380–750 nm`. |
| [`fns_xor_cellgemma_hero.mp4`](videos/fns_xor_cellgemma_hero.mp4) | `1080p30`, `20s`, `5.73 MB` | [`build_xor_audio.py`](scripts/build_xor_audio.py), [`cell_xor.html`](scripts/cell_xor.html), [`render_cell_xor.py`](scripts/render_cell_xor.py) | Living organic `24B FNS` cell animation with Bezier signal filaments, `0 B` procedural weight heatmap, `r = 0.50 → 1.00` scatter lock, and 53-TET Dik Hicaz → Rast/Hüseyni audio. |
| [`oed_v4_viral_crash_test.mp4`](videos/oed_v4_viral_crash_test.mp4) | `1080p30`, `24s`, `3.44 MB` | [`build_oed_data_and_audio.py`](scripts/build_oed_data_and_audio.py), [`oed_viral.html`](scripts/oed_viral.html), [`render_oed_viral.py`](scripts/render_oed_viral.py) | 4-Act OED v4.0 crash test using real 80-epoch `oed_v4_results.json` trajectories: `-73.4 pp` SGD collapse vs. `-0.73 pp` OED survival, `33×` fewer Cauchy leaps, and `661×` hidden-layer compression (`15,872 B → 24 B`). |

---

## 2. X (Twitter) Releases & Deep-Dive Threads

| Date | Topic | Link |
| :--- | :--- | :--- |
| Nov 25, 2026 | **FNS v4.0 Launch Post** (56s video & 10-fold CV benchmarks) | [`x.com/pCwOrM/status/2125587312805282000`](https://x.com/pCwOrM/status/2125587312805282000) |
| Nov 26, 2026 | **$10^0 \to 10^8$ Zoom Ablation** (Fourier vs. SHA-256 PRNG vs. $\partial\mathcal{M}$, 15s video) | [`x.com/pCwOrM/status/2125720523313467573`](https://x.com/pCwOrM/status/2125720523313467573) |
| Nov 27, 2026 | **X Article:** *"Your AI Doesn't Need Gigabytes. It Needs 24 Bytes and a Telescope."* | [`x.com/pCwOrM/status/2126098373249847455`](https://x.com/pCwOrM/status/2126098373249847455) |
| Nov 27, 2026 | **Live 24-Byte Weight Derivation** (18s boundary-dive video, 53-comma audio) | [`x.com/pCwOrM/status/2126394990561497457`](https://x.com/pCwOrM/status/2126394990561497457) |
| Nov 29, 2026 | **Hugging Face Space & 4 Geometric Apertures** Launch | [`x.com/pCwOrM/status/2126817154230329458`](https://x.com/pCwOrM/status/2126817154230329458) |
| Nov 30, 2026 | **6 Community Stress-Test Ablations** (`bench_01`–`bench_06`: wins & failure modes) | [`x.com/pCwOrM/status/2127241887417286954`](https://x.com/pCwOrM/status/2127241887417286954) |
| Dec 1, 2026 | **Wave 3: 1969 Perceptron Wall & Single 24B Neuron XOR** (32s video) | [`x.com/pCwOrM/status/2127831983455903964`](https://x.com/pCwOrM/status/2127831983455903964) |

---

## 3. LinkedIn Releases & Articles

| Chapter | Topic | Link |
| :--- | :--- | :--- |
| Launch Deck | **FNS v4.0 Release Carousel** (6-page visual summary) | [`lnkd.in/p/dF7U_teK`](https://lnkd.in/p/dF7U_teK) |
| Wave 1 | **24-Byte Neuron & 100+ Engineering Q&A** | [`lnkd.in/p/daKG43Ta`](https://lnkd.in/p/daKG43Ta) |
| Wave 2 | **4 Geometric Apertures & 53-TET Sonification** | [`lnkd.in/p/diku395S`](https://lnkd.in/p/diku395S) |
| Article Spotlight | **LinkedIn Article + 6 Open Benchmarks Summary** | [`lnkd.in/p/dRKPGmFV`](https://lnkd.in/p/dRKPGmFV) |
| Long-Form Article | **LinkedIn Pulse:** *"Your AI Doesn't Need Gigabytes. It Needs 24 Bytes and a Telescope."* | [`linkedin.com/pulse/your-ai-doesnt-need-gigabytes-needs-24-bytes-telescope-volkan-dagli-swucf`](https://www.linkedin.com/pulse/your-ai-doesnt-need-gigabytes-needs-24-bytes-telescope-volkan-dagli-swucf) |
| Wave 3 | **1969 XOR 32s Video & Live Bilingual Browser Labs** | [`lnkd.in/p/dXDHrZX3`](https://lnkd.in/p/dXDHrZX3) |

---

## 4. Hugging Face Ecosystem & Interactive Labs

* **Interactive Hugging Face Space:** [`huggingface.co/spaces/werr-lab/fractal-neural-synthesis`](https://huggingface.co/spaces/werr-lab/fractal-neural-synthesis)
* **FNS Core 24B Model:** [`huggingface.co/werr-lab/fns-core-24b`](https://huggingface.co/werr-lab/fns-core-24b)
* **Hugging Face Daily Papers:** [`FNS v4.0 (2611.32393)`](https://huggingface.co/papers/2611.32393) · [`OED v4.0 (2609.30115)`](https://huggingface.co/papers/2609.30115) · [`WERR Map v3.0 (2609.25498)`](https://huggingface.co/papers/2609.25498)
* **WERR Lab Organization:** [`huggingface.co/werr-lab`](https://huggingface.co/werr-lab)
* **Live Browser Sandboxes:** [`XOR & Logic Gates Lab`](../demos/interactive_lab.html) · [`4-Quadrant Visualizer`](../demos/quadrant_visualizer.html) · [`Plain-Language Guide`](../docs/Halk_Icin_Kilavuz.html) · [`3D Grand Corpus (21 Works)`](../corpus.html)
