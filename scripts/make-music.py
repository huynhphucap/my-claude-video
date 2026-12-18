"""Tạo nhạc nền sôi động (tự soạn, không bản quyền) cho video.

Chạy: python3 scripts/make-music.py
Ra file: public/music/soi-dong.wav (rồi đổi sang mp3 bằng ffmpeg nếu có)

Nhịp 124 BPM, vòng hợp âm Am - F - C - G, gồm trống, bass, hợp âm
và giai điệu. Có thể đổi BPM, SEED hoặc vòng hợp âm để ra bài khác.
"""

import os
import subprocess
import wave

import numpy as np

SR = 44100
BPM = 124
BARS = 24
SEED = 7
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "music")

rng = np.random.default_rng(SEED)
beat = 60 / BPM
bar = beat * 4
n_total = int(SR * bar * BARS) + SR
mix_l = np.zeros(n_total)
mix_r = np.zeros(n_total)
duck = np.ones(n_total)  # nén theo trống kick cho cảm giác "nhún"


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def t_of(n):
    return np.arange(n) / SR


def add(sig, start_s, gain=1.0, pan=0.0):
    i = int(start_s * SR)
    sig = sig[: max(0, n_total - i)]
    mix_l[i : i + len(sig)] += sig * gain * (1 - max(0, pan))
    mix_r[i : i + len(sig)] += sig * gain * (1 + min(0, pan))


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def env(n, attack=0.005, decay=0.3):
    t = t_of(n)
    e = np.minimum(1, t / attack) * np.exp(-t / decay)
    return e


def saw(f, n, detune=(0.0,)):
    t = t_of(n)
    out = np.zeros(n)
    for d in detune:
        ff = f * (1 + d)
        out += 2 * ((t * ff + rng.random()) % 1) - 1
    return out / len(detune)


def kick():
    n = int(0.35 * SR)
    t = t_of(n)
    f = 45 + 90 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) + 0.3 * np.sin(ph) * np.exp(-t * 40)


def clap():
    n = int(0.25 * SR)
    noise = rng.uniform(-1, 1, n)
    noise = noise - lowpass(noise, 1200)
    t = t_of(n)
    e = np.exp(-t * 18)
    for k in (0.0, 0.012, 0.024):
        e += 0.6 * np.exp(-np.maximum(0, t - k) * 120) * (t >= k)
    return noise * e * 0.6


def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR)
    noise = rng.uniform(-1, 1, n)
    noise = noise - lowpass(noise, 7000)
    return noise * np.exp(-t_of(n) * (14 if open_ else 70))


# Vòng hợp âm Am - F - C - G (nốt gốc và hợp âm, số MIDI)
PROG = [
    (45, [57, 60, 64]),  # Am
    (41, [57, 60, 65]),  # F
    (48, [55, 60, 64]),  # C
    (43, [55, 59, 62]),  # G
]
# Giai điệu 8 nốt móc đơn mỗi ô nhịp (độ cao tương đối trong hợp âm)
MELODY = [
    [0, 2, 1, 2, 0, 2, 3, 2],
    [0, 2, 1, 2, 3, 2, 1, 0],
]

K, C, H, HO = kick(), clap(), hat(), hat(True)

for b in range(BARS):
    bt = b * bar
    root, chord = PROG[b % 4]
    intro = b < 2
    breakdown = 12 <= b < 14
    full = b >= 4 and not breakdown

    # Trống
    for q in range(4):
        st = bt + q * beat
        if not intro and not breakdown:
            add(K, st, 0.9)
            i = int(st * SR)
            dn = int(0.25 * SR)
            d = 1 - 0.55 * np.exp(-t_of(dn) * 14)
            duck[i : i + dn] = np.minimum(duck[i : i + dn], d[: len(duck[i : i + dn])])
        if q in (1, 3) and (b >= 2) and not breakdown:
            add(C, st, 0.5)
        add(HO if (q % 2 == 1 and full) else H, st + beat / 2, 0.22, pan=0.3)
        if full:
            add(H, st + beat / 4, 0.1, pan=-0.3)
            add(H, st + 3 * beat / 4, 0.1, pan=-0.3)

    # Bass: nốt móc đơn rơi vào phách nghịch
    if not intro:
        for e in range(8):
            if e % 2 == 1 or full:
                n = int(beat / 2 * SR * 0.9)
                note = root + (12 if e in (3, 7) else 0)
                s = lowpass(saw(hz(note), n), 500) * env(n, 0.003, 0.18)
                add(s, bt + e * beat / 2, 0.55 if e % 2 else 0.3)

    # Hợp âm nhấn (stab) theo nhịp đảo phách
    if b >= 2:
        for pos in (0.5, 1.5, 2.25, 3.0, 3.5):
            n = int(beat * 0.45 * SR)
            s = sum(saw(hz(m), n, (-0.008, 0.0, 0.008)) for m in chord)
            s = lowpass(s, 2600 if full else 1400) * env(n, 0.004, 0.12)
            add(s, bt + pos * beat, 0.12, pan=-0.2)

    # Nền pad kéo dài
    n = int(bar * SR)
    pad = sum(saw(hz(m), n, (-0.01, 0.01)) for m in chord)
    pad = lowpass(pad, 900) * np.minimum(1, t_of(n) / 0.3)
    add(pad, bt, 0.05 if not breakdown else 0.09, pan=0.2)

    # Giai điệu pluck từ ô nhịp thứ 8 (trừ đoạn nghỉ)
    if b >= 6 and not breakdown:
        pattern = MELODY[(b // 4) % 2]
        notes = [m + 12 for m in chord] + [chord[0] + 24]
        for e, idx in enumerate(pattern):
            n = int(beat / 2 * SR)
            s = saw(hz(notes[idx]), n, (-0.004, 0.004))
            s = lowpass(s, 3500) * env(n, 0.002, 0.09)
            add(s, bt + e * beat / 2, 0.16, pan=0.25 if e % 2 else -0.25)

    # Tiếng "vút" dâng lên trước đoạn cao trào
    if b in (3, 13):
        n = int(bar * SR)
        noise = rng.uniform(-1, 1, n)
        rise = np.linspace(0, 1, n) ** 2
        add((noise - lowpass(noise, 3000)) * rise, bt, 0.18)

# Ghép, nén theo kick, chuẩn hóa
mix_l *= duck
mix_r *= duck
end = int(SR * bar * BARS)
stereo = np.stack([mix_l[:end], mix_r[:end]], axis=1)
stereo = np.tanh(stereo * 1.4)
stereo /= np.max(np.abs(stereo)) * 1.12
pcm = (stereo * 32767).astype(np.int16)

os.makedirs(OUT, exist_ok=True)
wav_path = os.path.join(OUT, "soi-dong.wav")
with wave.open(wav_path, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())

mp3_path = os.path.join(OUT, "soi-dong.mp3")
try:
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", wav_path, "-b:a", "192k", mp3_path],
        check=True,
    )
    os.remove(wav_path)
    print("Đã tạo", mp3_path)
except (FileNotFoundError, subprocess.CalledProcessError):
    print("Không có ffmpeg, giữ file", wav_path)
print(f"Độ dài: {BARS * bar:.1f} giây")
