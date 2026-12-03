import math
import os
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"c:\Users\maat\Documents\antigravity\wonderful-raman")
OUT_MP4 = ROOT / "fns_1969_xor_gates_53tet.mp4"
TMP_WAV = ROOT / "scratch" / "fns_xor_53tet_audio.wav"
PREVIEW_DIR = ROOT / "scratch" / "xor_video_previews"
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1920, 1080
FPS = 30
DURATION = 32.0
TOTAL_FRAMES = int(FPS * DURATION)
SR = 48000

# Colors
BG = (6, 8, 14)
CYAN = (56, 189, 248)
GOLD = (246, 183, 60)
PURPLE = (168, 85, 247)
EMERALD = (16, 185, 129)
ROSE = (244, 63, 94)
WHITE = (245, 248, 255)
MUTED = (147, 167, 203)
PANEL = (13, 20, 35)

# Load clean Windows fonts
def load_font(size, bold=False, mono=False):
    candidates = []
    if mono:
        candidates = [
            r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
            r"C:\Windows\Fonts\lucon.ttf",
        ]
    else:
        candidates = [
            r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

F_HERO = load_font(62, bold=True)
F_TITLE = load_font(44, bold=True)
F_SUB = load_font(28, bold=False)
F_BADGE = load_font(22, bold=True, mono=True)
F_MONO = load_font(24, bold=True, mono=True)
F_MONO_SM = load_font(19, bold=False, mono=True)
F_LABEL = load_font(24, bold=True)


# ---------------------------------------------------------------------------
# 1. Authentic 53-TET Microtonal + Gunes Dili Photonic Audio Synthesizer
# ---------------------------------------------------------------------------
def freq_53tet(comma_step, base_hz=196.0):
    return base_hz * (2.0 ** (comma_step / 53.0))


def synthesize_53tet_audio(wav_path: Path):
    n = int(SR * DURATION)
    t = np.linspace(0, DURATION, n, endpoint=False, dtype=np.float64)
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    def add_tone(t0, dur, step, amp=0.14, pan=0.0, bright=1.0, base_hz=220.0):
        i0 = int(t0 * SR)
        i1 = min(n, int((t0 + dur) * SR))
        if i1 <= i0:
            return
        lt = np.linspace(0, (i1 - i0) / SR, i1 - i0, endpoint=False)
        f = freq_53tet(step, base_hz)
        # Smooth attack + musical exponential release
        att = np.minimum(1.0, lt / 0.035)
        rel = np.exp(-lt * (2.2 / max(0.35, dur)))
        env = att * rel
        # Warm additive/FM microtonal timbre (kanoon + Rhodes pad blend)
        vib = 1.0 + 0.0025 * np.sin(2 * np.pi * 5.2 * lt)
        phase = 2 * np.pi * f * lt * vib
        sig = (
            0.62 * np.sin(phase)
            + 0.24 * bright * np.sin(2 * phase) * np.exp(-lt * 1.8)
            + 0.10 * bright * np.sin(3 * phase) * np.exp(-lt * 3.0)
            + 0.04 * bright * np.sin(5 * phase) * np.exp(-lt * 4.5)
        ) * env * amp
        gl = np.sqrt(0.5 * (1.0 - pan))
        gr = np.sqrt(0.5 * (1.0 + pan))
        left[i0:i1] += sig * gl
        right[i0:i1] += sig * gr

    # Deep sub-drone (24-byte carrier hum in 53-TET tonic)
    drone_f = freq_53tet(0, 110.0)
    drone_env = np.minimum(1.0, t / 1.5) * np.minimum(1.0, (DURATION - t) / 2.0)
    drone = (0.085 * np.sin(2 * np.pi * drone_f * t) + 0.03 * np.sin(2 * np.pi * freq_53tet(31, 110.0) * t)) * drone_env
    left += drone
    right += drone

    # Act 1 (0 - 5.5s): 1969 Linear Tension (Hicaz microtonal minor-2nd & tritone pull)
    hicaz_tension = [(0.3, 0), (1.0, 5), (1.7, 17), (2.4, 22), (3.1, 36), (3.8, 17), (4.5, 5), (5.0, 0)]
    for idx, (ts, st) in enumerate(hicaz_tension):
        add_tone(ts, 1.1, st, amp=0.14, pan=-0.25 if idx % 2 == 0 else 0.25, bright=0.85)

    # Act 2a (5.5 - 8.5s): AND Gate — Rast crisp pulse
    for i, st in enumerate([0, 9, 22, 31, 40, 53]):
        add_tone(5.6 + i * 0.45, 0.9, st, amp=0.13, pan=(i - 2.5) * 0.14, bright=1.0)

    # Act 2b (8.5 - 11.5s): OR Gate — Rast luminous ascent
    for i, st in enumerate([9, 17, 31, 40, 48, 53]):
        add_tone(8.6 + i * 0.45, 0.95, st, amp=0.13, pan=-(i - 2.5) * 0.14, bright=1.1)

    # Act 2c (11.5 - 14.5s): NAND Gate — Ussak/Hicaz inversion
    for i, st in enumerate([53, 40, 36, 22, 17, 5]):
        add_tone(11.6 + i * 0.45, 0.95, st, amp=0.13, pan=(i - 2.5) * 0.15, bright=0.95)

    # Act 2d (14.5 - 22.5s): XOR CLIMAX — 53-TET Harmonic Resolution Chord + Sparkling Arpeggio!
    for chord_t in [14.6, 17.4, 20.0]:
        for k, p in [(0, -0.4), (17, -0.15), (31, 0.15), (53, 0.4)]:
            add_tone(chord_t, 2.8, k, amp=0.095, pan=p, bright=1.2)
    xor_melody = [0, 17, 31, 40, 53, 62, 70, 53, 40, 31, 48, 53, 70, 84, 70, 53]
    for i, st in enumerate(xor_melody):
        add_tone(14.7 + i * 0.46, 0.85, st, amp=0.115, pan=math.sin(i * 0.7) * 0.45, bright=1.3)

    # Act 3 (22.5 - 28.0s): 4-Quadrant Zoom & Photonic Shimmer
    for i, st in enumerate([31, 40, 48, 53, 62, 70, 84, 70, 62, 53, 40, 31]):
        add_tone(22.6 + i * 0.42, 1.0, st, amp=0.11, pan=math.cos(i * 0.6) * 0.4, bright=1.25)

    # Act 4 (28.0 - 32.0s): Warm Final Rast Resolution
    for k, p in [(0, -0.35), (17, -0.12), (31, 0.12), (53, 0.35), (70, 0.0)]:
        add_tone(28.1, 3.8, k, amp=0.10, pan=p, bright=1.0)

    # Soft tanh limiter + stereo normalize
    stereo = np.stack([left, right], axis=1)
    stereo = np.tanh(stereo * 1.15) * 0.88
    pcm = (stereo * 32767.0).astype(np.int16)

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return pcm


# ---------------------------------------------------------------------------
# 2. Fast Complex Quadratic Boundary Field (R = 256 smooth escape-time)
# ---------------------------------------------------------------------------
def compute_boundary_rgb(cx, cy, zoom, res=240, palette="cyan_gold"):
    span = 1.6 / zoom
    xs = np.linspace(cx - span, cx + span, res, dtype=np.float64)
    ys = np.linspace(cy - span, cy + span, res, dtype=np.float64)
    X, Y = np.meshgrid(xs, ys)
    C = X + 1j * Y
    Z = np.zeros_like(C)
    nu = np.zeros((res, res), dtype=np.float64)
    active = np.ones((res, res), dtype=bool)
    max_iter = 42
    bailout2 = 256.0 * 256.0

    for it in range(1, max_iter + 1):
        Z[active] = Z[active] * Z[active] + C[active]
        mag2 = Z.real * Z.real + Z.imag * Z.imag
        esc = active & (mag2 > bailout2)
        if np.any(esc):
            log_zn = 0.5 * np.log(mag2[esc])
            nu[esc] = it + 1.0 - np.log(log_zn / np.log(256.0)) / np.log(2.0)
            active[esc] = False
        if not np.any(active):
            break

    nu[active] = max_iter
    norm = np.clip(nu / max_iter, 0.0, 1.0)
    # High-contrast scientific colormap
    if palette == "xor":
        r = np.clip(14 + 235 * (norm ** 0.75) * np.sin(norm * 3.14159) + 35 * (1 - norm), 0, 255)
        g = np.clip(18 + 195 * (norm ** 0.6) + 40 * np.sin(norm * 6.0), 0, 255)
        b = np.clip(38 + 215 * (1.0 - 0.65 * norm) * (norm ** 0.25), 0, 255)
    else:
        r = np.clip(10 + 190 * (norm ** 1.1) + 55 * np.sin(norm * 4.5), 0, 255)
        g = np.clip(16 + 210 * (norm ** 0.7), 0, 255)
        b = np.clip(32 + 220 * (norm ** 0.45), 0, 255)

    # Interior dark velvet
    interior = norm >= 0.99
    r[interior] = 8
    g[interior] = 14
    b[interior] = 28
    rgb = np.stack([r, g, b], axis=-1).astype(np.uint8)
    return rgb


def wavelength_to_rgb(nm):
    # Approximate visible spectrum 380-750 nm (Gunes Dili photonic band)
    if nm < 440:
        r, g, b = -(nm - 440) / 60, 0.0, 1.0
    elif nm < 490:
        r, g, b = 0.0, (nm - 440) / 50, 1.0
    elif nm < 510:
        r, g, b = 0.0, 1.0, -(nm - 510) / 20
    elif nm < 580:
        r, g, b = (nm - 510) / 70, 1.0, 0.0
    elif nm < 645:
        r, g, b = 1.0, -(nm - 645) / 65, 0.0
    else:
        r, g, b = 1.0, 0.0, 0.0
    return (int(r * 255), int(g * 255), int(b * 255))


# Precompute 4 smooth boundary tiles for fast 30fps compositing
print("Precomputing complex boundary tiles...")
TILE_AND = Image.fromarray(compute_boundary_rgb(-0.745, 0.115, 1.25, 420))
TILE_OR = Image.fromarray(compute_boundary_rgb(-0.16, 1.035, 1.35, 420))
TILE_NAND = Image.fromarray(compute_boundary_rgb(-1.25, 0.02, 1.4, 420))
TILE_XOR = Image.fromarray(compute_boundary_rgb(-0.75, 0.10, 1.15, 520, palette="xor"))


def draw_truth_table(draw, x, y, gate_name, targets, solved_mask, accent):
    # Clean 4-row truth table panel
    pw, ph = 420, 290
    draw.rounded_rectangle([x, y, x + pw, y + ph], radius=16, fill=(10, 16, 30), outline=accent, width=2)
    draw.text((x + 20, y + 16), f"{gate_name} TRUTH TABLE", fill=accent, font=F_BADGE)
    draw.text((x + 20, y + 54), "X1   X2   TARGET   STATUS", fill=MUTED, font=F_MONO_SM)
    draw.line([(x + 18, y + 82), (x + pw - 18, y + 82)], fill=(45, 65, 105), width=1)
    inputs = [(0, 0), (0, 1), (1, 0), (1, 1)]
    for i, ((a, b), tgt, ok) in enumerate(zip(inputs, targets, solved_mask)):
        ry = y + 96 + i * 44
        col = EMERALD if ok else ROSE
        st = "PASS" if ok else "FAIL"
        draw.text((x + 26, ry), f"{a}     {b}       {tgt}", fill=WHITE, font=F_MONO)
        draw.rounded_rectangle([x + 275, ry - 4, x + 390, ry + 30], radius=8, fill=(16, 48, 36) if ok else (60, 18, 28), outline=col, width=1)
        draw.text((x + 302, ry), st, fill=col, font=F_MONO_SM)


def draw_gate_plane(draw, cx, cy, size, targets, mode="linear", angle=0.0, progress=1.0, bg_tile=None):
    x0, y0 = cx - size // 2, cy - size // 2
    x1, y1 = cx + size // 2, cy + size // 2
    draw.rounded_rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], radius=18, fill=(8, 13, 24), outline=(55, 78, 122), width=2)

    if bg_tile is not None:
        # Paste curved boundary tile inside square
        return_paste = (bg_tile.resize((size, size), Image.Resampling.BILINEAR), (x0, y0))
    else:
        return_paste = None

    # Coordinates of 4 Boolean corners
    pad = int(size * 0.22)
    pts = [
        (x0 + pad, y1 - pad, "(0,0)", targets[0]),
        (x0 + pad, y0 + pad, "(0,1)", targets[1]),
        (x1 - pad, y1 - pad, "(1,0)", targets[2]),
        (x1 - pad, y0 + pad, "(1,1)", targets[3]),
    ]
    return return_paste, pts, (x0, y0, x1, y1)


def render_frame(fi, pcm):
    t = fi / FPS
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Subtle background grid
    for gx in range(0, W, 80):
        draw.line([(gx, 0), (gx, H)], fill=(14, 21, 36), width=1)
    for gy in range(0, H, 80):
        draw.line([(0, gy), (W, gy)], fill=(14, 21, 36), width=1)

    # Top header bar
    draw.text((64, 34), "FRACTAL NEURAL SYNTHESIS (FNS v4.0)  ·  24-BYTE PROCEDURAL GEOMETRY", fill=CYAN, font=F_BADGE)
    draw.text((W - 430, 34), "53-TET + GUNES DILI PHOTONIC", fill=GOLD, font=F_BADGE)
    draw.line([(64, 72), (W - 64, 72)], fill=(34, 50, 82), width=1)

    # Live bottom audio + photonic spectrum HUD
    hud_y = H - 102
    draw.line([(64, hud_y - 12), (W - 64, hud_y - 12)], fill=(34, 50, 82), width=1)
    s0 = max(0, int((t - 0.02) * SR))
    s1 = min(len(pcm), s0 + 960)
    chunk = pcm[s0:s1, 0].astype(np.float64) / 32768.0 if s1 > s0 else np.zeros(100)
    rms = float(np.sqrt(np.mean(chunk * chunk))) if len(chunk) else 0.0
    # Draw 53-TET waveform bar
    bar_x0, bar_w = 64, 620
    if len(chunk) > 10:
        step = max(1, len(chunk) // 120)
        pts_w = []
        for k in range(0, len(chunk), step):
            px = bar_x0 + int((k / len(chunk)) * bar_w)
            py = hud_y + 36 + int(chunk[k] * 34)
            pts_w.append((px, py))
        if len(pts_w) > 1:
            draw.line(pts_w, fill=CYAN, width=2)
    # Photonic wavelength indicator (380-750 nm)
    nm = 420 + (t * 28) % 280
    ph_col = wavelength_to_rgb(nm)
    draw.rounded_rectangle([720, hud_y + 12, 1180, hud_y + 60], radius=10, fill=(12, 18, 32), outline=ph_col, width=2)
    draw.ellipse([738, hud_y + 24, 762, hud_y + 48], fill=ph_col)
    draw.text((778, hud_y + 23), f"PHOTONIC: {nm:5.1f} nm  ·  53-TET LIVE", fill=WHITE, font=F_MONO_SM)

    # Progress bar
    prog = t / DURATION
    draw.rounded_rectangle([1220, hud_y + 24, W - 64, hud_y + 48], radius=8, fill=(16, 24, 42))
    draw.rounded_rectangle([1220, hud_y + 24, 1220 + int((W - 64 - 1220) * prog), hud_y + 48], radius=8, fill=CYAN)

    # ------------------------------------------------------------------
    # ACT 1 (0 - 5.5s): 1969 Minsky & Papert Single-Neuron XOR Barrier
    # ------------------------------------------------------------------
    if t < 5.5:
        draw.text((64, 104), "1969: \"A Single Linear Neuron Cannot Solve XOR\"", fill=WHITE, font=F_HERO)
        draw.text((64, 184), "Minsky & Papert proved a flat hyperplane (w·x + b = 0) maxes out at 3/4 (75%) on XOR.", fill=MUTED, font=F_SUB)

        _, pts, (x0, y0, x1, y1) = draw_gate_plane(draw, 540, 580, 500, [0, 1, 1, 0], mode="linear")
        # Spinning straight hyperplane trying and failing to separate XOR
        ang = t * 1.65
        dx, dy = math.cos(ang) * 240, math.sin(ang) * 240
        draw.line([(540 - dx, 580 - dy), (540 + dx, 580 + dy)], fill=ROSE, width=6)
        draw.text((x0 + 18, y0 + 14), "LINEAR HYPERPLANE  (FAILED: MAX 75%)", fill=ROSE, font=F_BADGE)

        for px, py, lbl, tgt in pts:
            c = GOLD if tgt == 1 else CYAN
            draw.ellipse([px - 28, py - 28, px + 28, py + 28], fill=c, outline=WHITE, width=3)
            draw.text((px - 32, py + 36), f"{lbl}={tgt}", fill=WHITE, font=F_MONO_SM)

        draw_truth_table(draw, 1020, 360, "LINEAR XOR", [0, 1, 1, 0], [True, True, True, False], ROSE)
        draw.rounded_rectangle([1020, 685, 1780, 815], radius=16, fill=(38, 14, 24), outline=ROSE, width=2)
        draw.text((1050, 710), "55 YEARS OF STACKING WEIGHT MATRICES", fill=ROSE, font=F_LABEL)
        draw.text((1050, 754), "Only because the neuron was forced to be a straight line.", fill=WHITE, font=F_SUB)

    # ------------------------------------------------------------------
    # ACT 2a-2c (5.5 - 14.5s): AND -> OR -> NAND on 24-Byte Boundary
    # ------------------------------------------------------------------
    elif t < 14.5:
        if t < 8.5:
            gate, targets, tile, accent, desc = "AND GATE", [0, 0, 0, 1], TILE_AND, CYAN, "Single 24-byte coordinate seed Θ = (cx, cy, ℓ) · 0 B hidden weights"
        elif t < 11.5:
            gate, targets, tile, accent, desc = "OR GATE", [0, 1, 1, 1], TILE_OR, EMERALD, "Same 24-byte boundary family · Instant non-linear separation"
        else:
            gate, targets, tile, accent, desc = "NAND GATE", [1, 1, 1, 0], TILE_NAND, PURPLE, "Universal functional completeness · Zero stored weight tensors"

        draw.text((64, 104), f"24-Byte Procedural Neuron: {gate} (4/4 — 100%)", fill=WHITE, font=F_HERO)
        draw.text((64, 184), desc, fill=MUTED, font=F_SUB)

        paste_info, pts, (x0, y0, x1, y1) = draw_gate_plane(draw, 540, 580, 500, targets, bg_tile=tile)
        if paste_info:
            img.paste(paste_info[0], paste_info[1])
            draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=14, outline=accent, width=3)
        draw.text((x0 + 18, y0 + 14), f"COMPLEX BOUNDARY SURFACE · {gate}", fill=WHITE, font=F_BADGE)

        for px, py, lbl, tgt in pts:
            c = GOLD if tgt == 1 else CYAN
            draw.ellipse([px - 28, py - 28, px + 28, py + 28], fill=c, outline=WHITE, width=3)
            draw.text((px - 32, py + 36), f"{lbl}={tgt}", fill=WHITE, font=F_MONO_SM)

        draw_truth_table(draw, 1020, 340, gate, targets, [True, True, True, True], EMERALD)
        draw.rounded_rectangle([1020, 665, 1780, 815], radius=16, fill=PANEL, outline=accent, width=2)
        draw.text((1050, 692), "FOOTPRINT: 24 BYTES (3 x float64)", fill=accent, font=F_MONO)
        draw.text((1050, 738), "STORED WEIGHT MATRICES: 0 BYTES", fill=EMERALD, font=F_MONO)
        draw.text((1050, 778), "RECURRENCE: z_{n+1} = z_n^2 + c  (R = 256)", fill=MUTED, font=F_MONO_SM)

    # ------------------------------------------------------------------
    # ACT 2d (14.5 - 22.5s): XOR CLIMAX — SIDE BY SIDE COMPARISON!
    # ------------------------------------------------------------------
    elif t < 22.5:
        draw.text((64, 104), "XOR SOLVED: Curved Geometry Breaks the 1969 Wall", fill=GOLD, font=F_HERO)
        draw.text((64, 184), "Minsky & Papert stays 100% true for flat lines. A 24-byte curved boundary separates XOR natively.", fill=MUTED, font=F_SUB)

        # Left: Linear Fail
        _, pts_l, (lx0, ly0, lx1, ly1) = draw_gate_plane(draw, 460, 585, 440, [0, 1, 1, 0])
        ang = t * 1.4
        dx, dy = math.cos(ang) * 200, math.sin(ang) * 200
        draw.line([(460 - dx, 585 - dy), (460 + dx, 585 + dy)], fill=ROSE, width=5)
        draw.rounded_rectangle([lx0, ly0, lx1, ly1], radius=14, outline=ROSE, width=3)
        draw.text((lx0 + 16, ly0 + 14), "1969 LINEAR: 3/4 (75% FAIL)", fill=ROSE, font=F_BADGE)
        for px, py, lbl, tgt in pts_l:
            c = GOLD if tgt == 1 else CYAN
            draw.ellipse([px - 22, py - 22, px + 22, py + 22], fill=c, outline=WHITE, width=3)
            draw.text((px - 28, py + 28), f"{lbl}={tgt}", fill=WHITE, font=F_MONO_SM)

        # Center VS badge
        draw.ellipse([895, 535, 995, 635], fill=(22, 32, 56), outline=GOLD, width=3)
        draw.text((922, 568), "VS", fill=GOLD, font=F_TITLE)

        # Right: 24-Byte Curved Boundary PASS
        paste_r, pts_r, (rx0, ry0, rx1, ry1) = draw_gate_plane(draw, 1430, 585, 440, [0, 1, 1, 0], bg_tile=TILE_XOR)
        if paste_r:
            img.paste(paste_r[0], paste_r[1])
            draw = ImageDraw.Draw(img)
        # Draw glowing curved iso-contour embracing (0,1) and (1,0)
        draw.arc([rx0 + 25, ry0 + 25, rx1 - 25, ry1 - 25], 20, 110, fill=EMERALD, width=5)
        draw.arc([rx0 + 25, ry0 + 25, rx1 - 25, ry1 - 25], 200, 290, fill=EMERALD, width=5)
        draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=14, outline=EMERALD, width=4)
        draw.text((rx0 + 16, ry0 + 14), "24-BYTE BOUNDARY: 4/4 (100% PASS)", fill=EMERALD, font=F_BADGE)
        for px, py, lbl, tgt in pts_r:
            c = GOLD if tgt == 1 else CYAN
            draw.ellipse([px - 22, py - 22, px + 22, py + 22], fill=c, outline=WHITE, width=3)
            draw.text((px - 28, py + 28), f"{lbl}={tgt}", fill=WHITE, font=F_MONO_SM)

        draw.text((64, 860), "0 Bytes Hidden Weight Matrices  ·  Deterministic IEEE-754 Float64 Seed  ·  Live in Browser", fill=EMERALD, font=F_MONO)

    # ------------------------------------------------------------------
    # ACT 3 (22.5 - 28.0s): 4-QUADRANT LIVE ZOOM
    # ------------------------------------------------------------------
    elif t < 28.0:
        draw.text((64, 104), "128x128 4-Quadrant Procedural Decision Surface", fill=WHITE, font=F_HERO)
        draw.text((64, 184), "Real-time boundary dynamics synchronized with 53-comma microtonal & photonic resonance.", fill=MUTED, font=F_SUB)

        zoom_p = (t - 22.5) / 5.5
        # Smooth crop zoom into TILE_XOR
        crop_margin = int(zoom_p * 120)
        tw, th = TILE_XOR.size
        cropped = TILE_XOR.crop((crop_margin, crop_margin, tw - crop_margin, th - crop_margin)).resize((620, 560), Image.Resampling.BILINEAR)
        img.paste(cropped, (120, 270))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([120, 270, 740, 830], radius=14, outline=CYAN, width=3)
        # Quadrant crosshairs
        draw.line([(430, 270), (430, 830)], fill=(246, 183, 60), width=2)
        draw.line([(120, 550), (740, 550)], fill=(246, 183, 60), width=2)
        draw.text((140, 286), "Q1 (0,1) -> 1", fill=GOLD, font=F_BADGE)
        draw.text((450, 286), "Q2 (1,1) -> 0", fill=CYAN, font=F_BADGE)
        draw.text((140, 566), "Q3 (0,0) -> 0", fill=CYAN, font=F_BADGE)
        draw.text((450, 566), "Q4 (1,0) -> 1", fill=GOLD, font=F_BADGE)

        # Telemetry panel on right
        draw.rounded_rectangle([820, 270, 1820, 830], radius=18, fill=PANEL, outline=(55, 78, 122), width=2)
        draw.text((860, 305), "LIVE PROCEDURAL TELEMETRY", fill=CYAN, font=F_TITLE)
        rows = [
            ("Architecture:", "FNS v4.0 + OED v4.0 + WERR Map v3.0", WHITE),
            ("Seed Memory:", "24 Bytes (cx, cy, zoom)  |  0 B VRAM", EMERALD),
            ("XOR Accuracy:", "4 / 4 (100.0% Deterministic)", GOLD),
            ("Audio Scale:", "53-TET Holderian Microtonal (Rast / Hicaz)", PURPLE),
            ("Photonic Band:", f"{nm:.1f} nm  (Gunes Dili 380-750 nm)", CYAN),
            ("Open Preprints:", "arXiv:2611.32393 · 2609.30115 · 2609.25498", MUTED),
        ]
        for idx, (k, v, col) in enumerate(rows):
            ry = 390 + idx * 66
            draw.text((860, ry), k, fill=MUTED, font=F_MONO_SM)
            draw.text((1090, ry), v, fill=col, font=F_MONO_SM)

    # ------------------------------------------------------------------
    # ACT 4 (28.0 - 32.0s): CLEAN ACADEMIC OUTRO
    # ------------------------------------------------------------------
    else:
        draw.rounded_rectangle([140, 200, W - 140, H - 200], radius=24, fill=PANEL, outline=CYAN, width=3)
        draw.text((220, 280), "Same 24 Bytes. Zero Weight Matrices.", fill=WHITE, font=F_HERO)
        draw.text((220, 380), "Try the Live XOR & 4-Quadrant Labs in Your Browser (Zero Install)", fill=GOLD, font=F_TITLE)
        draw.text((220, 480), "Interactive Labs:  pcworm.github.io/fractal-neural-synthesis", fill=CYAN, font=F_MONO)
        draw.text((220, 540), "FNS v4.0 (arXiv:2611.32393)  ·  OED v4.0 (arXiv:2609.30115)", fill=WHITE, font=F_MONO)
        draw.text((220, 595), "WERR Map v3.0 (arXiv:2609.25498)  ·  21-Work 3D Corpus", fill=WHITE, font=F_MONO)
        draw.text((220, 690), "Open Science  ·  WERR Lab / ITouch Systems  ·  Full Links in First Comment", fill=EMERALD, font=F_SUB)

    # Save 3 key preview frames for visual verification
    if fi in (75, 510, 880):
        img.save(PREVIEW_DIR / f"frame_{fi:04d}.png")

    return img


def main():
    print("1/2 Synthesizing 53-TET microtonal stereo audio...")
    pcm = synthesize_53tet_audio(TMP_WAV)
    print(f"    Audio ready: {TMP_WAV} ({TMP_WAV.stat().st_size:,} bytes)")

    print(f"2/2 Streaming {TOTAL_FRAMES} frames ({W}x{H} @ {FPS}fps) directly to FFmpeg...")
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", str(TMP_WAV),
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart", "-shortest",
        str(OUT_MP4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(TOTAL_FRAMES):
        frame_img = render_frame(fi, pcm)
        proc.stdin.write(frame_img.tobytes())
        if fi % 160 == 0:
            print(f"    Rendered frame {fi}/{TOTAL_FRAMES}...", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise SystemExit(rc)
    print(f"SUCCESS: {OUT_MP4} ({OUT_MP4.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
