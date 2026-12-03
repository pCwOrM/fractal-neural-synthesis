import math
import os
import numpy as np
from scipy.io import wavfile

OUT_DIR = r"C:\Users\maat\.gemini\antigravity\brain\7d039952-6d33-43df-8564-525364f61dc7\scratch\xor_cellgemma"
os.makedirs(OUT_DIR, exist_ok=True)
OUT_WAV = os.path.join(OUT_DIR, "xor_53tet_48k.wav")

SR = 48000
DUR = 20.0
N = int(SR * DUR)
t = np.linspace(0.0, DUR, N, endpoint=False)

# Base frequency: D4 / Neva-centered 293.66 Hz (classical Turkish 53-TET reference!)
F0 = 293.6648
def tet53(steps):
    return F0 * (2.0 ** (steps / 53.0))

L = np.zeros(N, dtype=np.float64)
R = np.zeros(N, dtype=np.float64)

def env_win(t_arr, t0, t1, fade=0.8):
    up = np.clip((t_arr - t0) / fade, 0.0, 1.0)
    dn = np.clip((t1 - t_arr) / fade, 0.0, 1.0)
    return 0.5 - 0.5 * np.cos(np.pi * np.minimum(up, dn))

# Phase 1 (0.0 - 5.4s): 1969 Linear Wall — Tense 53-TET Dik Hicaz (0, 5, 17, 30, 36)
e_wall = env_win(t, -0.3, 5.6, 0.6)
# Phase 2 (5.2 - 20.0s): 24-Byte Living Complex Cell — Radiant 53-TET Rast / Huseyni (0, 9, 17, 31, 41, 53)
e_solve = env_win(t, 5.0, 20.4, 0.9)

def add_pad(steps, env, gain, spread=0.5):
    global L, R
    for i, st in enumerate(steps):
        f = tet53(st)
        vib = 1.0 + 0.002 * np.sin(2 * np.pi * (0.4 + i * 0.13) * t)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        sig = 0.66 * np.sin(ph) + 0.24 * np.sin(2 * ph) + 0.10 * np.sin(3 * ph)
        p = -spread + 2 * spread * i / max(1, len(steps) - 1)
        L += gain * env * sig * math.cos((p + 1) * math.pi / 4)
        R += gain * env * sig * math.sin((p + 1) * math.pi / 4)

# Tense Hicaz pad during 1969 failure (subtle dissonance pulsing)
pulse_wall = 0.72 + 0.28 * np.sin(2 * np.pi * 2.0 * t)
add_pad([-53, 0, 5, 17, 30], e_wall * pulse_wall, 0.15, 0.45)

# Lush open Rast + Huseyni (41/53 from Gunes Dili!) pad once 24B cell blooms
add_pad([-53, 0, 17, 31, 41, 53], e_solve, 0.15, 0.60)

def add_bell(t0, dur, step, amp, pan=0.0, bright=1.0):
    s0 = int(t0 * SR)
    s1 = min(N, int((t0 + dur) * SR))
    if s1 <= s0:
        return
    tt = np.arange(s1 - s0) / SR
    f = tet53(step)
    env = (1.0 - np.exp(-tt * 65.0)) * np.exp(-tt * (2.8 / max(0.35, dur)))
    sig = (0.68 * np.sin(2 * np.pi * f * tt)
           + 0.22 * bright * np.sin(2 * np.pi * f * 2.001 * tt)
           + 0.10 * bright * np.sin(2 * np.pi * f * 3.004 * tt))
    L[s0:s1] += amp * env * sig * math.cos((pan + 1) * math.pi / 4)
    R[s0:s1] += amp * env * sig * math.sin((pan + 1) * math.pi / 4)

# 1969 Linear Wall — subtle muted failed-gate ticks (Hicaz 5 & 30)
for t0, st, p in [(1.0, 5, -0.3), (2.2, 30, 0.3), (3.4, 17, -0.2), (4.4, 5, 0.2)]:
    add_bell(t0, 0.9, st, 0.14, p, bright=0.6)

# 5.2s — Breakthrough Crystalline Shimmer Sweep (Wall shatters into curved 24B cell!)
for idx, st in enumerate([0, 9, 17, 22, 31, 41, 53, 53 + 17]):
    add_bell(5.15 + idx * 0.085, 2.2, st, 0.13, -0.5 + idx * 0.14, bright=1.2)

# 4 XOR Gate Firings (Synced to exact visual timeline!)
# 7.0s: (0,0) -> 0  |  9.5s: (0,1) -> 1  |  12.0s: (1,0) -> 1  |  14.5s: (1,1) -> 0
# 16.8s: ALL 4 LOCKED (4/4 = 100%) Radiant Rast Resolution!
gate_events = [
    (7.0,  [0, 31],        -0.35),
    (9.5,  [17, 41],        0.35),
    (12.0, [31, 53],       -0.25),
    (14.5, [41, 53 + 17],   0.25),
]
for t0, chord, p in gate_events:
    for j, st in enumerate(chord):
        add_bell(t0 + j * 0.09, 2.0, st, 0.19, p * (1 if j == 0 else -0.6), bright=1.1)

# 16.8s Grand Rast Resolution Chord (4/4 = 100%, 0 Bytes Stored!)
for j, (st, p) in enumerate([(0, -0.45), (17, -0.15), (31, 0.15), (41, 0.35), (53, 0.0), (53 + 17, 0.45)]):
    add_bell(16.75 + j * 0.07, 3.2, st, 0.16, p, bright=1.15)

# Clean Stereo Multi-Tap Reverb
taps_L = [(int(0.037 * SR), 0.23), (int(0.089 * SR), 0.16), (int(0.157 * SR), 0.11)]
taps_R = [(int(0.043 * SR), 0.23), (int(0.101 * SR), 0.16), (int(0.173 * SR), 0.11)]
wL, wR = np.copy(L), np.copy(R)
for dly, g in taps_L:
    wL[dly:] += g * R[:-dly]
for dly, g in taps_R:
    wR[dly:] += g * L[:-dly]

env_io = np.clip(t / 0.45, 0, 1) * np.clip((DUR - t) / 1.1, 0, 1)
wL *= env_io
wR *= env_io

stereo = np.stack([wL, wR], axis=1)
peak = np.max(np.abs(stereo)) + 1e-9
stereo = np.tanh((stereo / peak) * 1.45) / np.tanh(1.45) * 0.90
wavfile.write(OUT_WAV, SR, (stereo * 32767.0).astype(np.int16))
print("Saved 53-TET + Gunes Dili XOR soundtrack:", OUT_WAV)
