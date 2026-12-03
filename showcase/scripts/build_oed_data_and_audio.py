import json
import math
import os
import numpy as np
from scipy.io import wavfile

SRC = r"c:\Users\maat\Documents\antigravity\wonderful-raman\paper2_v4\data\oed_v4_results.json"
OUT_DIR = r"C:\Users\maat\.gemini\antigravity\brain\7d039952-6d33-43df-8564-525364f61dc7\scratch\oed_viral"
os.makedirs(OUT_DIR, exist_ok=True)
DATA_JSON = os.path.join(OUT_DIR, "oed_data.json")
OUT_WAV = os.path.join(OUT_DIR, "oed_sound_48k.wav")

raw = json.load(open(SRC, "r", encoding="utf-8"))

# Extract real 80-epoch trajectories for Two-Moons & UCI Breast Cancer
export_data = {
    "moons": {
        "ungated": raw["exp3"]["Two-Moons Stream"]["Ungated_SGD"]["traj_mean"],
        "normclip": raw["exp3"]["Two-Moons Stream"]["NormClip_SGD"]["traj_mean"],
        "slowlr": raw["exp3"]["Two-Moons Stream"]["SlowLR_SGD"]["traj_mean"],
        "oed": raw["exp3"]["Two-Moons Stream"]["OED_Adaptive_Mgate"]["traj_mean"],
    },
    "cancer": {
        "ungated": raw["exp3"]["UCI Breast Cancer Stream"]["Ungated_SGD"]["traj_mean"],
        "normclip": raw["exp3"]["UCI Breast Cancer Stream"]["NormClip_SGD"]["traj_mean"],
        "slowlr": raw["exp3"]["UCI Breast Cancer Stream"]["SlowLR_SGD"]["traj_mean"],
        "oed": raw["exp3"]["UCI Breast Cancer Stream"]["OED_Adaptive_Mgate"]["traj_mean"],
    },
}
with open(DATA_JSON, "w", encoding="utf-8") as fp:
    json.dump(export_data, fp)
print("Exported real OED v4.0 trajectories:", DATA_JSON)

# ==============================================================================
# CINEMA FOLEY + KINETIC 53-TET SOUNDTRACK (24.0s @ 48 kHz Stereo)
# Beat 1 (0.0 - 4.4s):  Swiss Crash Test — calm pulse -> BANG! 2.0s Shock Impact!
# Beat 2 (4.4 - 11.4s): Dead Flat Trap — Gaussian frantic clicks vs. OED Cauchy Whoosh Leaps!
# Beat 3 (11.4 - 18.4s): Real 80-Epoch Shock Replay — Hydraulic Sigmoid Valve Lock + Rising Rast!
# Beat 4 (18.4 - 24.0s): 15,872 B -> 24 B Snap Compression + Grand 53-TET Rast Finale!
# ==============================================================================
SR = 48000
DUR = 24.0
N = int(SR * DUR)
t = np.linspace(0.0, DUR, N, endpoint=False)
L = np.zeros(N, dtype=np.float64)
R = np.zeros(N, dtype=np.float64)

F0 = 293.6648  # D4 53-TET reference
def tet53(st):
    return F0 * (2.0 ** (st / 53.0))

def add_sig(t0, sig_l, sig_r=None):
    if sig_r is None:
        sig_r = sig_l
    s0 = int(t0 * SR)
    s1 = min(N, s0 + len(sig_l))
    if s1 > s0:
        L[s0:s1] += sig_l[:s1 - s0]
        R[s0:s1] += sig_r[:s1 - s0]

def env_win(t_arr, t0, t1, fade=0.5):
    up = np.clip((t_arr - t0) / fade, 0.0, 1.0)
    dn = np.clip((t1 - t_arr) / fade, 0.0, 1.0)
    return 0.5 - 0.5 * np.cos(np.pi * np.minimum(up, dn))

def make_impact(dur=1.4, f_start=140.0, f_end=34.0, amp=0.55):
    tt = np.arange(int(dur * SR)) / SR
    f_t = f_end + (f_start - f_end) * np.exp(-tt * 9.0)
    ph = 2 * np.pi * np.cumsum(f_t) / SR
    sub = np.sin(ph) * np.exp(-tt * 3.2)
    # Crisp transient crack
    rng = np.random.default_rng(101)
    crack = rng.normal(0, 1, len(tt)) * np.exp(-tt * 55.0) * 0.45
    return amp * (sub + crack)

def make_chime(dur, step, amp=0.18, pan=0.0, decay=3.2):
    tt = np.arange(int(dur * SR)) / SR
    f = tet53(step)
    env = (1.0 - np.exp(-tt * 140.0)) * np.exp(-tt * decay)
    w = 0.70 * np.sin(2 * np.pi * f * tt) + 0.22 * np.sin(2 * np.pi * 2.002 * f * tt) + 0.08 * np.sin(2 * np.pi * 3.005 * f * tt)
    return amp * env * w * math.cos((pan + 1) * math.pi / 4), amp * env * w * math.sin((pan + 1) * math.pi / 4)

def make_whoosh(dur, f0_hz, f1_hz, amp=0.22, pan=0.0):
    tt = np.arange(int(dur * SR)) / SR
    u = tt / dur
    f_t = f0_hz * ((f1_hz / f0_hz) ** (u ** 0.75))
    ph = 2 * np.pi * np.cumsum(f_t) / SR
    env = np.sin(np.pi * u) ** 1.2
    w = (0.65 * np.sin(ph) + 0.35 * np.sin(2 * ph)) * env
    return amp * w * math.cos((pan + 1) * math.pi / 4), amp * w * w * 0 + amp * w * math.sin((pan + 1) * math.pi / 4)

# --- BEAT 1 (0.0 - 4.4s): Precision Lab Ticks -> 2.0s DATA SHOCK CRASH! ---
for k in range(6):
    cL, cR = make_chime(0.28, [0, 17, 31][k % 3] + 53, amp=0.13, pan=-0.2 + 0.08 * k, decay=12.0)
    add_sig(0.15 + k * 0.30, cL, cR)

# 2.0s MASSIVE SHOCK IMPACT!
imp = make_impact(1.6, 155.0, 32.0, amp=0.62)
add_sig(2.0, imp, imp)

# Falling pitch dive for SGD -73.4pp collapse (Left channel, 2.05s - 3.6s)
tt_div = np.arange(int(1.55 * SR)) / SR
f_div = 520.0 * np.exp(-tt_div * 1.45) + 65.0
ph_div = 2 * np.pi * np.cumsum(f_div) / SR
div_sig = 0.20 * np.sin(ph_div) * (1 - np.exp(-tt_div * 40)) * np.exp(-tt_div * 1.5)
add_sig(2.05, div_sig * 0.9, div_sig * 0.25)

# Steady locked emerald Rast tone for OED -0.73pp survival (Right channel, 2.1s - 4.2s)
cL, cR = make_chime(2.1, 31, amp=0.22, pan=0.45, decay=1.0)
add_sig(2.1, cL, cR)
cL2, cR2 = make_chime(2.0, 53, amp=0.16, pan=0.35, decay=1.1)
add_sig(2.25, cL2, cR2)

# --- BEAT 2 (4.4 - 11.4s): Gaussian Frantic Clicks (Left) vs. 2 Surgical OED Cauchy Leaps (Right)! ---
# Subtle dark tension drone
e_b2 = env_win(t, 4.2, 11.6, 0.5)
L += 0.09 * e_b2 * np.sin(2 * np.pi * tet53(-53) * t)
R += 0.09 * e_b2 * np.sin(2 * np.pi * (tet53(-53) + 0.6) * t)

# Frantic Gaussian jitter clicks on the left (4.8s -> 10.6s)
rng = np.random.default_rng(42)
for k in range(38):
    tk = 4.75 + k * 0.145 + rng.uniform(-0.02, 0.02)
    tick_tt = np.arange(int(0.045 * SR)) / SR
    fk = rng.uniform(420, 780)
    tk_sig = 0.075 * np.sin(2 * np.pi * fk * tick_tt) * np.exp(-tick_tt * 85.0)
    add_sig(tk, tk_sig * 0.95, tk_sig * 0.15)

# TWO SOARING SURGICAL CAUCHY LEAPS on the Right (t=6.2s and t=8.4s!)
for leap_t, step_land in [(6.15, 31), (8.35, 53)]:
    wL, wR = make_whoosh(0.65, 190.0, tet53(step_land), amp=0.24, pan=0.45)
    add_sig(leap_t, wL, wR)
    cL, cR = make_chime(2.2, step_land, amp=0.24, pan=0.35, decay=1.4)
    add_sig(leap_t + 0.58, cL, cR)
    cL2, cR2 = make_chime(2.0, step_land + 17, amp=0.15, pan=0.55, decay=1.6)
    add_sig(leap_t + 0.65, cL2, cR2)

# --- BEAT 3 (11.4 - 18.4s): Real 80-Epoch Shock Replay + Hydraulic Sigmoid Gate Lock! ---
e_b3 = env_win(t, 11.2, 18.6, 0.5)
# Smooth 53-TET Rast pulse bed
for st, p in [(0, -0.3), (17, 0.2), (31, 0.4)]:
    f = tet53(st)
    L += 0.065 * e_b3 * np.sin(2 * np.pi * f * t) * math.cos((p + 1) * math.pi / 4)
    R += 0.065 * e_b3 * np.sin(2 * np.pi * f * t) * math.sin((p + 1) * math.pi / 4)

# Shock hit inside epoch 35 (t = 14.35s): crisp pneumatic clamp + impact!
imp2 = make_impact(1.1, 130.0, 38.0, amp=0.48)
add_sig(14.35, imp2, imp2)
# Sigmoid valve lock confirmation chimes (t = 14.6s, 15.6s, 16.8s)
for tk, st, p in [(14.65, 31, 0.2), (15.55, 41, -0.2), (16.50, 53, 0.1), (17.35, 53 + 17, 0.3)]:
    cL, cR = make_chime(1.6, st, amp=0.19, pan=p, decay=2.0)
    add_sig(tk, cL, cR)

# --- BEAT 4 (18.4 - 24.0s): 15,872 B -> 24 B Kinetic Snap + Grand 53-TET Rast Finale! ---
# 18.6s Compression whoosh-snap!
wL, wR = make_whoosh(0.55, 900.0, 145.0, amp=0.22, pan=0.0)
add_sig(18.55, wL, wR)
imp3 = make_impact(0.9, 120.0, 42.0, amp=0.42)
add_sig(19.10, imp3, imp3)

# Radiant 53-TET Rast + Huseyni Finale Chord (19.15s - 24.0s)
e_fin = env_win(t, 19.05, 24.2, 0.65)
for st, g, p in [(-53, 0.16, 0.0), (0, 0.15, -0.35), (17, 0.13, 0.25), (31, 0.15, -0.15), (41, 0.11, 0.40), (53, 0.13, 0.0)]:
    f = tet53(st)
    w = 0.72 * np.sin(2 * np.pi * f * t) + 0.28 * np.sin(2 * np.pi * 2 * f * t)
    L += g * e_fin * w * math.cos((p + 1) * math.pi / 4)
    R += g * e_fin * w * math.sin((p + 1) * math.pi / 4)

for idx, (st, p) in enumerate([(31, -0.3), (41, 0.15), (53, -0.1), (53 + 17, 0.35)]):
    cL, cR = make_chime(3.2, st, amp=0.16, pan=p, decay=1.2)
    add_sig(19.20 + idx * 0.14, cL, cR)

# Crisp Studio Stereo Reverb
taps_L = [(int(0.031 * SR), 0.20), (int(0.079 * SR), 0.14), (int(0.143 * SR), 0.09)]
taps_R = [(int(0.037 * SR), 0.20), (int(0.091 * SR), 0.14), (int(0.161 * SR), 0.09)]
wL, wR = np.copy(L), np.copy(R)
for dly, g in taps_L:
    wL[dly:] += g * R[:-dly]
for dly, g in taps_R:
    wR[dly:] += g * L[:-dly]

env_io = np.clip(t / 0.15, 0, 1) * np.clip((DUR - t) / 1.1, 0, 1)
wL *= env_io
wR *= env_io

stereo = np.stack([wL, wR], axis=1)
peak = np.max(np.abs(stereo)) + 1e-9
stereo = np.tanh((stereo / peak) * 1.5) / np.tanh(1.5) * 0.92
wavfile.write(OUT_WAV, SR, (stereo * 32767.0).astype(np.int16))
print("Synthesized OED viral cinema audio:", OUT_WAV)
