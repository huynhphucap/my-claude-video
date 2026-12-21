"""Tạo hiệu ứng âm thanh chuyển cảnh (tự soạn, không bản quyền).

Chạy: python3 scripts/make-sfx.py
Ra file: public/sfx/whoosh.wav (tiếng vút), public/sfx/hit.wav (tiếng nện),
public/sfx/pop.wav (tiếng bật khi chữ hiện ra).
"""

import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "sfx")
rng = np.random.default_rng(3)


def lowpass_var(x, cutoffs):
    y = np.zeros_like(x)
    acc = 0.0
    for i, (v, c) in enumerate(zip(x, cutoffs)):
        a = np.exp(-2 * np.pi * c / SR)
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def save(name, sig, peak=0.9):
    sig = sig / np.max(np.abs(sig)) * peak
    st = np.stack([sig, sig], axis=1)
    pcm = (st * 32767).astype(np.int16)
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# Tiếng vút: tiếng ồn được lọc, tần số quét lên rồi xuống, to dần rồi tắt
n = int(0.45 * SR)
t = np.arange(n) / SR
shape = np.sin(np.pi * np.clip(t / 0.45, 0, 1)) ** 2
cut = 400 + 6000 * shape
noise = rng.uniform(-1, 1, n)
whoosh = lowpass_var(noise, cut) - 0.6 * lowpass_var(noise, cut * 0.3)
save("whoosh.wav", whoosh * shape, 0.8)

# Tiếng nện: trống trầm quét tần số + một chút tiếng ồn
n = int(0.6 * SR)
t = np.arange(n) / SR
f = 40 + 140 * np.exp(-t * 25)
body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
click = rng.uniform(-1, 1, n) * np.exp(-t * 60) * 0.5
save("hit.wav", np.tanh((body + click) * 2), 0.9)

# Tiếng bật: âm ngắn, cao, quét nhanh
n = int(0.12 * SR)
t = np.arange(n) / SR
f = 900 + 900 * np.exp(-t * 40)
pop = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35)
save("pop.wav", pop, 0.6)
print("Đã tạo whoosh.wav, hit.wav, pop.wav trong", os.path.abspath(OUT))
