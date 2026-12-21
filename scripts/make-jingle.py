"""Tạo nhạc nền Noel: Jingle Bells phối lại (giai điệu cổ, đã hết bản quyền).

Chạy: python3 scripts/make-jingle.py
Ra file: public/music/jingle-bells.mp3 (cần numpy và ffmpeg)

Bản phối do máy tự tổng hợp từng nốt nên không vướng bản quyền bản thu âm:
chuông xe tuần lộc (sleigh bells), chuông glockenspiel đánh giai điệu, piano
đệm kiểu "bùm-chát", bass và trống nhẹ. Đổi BPM để nhanh/chậm hơn.
"""

import os
import subprocess
import wave

import numpy as np

SR = 44100
BPM = 124
SEED = 3
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "music")

beat = 60 / BPM
rng = np.random.default_rng(SEED)

NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def freq(name: str) -> float:
    n, o = name[:-1], int(name[-1])
    return 440 * 2 ** ((NOTE[n] + 12 * (o + 1) - 69) / 12)


# Điệp khúc Jingle Bells (giọng Đô trưởng): (nốt, số phách)
A = [("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("E5", 1), ("E5", 2),
     ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5), ("E5", 4)]
B1 = [("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5), ("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5),
      ("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1), ("D5", 2), ("G5", 2)]
B2 = [("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5), ("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5),
      ("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1), ("C5", 4)]
MELODY = A + B1 + A + B2
# Hợp âm mỗi ô nhịp (4 phách)
CHORDS = ["C", "C", "C", "C", "F", "C", "D7", "G7", "C", "C", "C", "C", "F", "C", "G7", "C"]
CHORD_NOTES = {
    "C": ["C4", "E4", "G4"], "F": ["F3", "A3", "C4"], "G7": ["G3", "B3", "F4"], "D7": ["D4", "F#4", "C4"],
}
BASS = {"C": ("C2", "G2"), "F": ("F2", "C3"), "G7": ("G2", "D3"), "D7": ("D2", "A2")}

INTRO_BARS = 2
REPEATS = 2
bars = INTRO_BARS + 16 * REPEATS + 1
n_total = int(SR * beat * 4 * bars) + SR * 2
L = np.zeros(n_total)
R = np.zeros(n_total)


def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    sig = sig[: max(0, n_total - i)] * gain
    L[i: i + len(sig)] += sig * (1 - pan) ** 0.5
    R[i: i + len(sig)] += sig * (1 + pan) ** 0.5


def env(n, attack=0.004, decay=0.4):
    t = np.arange(n) / SR
    a = np.minimum(1, t / attack)
    return a * np.exp(-t / decay)


def glock(f, dur=1.2):
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.12)
    s += 0.18 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.05)
    return s * env(n, 0.002, 0.45)


def piano(f, dur=0.35):
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.4 for k in range(1, 6))
    return s * env(n, 0.003, 0.18)


def bass(f, dur):
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return s * env(n, 0.005, 0.35)


def sleigh(dur=0.12, bright=1.0):
    n = int(SR * dur)
    noise = rng.standard_normal(n)
    # lọc thông cao đơn giản: lấy hiệu hai mẫu liên tiếp, lặp 2 lần
    hp = np.diff(np.diff(noise, prepend=0), prepend=0)
    t = np.arange(n) / SR
    jingle = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (5200, 6300, 7400, 8800))
    return (hp * 0.25 + jingle * 0.15 * bright) * env(n, 0.002, 0.04)


def kick():
    n = int(SR * 0.3)
    t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.12)


def clap():
    n = int(SR * 0.18)
    s = rng.standard_normal(n)
    s = np.diff(s, prepend=0)
    return s * env(n, 0.001, 0.05)


t = 0.0
bar = beat * 4
# Dạo đầu: chuông xe tuần lộc và chuông ngân
for b in range(INTRO_BARS):
    for k in range(8):
        add(sleigh(bright=1.2), t + b * bar + k * beat / 2, 0.5 if k % 2 == 0 else 0.3, pan=0.3)
for k, nn in enumerate(["G5", "E5", "C5", "G4"]):
    add(glock(freq(nn)), t + bar + k * beat, 0.25, pan=-0.2)
t += INTRO_BARS * bar

for rep in range(REPEATS):
    # giai điệu
    mt = t
    for nn, d in MELODY:
        add(glock(freq(nn)), mt, 0.38, pan=-0.15)
        add(piano(freq(nn) / 2, 0.3), mt, 0.12)
        mt += d * beat
    for i, ch in enumerate(CHORDS):
        b0 = t + i * bar
        r, fifth = BASS[ch]
        add(bass(freq(r), beat * 1.8), b0, 0.5)
        add(bass(freq(fifth), beat * 1.8), b0 + 2 * beat, 0.45)
        for k in (1, 3):  # đệm "chát" ở phách 2 và 4
            for nn in CHORD_NOTES[ch]:
                add(piano(freq(nn)), b0 + k * beat, 0.11, pan=0.2)
        for k in range(4):
            add(kick(), b0 + k * beat, 0.55 if k in (0, 2) else 0.0)
            if k in (1, 3):
                add(clap(), b0 + k * beat, 0.18 if rep else 0.1)
        for k in range(8):
            add(sleigh(), b0 + k * beat / 2, 0.38 if k % 2 else 0.22, pan=0.35)
    t += 16 * bar

# kết: hợp âm Đô ngân dài
for nn in ["C4", "E4", "G4", "C5"]:
    add(glock(freq(nn), 2.5), t, 0.22)
add(bass(freq("C2"), 2.0), t, 0.5)

mix = np.stack([L, R], axis=1)
mix = mix[: int((t + 2.5) * SR)]
mix /= np.abs(mix).max() / 0.89

os.makedirs(OUT, exist_ok=True)
wav = os.path.join(OUT, "jingle-bells.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
mp3 = wav[:-4] + ".mp3"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-b:a", "192k", mp3], check=True)
os.remove(wav)
print("Đã tạo", mp3, f"({len(mix) / SR:.1f} giây)")
