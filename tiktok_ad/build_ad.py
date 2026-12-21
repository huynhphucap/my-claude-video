#!/usr/bin/env python3
"""Dựng video quảng cáo TikTok (dọc 9:16, 1080x1920, 30 fps) từ clip/ảnh sản phẩm.

Cách dùng (chạy ở thư mục gốc dự án):

    python3 tiktok_ad/build_ad.py tiktok_ad/products/keo-cat-canh.json
    python3 tiktok_ad/build_ad.py <file.json> --stills 0.5,4,12   # chỉ xuất ảnh xem thử
    python3 tiktok_ad/build_ad.py <file.json> --tts none          # không đọc thuyết minh

Mọi nội dung (kịch bản, lời đọc, chữ trên màn hình, clip, nhạc) nằm trong file
JSON của sản phẩm. Muốn làm video cho sản phẩm khác: chép file JSON, đổi clip
và chữ, chạy lại lệnh trên. Xem tiktok_ad/README.md.

Cần: ffmpeg, Python 3.10+, numpy, pillow, edge-tts (pip install edge-tts).
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import os
import subprocess
import sys
import time
import wave
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_DIR = os.path.join(HERE, "fonts")
CACHE = os.path.join(HERE, ".cache")

# Vùng an toàn TikTok: phía dưới ~ y>1560 bị chú thích/nút che, cạnh phải có
# cột nút tim/bình luận. Chữ quan trọng đặt trong khoảng y 220..1520, x < 940.
HEADLINE_Y = 300
BADGE_Y = 1090
SUB_Y = 1365


# ----------------------------------------------------------------- tiện ích
def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return _font(weight, size)


_FONTS: dict = {}


def _font(weight, size):
    key = (weight, size)
    if key not in _FONTS:
        fname = "GreatVibes-Regular.ttf" if weight == "Script" else f"BeVietnamPro-{weight}.ttf"
        _FONTS[key] = ImageFont.truetype(os.path.join(FONT_DIR, fname), size)
    return _FONTS[key]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(p):
    p = clamp(p)
    return 1 - (1 - p) ** 3


def ease_in_out(p):
    p = clamp(p)
    return 3 * p * p - 2 * p * p * p


def ease_back(p, s=1.9):
    """Bật nảy: vượt quá 1 một chút rồi về 1."""
    p = clamp(p)
    p -= 1
    return p * p * ((s + 1) * p + s) + 1


def run(cmd: list[str]):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Lỗi khi chạy: {' '.join(cmd)}\n{r.stderr[-2000:]}")
    return r


def path(p: str) -> str:
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def probe_duration(p: str) -> float:
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p])
    return float(r.stdout.strip())


def read_wav_mono(p: str) -> np.ndarray:
    """Đọc mọi file âm thanh thành mảng float mono 48 kHz (qua ffmpeg)."""
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
    )
    if r.returncode != 0:
        sys.exit(f"Không đọc được âm thanh {p}: {r.stderr.decode()[-500:]}")
    return np.frombuffer(r.stdout, np.float32).copy()


def write_wav(p: str, a: np.ndarray):
    a = np.clip(a, -1, 1)
    with wave.open(p, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((a * 32767).astype("<i2").tobytes())


# ------------------------------------------------------------ thuyết minh
@dataclass
class Voice:
    audio: np.ndarray  # mono 48k
    words: list  # [(start, end, text)] tính từ đầu đoạn đọc

    @property
    def duration(self):
        return len(self.audio) / SR


async def _edge_synth(text, cfg, mp3):
    import ssl

    import edge_tts
    import edge_tts.communicate as ec

    # Mạng có proxy (công ty, máy chủ đám mây): dùng proxy và chứng chỉ của hệ thống
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if os.environ.get("SSL_CERT_FILE"):
        ec.SSL_CTX = ssl.create_default_context(cafile=os.environ["SSL_CERT_FILE"])
    comm = edge_tts.Communicate(
        text, cfg.get("name", "vi-VN-HoaiMyNeural"), rate=cfg.get("rate", "+0%"),
        pitch=cfg.get("pitch", "+0Hz"), boundary="WordBoundary", proxy=proxy,
    )
    words = []
    with open(mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7
                words.append((s, s + ch["duration"] / 1e7, ch["text"]))
    return words


def estimate_words(text: str, start=0.0, per_syllable=0.21):
    """Ước lượng thời điểm từng chữ khi không có giọng đọc (tiếng Việt: 1 chữ = 1 âm tiết)."""
    out, t = [], start
    for tok in text.split():
        d = per_syllable + (0.18 if tok[-1] in ",.?!" else 0)
        out.append((t, t + per_syllable, tok))
        t += d
    return out, t


PUNCT = ",.;:?!…\"'()"


def _norm(w: str) -> str:
    return w.strip(PUNCT).lower()


def spoken_tokens(text: str, pronounce: dict):
    """Thay chữ khó đọc (tên thương hiệu...) bằng cách đọc; nhớ chữ gốc để hiện phụ đề."""
    disp = text.split()
    spoken, owner = [], []
    for i, tok in enumerate(disp):
        core = tok.strip(PUNCT)
        rep = pronounce.get(core)
        parts = rep.split() if rep else [tok]
        if rep and tok != core:  # giữ dấu câu ở cuối
            parts[-1] += tok[len(tok.rstrip(PUNCT)):]
        spoken += parts
        owner += [i] * len(parts)
    return disp, spoken, owner


def align_words(boundaries, disp, spoken, owner):
    """Gắn mốc thời gian của dịch vụ đọc vào chữ gốc (có dấu câu) của kịch bản."""
    j, assigned = 0, []
    for a, b, w in boundaries:
        k = j
        for cand in range(j, min(j + 4, len(spoken))):
            if _norm(spoken[cand]) == _norm(w) or _norm(w) in _norm(spoken[cand]):
                k = cand
                break
        k = min(k, len(spoken) - 1)
        assigned.append((a, b, k))
        j = k + 1
    out = {}
    for a, b, k in assigned:
        i = owner[k]
        if i in out:
            out[i] = (out[i][0], b, disp[i])
        else:
            out[i] = (a, b, disp[i])
    return [out[i] for i in sorted(out)]


def synth_voice(text: str, cfg: dict, engine: str) -> Voice:
    if engine == "none" or not text:
        words, end = estimate_words(text)
        return Voice(np.zeros(int(end * SR) + 1, np.float32), words)
    disp, spoken, owner = spoken_tokens(text, cfg.get("pronounce", {}))
    text = " ".join(spoken)
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha1(json.dumps([text, cfg], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
    mp3, js = os.path.join(CACHE, key + ".mp3"), os.path.join(CACHE, key + ".json")
    if not (os.path.exists(mp3) and os.path.exists(js)):
        err = None
        for attempt in range(5):  # dịch vụ đôi khi ngắt kết nối: thử lại
            try:
                words = asyncio.run(_edge_synth(text, cfg, mp3))
                err = None
                break
            except Exception as e:  # mạng chặn, hết hạn mức...
                err = e
                if os.path.exists(mp3):
                    os.remove(mp3)
                time.sleep(2 + attempt * 3)
        if err is not None:
            e = err
            sys.exit(
                f"Không tạo được giọng đọc ({type(e).__name__}: {e}).\n"
                "Kiểm tra mạng tới speech.platform.bing.com, hoặc chạy với --tts none."
            )
        json.dump(words, open(js, "w"), ensure_ascii=False)
    words = align_words([tuple(w) for w in json.load(open(js))], disp, spoken, owner)
    audio = read_wav_mono(mp3)
    # cắt bớt khoảng lặng ở cuối file
    nz = np.nonzero(np.abs(audio) > 0.01)[0]
    if len(nz):
        audio = audio[: min(len(audio), nz[-1] + int(0.08 * SR))]
    return Voice(audio, words)


# --------------------------------------------------------------- đọc clip
class ClipReader:
    """Giải mã một đoạn clip thành khung hình 1080x1920 (đọc tuần tự, tiết kiệm RAM)."""

    def __init__(self, clip: str, start: float, length: float):
        self.n_avail = max(1, int(length * FPS))
        vf = (
            f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={W}:{H},eq=contrast=1.06:saturation=1.22:brightness=0.012,unsharp=5:5:0.5"
        )
        self.proc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{length + 0.2:.3f}", "-i", path(clip),
             "-vf", vf, "-frames:v", str(self.n_avail), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
        self.idx = -1
        self.frame = None

    def get(self, i: int) -> Image.Image:
        i = min(i, self.n_avail - 1)
        while self.idx < i:
            buf = self.proc.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                self.n_avail = self.idx + 1  # clip ngắn hơn dự kiến: giữ khung cuối
                break
            self.frame = buf
            self.idx += 1
        return Image.frombuffer("RGB", (W, H), self.frame, "raw", "RGB", 0, 1)

    def close(self):
        self.proc.stdout.close()
        self.proc.kill()


# ---------------------------------------------------------- lớp chữ, hình
_LAYERS: dict = {}


def text_img(text, weight, size, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), shadow=True):
    key = ("t", text, weight, size, fill, stroke, stroke_fill, shadow)
    if key in _LAYERS:
        return _LAYERS[key]
    f = font(weight, size)
    x0, y0, x1, y1 = f.getbbox(text, stroke_width=stroke)
    pad = 24
    im = Image.new("RGBA", (x1 - x0 + pad * 2, y1 - y0 + pad * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - x0 + 4, pad - y0 + 7), text, font=f, fill=(0, 0, 0, 150),
                                stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad - x0, pad - y0), text, font=f, fill=fill, stroke_width=stroke,
                            stroke_fill=stroke_fill)
    _LAYERS[key] = im
    return im


def pill(text, weight, size, bg, fg, padx=40, pady=22, radius=None, icon=None, icon_bg=None):
    """Nhãn bo tròn (có biểu tượng bên trái nếu cần)."""
    key = ("p", text, weight, size, bg, fg, padx, pady, icon, icon_bg)
    if key in _LAYERS:
        return _LAYERS[key]
    f = font(weight, size)
    x0, y0, x1, y1 = f.getbbox(text)
    tw, th = x1 - x0, y1 - y0
    ih = th + pady * 2
    isz = ih - 16 if icon else 0
    wdt = tw + padx * 2 + (isz + 18 if icon else 0)
    m = 16
    im = Image.new("RGBA", (wdt + m * 2, ih + m * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    r = radius if radius is not None else ih // 2
    ImageDraw.Draw(sh).rounded_rectangle((m + 3, m + 8, m + wdt + 3, m + ih + 8), r, fill=(0, 0, 0, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((m, m, m + wdt, m + ih), r, fill=bg)
    tx = m + padx
    if icon:
        cx, cy = m + 8 + isz // 2, m + ih // 2
        draw_icon(d, icon, cx, cy, isz, icon_bg or (0, 0, 0), bg)
        tx = m + 8 + isz + 18 + padx // 2
    d.text((tx - x0, m + pady - y0), text, font=f, fill=fg)
    _LAYERS[key] = im
    return im


def draw_icon(d: ImageDraw.ImageDraw, kind, cx, cy, size, bg, fg):
    r = size // 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=bg)
    s = size / 100
    lw = max(4, int(9 * s))
    if kind == "power":
        d.arc((cx - 26 * s, cy - 24 * s, cx + 26 * s, cy + 28 * s), -60, 240, fill=fg, width=lw)
        d.line((cx, cy - 34 * s, cx, cy + 2 * s), fill=fg, width=lw)
    elif kind == "bolt":
        pts = [(8, -38), (-22, 6), (-2, 6), (-10, 38), (22, -8), (2, -8), (8, -38)]
        d.polygon([(cx + x * s, cy + y * s) for x, y in pts], fill=fg)
    elif kind == "battery":
        d.rounded_rectangle((cx - 30 * s, cy - 18 * s, cx + 24 * s, cy + 18 * s), int(5 * s), outline=fg, width=lw - 2)
        d.rectangle((cx + 26 * s, cy - 8 * s, cx + 33 * s, cy + 8 * s), fill=fg)
        for k in range(3):
            x = cx - 22 * s + k * 15 * s
            d.rectangle((x, cy - 10 * s, x + 10 * s, cy + 10 * s), fill=fg)
    elif kind == "star":
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = 36 * s if k % 2 == 0 else 15 * s
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=fg)
    elif kind == "pin":
        d.ellipse((cx - 18 * s, cy - 32 * s, cx + 18 * s, cy + 4 * s), fill=fg)
        d.polygon([(cx - 16 * s, cy - 6 * s), (cx + 16 * s, cy - 6 * s), (cx, cy + 32 * s)], fill=fg)
        d.ellipse((cx - 7 * s, cy - 21 * s, cx + 7 * s, cy - 7 * s), fill=bg)
    else:  # check (mặc định)
        d.line([(cx - 24 * s, cy + 2 * s), (cx - 6 * s, cy + 20 * s), (cx + 26 * s, cy - 18 * s)], fill=fg,
               width=lw, joint="curve")


def paste(frame: Image.Image, layer: Image.Image, cx, cy, scale=1.0, alpha=1.0, rotate=0.0):
    """Dán lớp RGBA vào khung hình, tâm tại (cx, cy)."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    im = layer
    if abs(scale - 1) > 0.005:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rotate:
        im = im.rotate(rotate, Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def make_overlay(color):
    """Lớp tối ở trên/dưới để chữ dễ đọc + viền tối (vignette)."""
    y = np.linspace(0, 1, H)[:, None]
    top = np.clip((0.33 - y) / 0.33, 0, 1) ** 1.6 * 0.55
    bot = np.clip((y - 0.55) / 0.45, 0, 1) ** 1.4 * 0.62
    xx = np.linspace(-1, 1, W)[None, :]
    yy = np.linspace(-1, 1, H)[:, None]
    vig = np.clip((np.sqrt(xx**2 * 1.0 + yy**2 * 0.6) - 0.75) / 0.6, 0, 1) * 0.35
    a = np.clip(top + bot + vig, 0, 0.85)
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


# ------------------------------------------------------------------ cảnh
@dataclass
class Scene:
    cfg: dict
    voice: Voice
    t0: float = 0.0
    dur: float = 0.0
    lead: float = 0.12
    readers: list = field(default_factory=list)
    events: list = field(default_factory=list)  # (thời điểm toàn cục, loại sfx)

    @property
    def t1(self):
        return self.t0 + self.dur

    @property
    def shots(self):
        c = self.cfg
        if "shots" in c:
            return c["shots"]
        if "clip" in c:
            return [{k: c[k] for k in ("clip", "start", "length", "zoom", "focus", "mask_below") if k in c}]
        return [dict(c["background"], zoom=c.get("zoom", [1.05, 1.15]), focus=c.get("focus", [0.5, 0.5]))]


def plan(spec: dict, engine: str) -> list[Scene]:
    scenes, t = [], 0.0
    for i, c in enumerate(spec["scenes"]):
        v = synth_voice(c.get("voice", ""), spec.get("voice", {}), engine)
        lead = 0.0 if i == 0 else 0.12
        dur = max(c.get("min_duration", 2.2), lead + v.duration + 0.22) + c.get("tail", 0.0)
        s = Scene(c, v, t, dur, lead)
        scenes.append(s)
        t += dur
    return scenes


def _split_balanced(seg, keep, max_chars):
    """Chia một vế câu thành 1-3 dòng phụ đề dài gần bằng nhau, không cắt giữa cụm từ cần giữ."""
    words = [w for _, _, w in seg]
    n = len(words)
    total = len(" ".join(words))
    if total <= max_chars + 4 or n == 1:
        return [seg]
    low = " ".join(clean_word(w) for w in words).lower()
    banned = set()  # không được ngắt sau chữ thứ i
    for ph in keep:
        ph_l, start = ph.lower(), 0
        while (pos := low.find(ph_l, start)) >= 0:
            a = low[:pos].count(" ")
            b = a + ph_l.count(" ")
            banned.update(range(a, b))
            start = pos + 1
    parts = math.ceil(total / max_chars)
    from itertools import combinations

    best, best_cost = None, 1e9
    for p in range(parts, min(parts + 1, n) + 1):
        for cuts in combinations(range(n - 1), p - 1):
            if any(c in banned for c in cuts):
                continue
            idx = [0] + [c + 1 for c in cuts] + [n]
            lens = [len(" ".join(words[idx[k]:idx[k + 1]])) for k in range(p)]
            cost = max(lens) + 6 * p + sum(6 for L in lens if L < 8)
            if cost < best_cost:
                best, best_cost = idx, cost
    if best is None:
        return [seg]
    return [seg[best[k]:best[k + 1]] for k in range(len(best) - 1)]


def subtitle_chunks(scenes: list[Scene], keep=(), max_chars=21):
    """Chia lời đọc thành từng dòng ngắn để hiện phụ đề kiểu TikTok."""
    chunks = []
    for s in scenes:
        base = s.t0 + s.lead
        seg = []
        for k, (a, b, w) in enumerate(s.voice.words):
            seg.append((base + a, base + b, w))
            if w[-1] in ",.?!" or k == len(s.voice.words) - 1:
                chunks += _split_balanced(seg, keep, max_chars)
                seg = []
    out = []
    for i, ch in enumerate(chunks):
        start = ch[0][0] - 0.05
        end = ch[-1][1] + 0.25
        if i + 1 < len(chunks):
            end = min(max(end, chunks[i + 1][0][0] - 0.05), chunks[i + 1][0][0] - 0.02)
        out.append({"start": start, "end": end, "words": ch})
    return out


def clean_word(w):
    return w.strip(",.;:…")


# ------------------------------------------------------------- vẽ khung
class Renderer:
    def __init__(self, spec, scenes):
        self.spec = spec
        self.scenes = scenes
        self.total = scenes[-1].t1
        self.color = hex_rgb(spec.get("color", "#00a89d"))
        self.accent = hex_rgb(spec.get("accent", "#ffd400"))
        self.overlay = make_overlay(self.color)
        self.subs = subtitle_chunks(scenes, spec.get("subtitle_keep", []))
        self.cuts = [(s.t0, s.cfg.get("transition", "punch")) for s in scenes[1:]]
        # chuyển giữa các shot nhỏ bên trong một cảnh (cảnh mở đầu)
        self.shot_cuts = []
        for s in scenes:
            sh = s.shots
            if len(sh) > 1:
                tot = sum(x["length"] for x in sh)
                acc = 0
                for x in sh[:-1]:
                    acc += x["length"] / tot * s.dur
                    self.shot_cuts.append(s.t0 + acc)
        self.blur_cache = {}
        self.clean = False
        self.layout = spec.get("layout", {})
        self.framed = self.layout.get("mode") == "framed"
        self.headline_y = self.layout.get("headline_y", HEADLINE_Y)
        self.panel_deco = {}
        self.bg_tint = Image.new("RGB", (W, H), tuple(int(v * 0.3) for v in self.color))
        yy = np.linspace(0, 1, H)[:, None]
        a = (0.25 + 0.35 * np.clip((0.4 - yy) / 0.4, 0, 1)) * np.ones((1, W))
        arr = np.zeros((H, W, 4), np.uint8)
        arr[..., 3] = (a * 255).astype(np.uint8)
        self.bg_overlay = Image.fromarray(arr, "RGBA")
        self.snow = Snow()
        self.sparkle = Sparkle(self.accent)

    # ---- nền video (clip + zoom + chuyển cảnh)
    def base(self, s: Scene, lt: float, extra_zoom=1.0, size=(W, H)) -> Image.Image:
        shots = s.shots
        tot = sum(x["length"] for x in shots)
        acc = 0.0
        for k, sh in enumerate(shots):
            sd = sh["length"] / tot * s.dur
            if lt < acc + sd or k == len(shots) - 1:
                break
            acc += sd
        st = lt - acc  # thời gian trong shot
        if len(s.readers) <= k or s.readers[k] is None:
            while len(s.readers) <= k:
                s.readers.append(None)
            s.readers[k] = ClipReader(sh["clip"], sh["start"], sh["length"])
            # đóng shot trước để tiết kiệm tài nguyên
            for j in range(k):
                if s.readers[j]:
                    s.readers[j].close()
                    s.readers[j] = False
        rd = s.readers[k]
        speed = clamp(sh["length"] / sd, 0.55, 1.0)  # quay chậm nếu clip ngắn hơn cảnh
        img = rd.get(int(st * speed * FPS))
        self.last_src = img
        z0, z1 = sh.get("zoom", [1.0, 1.15])
        p = ease_in_out(st / sd)
        z = (z0 + (z1 - z0) * p) * extra_zoom
        fx, fy = sh.get("focus", [0.5, 0.5])
        aspect = size[0] / size[1]
        ch = H / z
        cw = ch * aspect
        if cw > W / z:  # khung ngang hơn 9:16: cắt bớt chiều cao
            cw = W / z
            ch = cw / aspect
        x0 = clamp(fx * W - cw / 2, 0, W - cw)
        y0 = clamp(fy * H - ch / 2, 0, H - ch)
        img = img.resize(size, Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        if "mask_below" in sh and size == (W, H):  # che phần dưới khung (đồ vật không liên quan)
            yb = (sh["mask_below"] * H - y0) * z
            img = img.convert("RGBA")
            img.alpha_composite(floor_mask(int(yb), self.color))
            img = img.convert("RGB")
        if s.cfg["type"] in ("checklist",):
            img = img.resize((W // 6, H // 6), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
            img = Image.blend(img, Image.new("RGB", (W, H), (8, 20, 24)), 0.45)
        return img

    def drop_base(self, s: Scene, lt, extra_zoom, shift) -> Image.Image:
        """Video tràn ngang màn hình nhưng dời xuống `drop` px; phía trên là nền mờ hòa vào video,
        chữ đặt ở đó nên không đè lên vật chính. `fade_bottom`: từ y này video mờ dần vào nền."""
        drop = int(s.cfg.get("drop", self.layout.get("drop", 400)))
        fb = s.cfg.get("fade_bottom", self.layout.get("fade_bottom"))
        img = self.base(s, lt, extra_zoom)
        if abs(shift) > 1:
            img = motion_blur_shift(img, shift)
        bg = self.last_src.resize((W // 12, H // 12), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
        bg = bg.resize((W, H), Image.BILINEAR)
        bg = Image.blend(bg, self.bg_tint, 0.55).convert("RGBA")
        bg.alpha_composite(self.bg_overlay)
        key = ("drop", drop, fb)
        if key not in self.panel_deco:
            yy = np.arange(H - drop, dtype=np.float32)[:, None]
            feather = 170
            a = np.clip(yy / feather, 0, 1) ** 1.3
            if fb:
                a = np.minimum(a, np.clip((fb - drop + 120 - yy) / 160, 0, 1))
            self.panel_deco[key] = Image.fromarray((np.broadcast_to(a, (H - drop, W)) * 255).astype(np.uint8), "L")
        bg.paste(img.crop((0, 0, W, H - drop)), (0, drop), self.panel_deco[key])
        return bg

    def framed_base(self, s: Scene, lt, extra_zoom, shift) -> Image.Image:
        """Bố cục khung: video nằm trong khung viền, chữ ở dải nền mờ phía trên (không đè lên hình)."""
        x0, y0, x1, y1 = s.cfg.get("panel", self.layout["panel"])
        pw, ph = x1 - x0, y1 - y0
        panel = self.base(s, lt, extra_zoom, size=(pw, ph))
        if abs(shift) > 1:
            panel = motion_blur_shift(panel, shift * pw / W)
        # nền: chính khung hình đó, làm mờ và phủ màu tối
        bg = self.last_src.resize((W // 12, H // 12), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
        bg = bg.resize((W, H), Image.BILINEAR)
        bg = Image.blend(bg, self.bg_tint, 0.62).convert("RGBA")
        bg.alpha_composite(self.bg_overlay)
        key = (pw, ph)
        if key not in self.panel_deco:
            r = self.layout.get("radius", 40)
            mask = Image.new("L", (pw, ph), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw - 1, ph - 1), r, fill=255)
            m = 40
            sh = Image.new("RGBA", (pw + 2 * m, ph + 2 * m), (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle((m, m + 12, m + pw, m + ph + 12), r, fill=(0, 0, 0, 160))
            sh = sh.filter(ImageFilter.GaussianBlur(16))
            border = Image.new("RGBA", (pw + 16, ph + 16), (0, 0, 0, 0))
            ImageDraw.Draw(border).rounded_rectangle((0, 0, pw + 15, ph + 15), r + 8, outline=self.accent + (255,),
                                                     width=7)
            self.panel_deco[key] = (mask, sh, border)
        mask, sh, border = self.panel_deco[key]
        bg.alpha_composite(sh, (x0 - 40, y0 - 40))
        bg.paste(panel, (x0, y0), mask)
        bg.alpha_composite(border, (x0 - 8, y0 - 8))
        return bg

    def frame(self, t: float) -> Image.Image:
        si = max(i for i, s in enumerate(self.scenes) if s.t0 <= t or i == 0)
        s = self.scenes[si]
        lt = t - s.t0

        # Hiệu ứng chuyển cảnh: zoom giật (punch) hoặc lia ngang (whip)
        extra_zoom, shift, flash = 1.0, 0.0, 0.0
        for T, kind in self.cuts:
            d = t - T
            if kind == "punch":
                if -0.12 <= d < 0:
                    extra_zoom *= 1 + 0.14 * ease_in_out((d + 0.12) / 0.12)
                elif 0 <= d < 0.25:
                    extra_zoom *= 1 + 0.2 * (1 - ease_out(d / 0.25))
                if 0 <= d < 0.18:
                    flash = max(flash, 0.75 * (1 - d / 0.18))
            elif kind == "whip":
                if -0.14 <= d < 0:
                    shift = -ease_in_out((d + 0.14) / 0.14) * W * 0.55
                elif 0 <= d < 0.16:
                    shift = (1 - ease_out(d / 0.16)) * W * 0.55
        for T in self.shot_cuts:
            d = t - T
            if 0 <= d < 0.12:
                flash = max(flash, 0.5 * (1 - d / 0.12))
                extra_zoom *= 1 + 0.12 * (1 - ease_out(d / 0.12))

        if self.layout.get("mode") == "drop":
            frame = self.drop_base(s, lt, extra_zoom, shift)
        elif self.framed:
            frame = self.framed_base(s, lt, extra_zoom, shift)
        else:
            img = self.base(s, lt, extra_zoom)
            if abs(shift) > 1:
                img = motion_blur_shift(img, shift)
            frame = img.convert("RGBA")
            frame.alpha_composite(self.overlay)
        effects = s.cfg.get("effects", self.spec.get("effects", []))
        if "sparkle" in effects:
            self.sparkle.draw(frame, t)
        if "snow" in effects:
            self.snow.draw(frame, t)

        kind = s.cfg["type"]
        if self.clean:  # chỉ hình nền, dùng để xem chỗ trống đặt chữ
            return frame.convert("RGB")
        if kind == "clip":
            self.draw_clip_texts(frame, s, lt)
        elif kind == "checklist":
            self.draw_checklist(frame, s, lt)
        elif kind == "cta":
            self.draw_cta(frame, s, lt)
        self.draw_subs(frame, t)
        self.draw_progress(frame, t)
        if flash > 0:
            frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * flash))))
        return frame.convert("RGB")

    # ---- tiêu đề và nhãn tính năng
    def draw_clip_texts(self, f, s: Scene, lt):
        c = s.cfg
        hl = c.get("headline")
        style = c.get("headline_style", "default")
        HEADLINE_Y = c.get("headline_y", self.headline_y)  # noqa: N806
        if hl and style == "hook":
            l1 = text_img(hl[0], "Black", 124, (255, 255, 255), stroke=7)
            p = clamp(lt / 0.28)
            paste(f, l1, W / 2, HEADLINE_Y, scale=1.6 - 0.6 * ease_back(p), alpha=clamp(lt / 0.1))
            if len(hl) > 1:
                l2 = pill(hl[1], "Black", 104, self.accent + (255,), (15, 15, 15), padx=36, pady=18, radius=18)
                p2 = clamp((lt - 0.22) / 0.3)
                wob = math.sin(lt * 7) * 1.2 if lt > 0.6 else 0
                paste(f, l2, W / 2 + (1 - ease_back(p2)) * 700, HEADLINE_Y + 165, rotate=-3 + wob, alpha=clamp(p2 * 3),
                      scale=min(1.0, 1010 / l2.width))
        elif hl and style == "tag":
            tg = self._rec_tag(hl[0])
            p = clamp((lt - 0.1) / 0.3)
            paste(f, tg, 70 + tg.width / 2 - (1 - ease_out(p)) * 500, HEADLINE_Y - 40)
            if int(lt * 2.5) % 2 == 0:  # chấm đỏ nhấp nháy
                d = ImageDraw.Draw(f)
                cx = 70 + 52 - (1 - ease_out(p)) * 500
                d.ellipse((cx - 13, HEADLINE_Y - 53, cx + 13, HEADLINE_Y - 27), fill=(255, 40, 40))
        elif hl:
            l1 = pill(hl[0], "Black", 92, self.color + (255,), (255, 255, 255), padx=36, pady=16, radius=16)
            p = clamp((lt - 0.05) / 0.32)
            paste(f, l1, W / 2, HEADLINE_Y, scale=0.4 + 0.6 * ease_back(p), alpha=clamp(p * 4), rotate=-2)
            if len(hl) > 1:
                l2 = text_img(hl[1], "Black", 118, self.accent, stroke=7)
                p2 = clamp((lt - 0.25) / 0.3)
                paste(f, l2, W / 2, HEADLINE_Y + 150, scale=0.4 + 0.6 * ease_back(p2), alpha=clamp(p2 * 4))
        b = c.get("badge")
        by = c.get("badge_y", self.layout.get("badge_y", BADGE_Y))
        if b:
            bi = pill(b, "ExtraBold", 58, (255, 255, 255, 245), (20, 20, 20), padx=38, pady=22,
                      icon=c.get("badge_icon", "check"), icon_bg=self.color + (255,))
            at = 0.45 if not hl else 0.7
            p = clamp((lt - at) / 0.35)
            x = 60 + bi.width / 2
            paste(f, bi, x - (1 - ease_back(p, 1.4)) * (x + bi.width), by, alpha=clamp(p * 3))

    def _rec_tag(self, text):
        key = ("rec", text)
        if key not in _LAYERS:
            base = pill("   " + text, "ExtraBold", 50, (0, 0, 0, 170), (255, 255, 255), padx=34, pady=16)
            _LAYERS[key] = base
        return _LAYERS[key]

    # ---- cảnh ưu điểm
    def draw_checklist(self, f, s: Scene, lt):
        c = s.cfg
        title = text_img(c.get("title", "ƯU ĐIỂM"), "Black", 96, self.accent, stroke=6)
        p = clamp(lt / 0.3)
        paste(f, title, W / 2, 330, scale=0.5 + 0.5 * ease_back(p), alpha=clamp(p * 3))
        items = c["items"]
        span = max(0.6, s.voice.duration * 0.75)
        for i, it in enumerate(items):
            at = 0.25 + i * span / len(items)
            card = self._card(it)
            q = clamp((lt - at) / 0.32)
            y = 520 + i * 165
            paste(f, card, W / 2 + (1 - ease_back(q, 1.3)) * 900, y, alpha=clamp(q * 3))

    def _card(self, text):
        key = ("card", text)
        if key in _LAYERS:
            return _LAYERS[key]
        cw, chh, m = 900, 132, 16
        im = Image.new("RGBA", (cw + m * 2, chh + m * 2), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((m, m + 8, m + cw, m + chh + 8), 30, fill=(0, 0, 0, 120))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((m, m, m + cw, m + chh), 30, fill=(255, 255, 255, 248))
        draw_icon(d, "check", m + 72, m + chh // 2, 84, self.color + (255,), (255, 255, 255))
        fnt = font("ExtraBold", 54)
        x0, y0, x1, y1 = fnt.getbbox(text)
        d.text((m + 140 - x0, m + (chh - (y1 - y0)) // 2 - y0), text, font=fnt, fill=(20, 20, 20))
        _LAYERS[key] = im
        return im

    # ---- cảnh kêu gọi mua hàng
    def draw_cta(self, f, s: Scene, lt):
        c, shop = s.cfg, self.spec["shop"]
        p = clamp(lt / 0.3)
        script, kicker = c.get("script"), c.get("kicker", "CÓ SẴN TẠI")
        title_y = c.get("title_y", 360)
        if script:  # chữ viết tay lớn, ví dụ "Merry Christmas"
            sc_img = text_img(script, "Script", 170, self.accent, stroke=3, stroke_fill=(60, 20, 0))
            ps = clamp(lt / 0.5)
            paste(f, sc_img, W / 2, c.get("script_y", 270), scale=min(1.0, 1000 / sc_img.width) * (0.7 + 0.3 * ease_out(ps)),
                  alpha=ps)
            title_y = c.get("title_y", 450)
        elif kicker:
            small = text_img(kicker, "ExtraBold", 54, (255, 255, 255), stroke=4)
            paste(f, small, W / 2, 250, alpha=clamp(p * 3))
        name = text_img(c.get("title", shop["name"].upper()), "Black", 100, (255, 255, 255) if script else self.accent,
                        stroke=7)
        fit = min(1.0, 980 / name.width)
        pt = clamp((lt - (0.3 if script else 0)) / 0.3)
        paste(f, name, W / 2, title_y, scale=(0.4 + 0.6 * ease_back(pt)) * fit, alpha=clamp(pt * 3))

        # nút bấm nhịp đập
        btn = pill(c.get("button", "INBOX NGAY"), "Black", 96, self.accent + (255,), (15, 15, 15),
                   padx=70, pady=34)
        q = clamp((lt - 0.35) / 0.35)
        beat = 1 + 0.045 * max(0, math.sin((lt - 0.7) * 2 * math.pi * 1.6)) if lt > 0.7 else 1
        by = c.get("button_y", 860)
        paste(f, btn, W / 2, by, scale=(0.3 + 0.7 * ease_back(q)) * beat * min(1.0, 980 / btn.width),
              alpha=clamp(q * 3))
        # mũi tên nhấp nháy chỉ vào nút
        if lt > 0.7 and c.get("arrows", True):
            d = ImageDraw.Draw(f)
            for k in range(3):
                on = (int((lt - 0.7) * 6) - k) % 3 == 0
                col = self.accent + (255,) if on else (255, 255, 255, 120)
                y = by - 220 + k * 42
                d.line([(W / 2 - 46, y), (W / 2, y + 32), (W / 2 + 46, y)], fill=col, width=12, joint="curve")
        sub = text_img(c.get("sub", "Nhận tư vấn & báo giá"), "ExtraBold", 62, (255, 255, 255), stroke=5)
        r = clamp((lt - 0.6) / 0.3)
        paste(f, sub, W / 2, by + c.get("sub_offset", 135), alpha=r, scale=0.8 + 0.2 * ease_out(r))
        addr = pill(shop["address"], "Bold", 46, (0, 0, 0, 165), (255, 255, 255), padx=30, pady=16,
                    icon="pin", icon_bg=self.color + (255,))
        r2 = clamp((lt - 0.85) / 0.3)
        paste(f, addr, W / 2, by + c.get("addr_offset", 228), alpha=r2)

    # ---- phụ đề tô sáng từng chữ
    def draw_subs(self, f, t):
        sy = self.layout.get("sub_y", SUB_Y)
        for s in self.scenes:
            if s.t0 <= t < s.t1:
                sy = s.cfg.get("sub_y", sy)
        for ch in self.subs:
            if ch["start"] <= t < ch["end"]:
                break
        else:
            return
        lt = t - ch["start"]
        words = ch["words"]
        fnt_w, size, stroke = "Black", 74, 8
        imgs = []
        for a, b, w in words:
            cur = a <= t < b + 0.06
            col = self.accent if cur else (255, 255, 255)
            imgs.append(text_img(clean_word(w), fnt_w, size, col, stroke=stroke, shadow=True))
        gap = -34  # lớp chữ có lề 24px mỗi bên
        total = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
        maxw = 960
        sc = min(1.0, maxw / total)
        pop = 0.85 + 0.15 * ease_back(clamp(lt / 0.14))
        sc *= pop
        x = W / 2 - total * sc / 2
        for (a, b, w), im in zip(words, imgs):
            cur = a <= t < b + 0.06
            wsc = sc * (1.08 if cur else 1.0)
            paste(f, im, x + im.width * sc / 2, sy - (6 if cur else 0), scale=wsc)
            x += (im.width + gap) * sc

    def draw_progress(self, f, t):
        d = ImageDraw.Draw(f)
        d.rectangle((0, 0, W, 9), fill=(255, 255, 255, 60))
        d.rectangle((0, 0, int(W * t / self.total), 9), fill=self.accent + (255,))


_MASKS: dict = {}


def floor_mask(y: int, color) -> Image.Image:
    """Nền tối mờ dần từ vị trí y trở xuống, che đồ vật lẫn trong khung hình."""
    y = max(-60, min(H, y))
    if y not in _MASKS:
        yy = np.arange(H)[:, None].astype(np.float32)
        a = np.clip((yy - (y - 40)) / 70, 0, 1) * 0.97
        arr = np.zeros((H, W, 4), np.uint8)
        g = np.clip((yy - y) / 600, 0, 1)
        base = np.array([12, 18, 22], np.float32)
        col = np.array(color, np.float32) * 0.35
        rgb = base + (col - base) * (1 - g)
        arr[..., :3] = np.broadcast_to(rgb[:, None, :], (H, W, 3)).astype(np.uint8)
        arr[..., 3] = np.broadcast_to(a * 255, (H, W)).astype(np.uint8)
        _MASKS[y] = Image.fromarray(arr, "RGBA")
        if len(_MASKS) > 200:
            _MASKS.pop(next(iter(_MASKS)))
    return _MASKS[y]


class Snow:
    """Tuyết rơi: nhiều bông tuyết mềm, lớn thì rơi nhanh hơn (tạo chiều sâu)."""

    def __init__(self, n=150, seed=11):
        rng = np.random.default_rng(seed)
        self.p = []
        for _ in range(n):
            r = float(rng.choice([3, 4, 5, 7, 10, 14], p=[0.25, 0.25, 0.2, 0.15, 0.1, 0.05]))
            self.p.append(dict(r=r, x=rng.uniform(0, W), y=rng.uniform(0, H), v=40 + r * 14 + rng.uniform(0, 30),
                               amp=rng.uniform(10, 45), fr=rng.uniform(0.3, 1.1), ph=rng.uniform(0, 6.3)))
        self.sprites = {}

    def sprite(self, r):
        if r not in self.sprites:
            sz = int(r * 4)
            yy, xx = np.mgrid[0:sz, 0:sz]
            d = np.sqrt((xx - sz / 2 + 0.5) ** 2 + (yy - sz / 2 + 0.5) ** 2) / r
            a = np.clip(1.15 - d, 0, 1) ** 1.5 * (0.95 if r < 8 else 0.7)
            arr = np.zeros((sz, sz, 4), np.uint8)
            arr[..., :3] = 255
            arr[..., 3] = (a * 255).astype(np.uint8)
            self.sprites[r] = Image.fromarray(arr, "RGBA")
        return self.sprites[r]

    def draw(self, f, t):
        for q in self.p:
            y = (q["y"] + q["v"] * t) % (H + 80) - 40
            x = (q["x"] + 18 * t + q["amp"] * math.sin(q["fr"] * t * 2 * math.pi + q["ph"])) % (W + 60) - 30
            sp = self.sprite(q["r"])
            f.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2)))


class Sparkle:
    """Ánh sao lấp lánh nhấp nháy ở nhiều vị trí."""

    def __init__(self, color, n=16, seed=5):
        rng = np.random.default_rng(seed)
        self.p = [dict(x=rng.uniform(60, W - 60), y=rng.uniform(140, H * 0.75), fr=rng.uniform(0.5, 1.2),
                       ph=rng.uniform(0, 1), s=rng.uniform(0.5, 1.1)) for _ in range(n)]
        sz = 120
        im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        glow = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((sz / 2 - 22, sz / 2 - 22, sz / 2 + 22, sz / 2 + 22), fill=color + (150,))
        im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(12)))
        d = ImageDraw.Draw(im)
        c = sz / 2
        for (dx, dy, L, w) in [(1, 0, 56, 5), (0, 1, 56, 5), (1, 1, 22, 3), (1, -1, 22, 3)]:
            d.polygon([(c - dx * L, c - dy * L), (c + dy * w, c - dx * w), (c + dx * L, c + dy * L),
                       (c - dy * w, c + dx * w)], fill=(255, 250, 225, 255))
        self.star = im

    def draw(self, f, t):
        for q in self.p:
            b = max(0.0, math.sin(2 * math.pi * (q["fr"] * t + q["ph"]))) ** 3
            if b > 0.05:
                paste(f, self.star, q["x"], q["y"], scale=q["s"] * (0.4 + 0.6 * b), alpha=b,
                      rotate=t * 40 % 90)


def motion_blur_shift(img: Image.Image, shift: float) -> Image.Image:
    """Dịch ngang khung hình kèm nhòe chuyển động (hiệu ứng lia máy)."""
    a = np.asarray(img).astype(np.float32)
    acc = np.zeros_like(a)
    n = 6
    blur = min(abs(shift) * 0.25, 120)
    for k in range(n):
        dx = int(shift + (k / (n - 1) - 0.5) * blur)
        acc += np.roll(a, dx, axis=1)
    return Image.fromarray((acc / n).astype(np.uint8))


# ------------------------------------------------------------------- âm thanh
def build_audio(spec, scenes, total, workdir):
    n = int(total * SR) + 1
    voice = np.zeros(n, np.float32)
    for s in scenes:
        i = int((s.t0 + s.lead) * SR)
        a = s.voice.audio[: n - i]
        voice[i : i + len(a)] += a
    if np.abs(voice).max() > 0:
        voice *= 0.89 / np.abs(voice).max()

    sfx = np.zeros(n, np.float32)
    cfg = spec.get("sfx", {})
    lib = {k: read_wav_mono(path(v)) for k, v in cfg.items() if os.path.exists(path(v))}

    def add(name, t, gain):
        if name not in lib:
            return
        i = max(0, int(t * SR))
        a = lib[name][: max(0, n - i)] * gain
        sfx[i : i + len(a)] += a

    add("hit", 0.0, 0.55)
    for s in scenes[1:]:
        add("whoosh", s.t0 - 0.18, 0.45)
    for s in scenes:
        c = s.cfg
        if c.get("headline"):
            add("pop", s.t0 + 0.05, 0.35)
        if c.get("badge"):
            add("pop", s.t0 + (0.7 if c.get("headline") else 0.45), 0.4)
        if c["type"] == "checklist":
            span = max(0.6, s.voice.duration * 0.75)
            for i in range(len(c["items"])):
                add("pop", s.t0 + 0.25 + i * span / len(c["items"]), 0.35)
        if c["type"] == "cta":
            add("hit", s.t0 + 0.35, 0.5)

    vp, sp = os.path.join(workdir, "voice.wav"), os.path.join(workdir, "sfx.wav")
    write_wav(vp, voice)
    write_wav(sp, sfx)

    m = spec.get("music")
    out = os.path.join(workdir, "mix.wav")
    has_voice = np.abs(voice).max() > 0
    if m and os.path.exists(path(m["file"])):
        vol = m.get("volume", 0.5)
        fade = max(0, total - 1.6)
        fc = (
            f"[0:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,aresample={SR},volume={vol},"
            f"afade=t=in:d=0.15,afade=t=out:st={fade:.3f}:d=1.6[mus];"
            f"[1:a]highpass=f=90,acompressor=threshold=0.1:ratio=3:attack=5:release=120,volume=1.6,asplit=2[v1][v2];"
        )
        if has_voice:
            fc += "[mus][v1]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=350:makeup=1[md];"
        else:
            fc += "[mus]anull[md];[v1]anullsink;"
        fc += "[md][v2][2:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[out]"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(m.get("start", 0)), "-i", path(m["file"]), "-i", vp,
             "-i", sp, "-filter_complex", fc, "-map", "[out]", "-ar", str(SR), "-ac", "2", out])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", vp, "-i", sp, "-filter_complex",
             "[0:a][1:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[out]", "-map", "[out]",
             "-ar", str(SR), "-ac", "2", out])
    return out


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(subs, p):
    with open(p, "w", encoding="utf-8") as f:
        for i, ch in enumerate(subs, 1):
            txt = " ".join(clean_word(w) for _, _, w in ch["words"])
            f.write(f"{i}\n{srt_time(ch['start'])} --> {srt_time(ch['end'])}\n{txt}\n\n")


# ------------------------------------------------------------------- chính
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", help="file JSON mô tả sản phẩm và kịch bản")
    ap.add_argument("--tts", choices=["edge", "none"], help="bộ đọc thuyết minh (mặc định theo JSON)")
    ap.add_argument("--out", help="đường dẫn video xuất ra (mặc định theo JSON)")
    ap.add_argument("--stills", help="chỉ xuất ảnh xem thử tại các giây, ví dụ 0.5,4,12")
    ap.add_argument("--clean", action="store_true", help="ảnh xem thử không có chữ (để chọn chỗ đặt chữ)")
    args = ap.parse_args()

    spec = json.load(open(args.spec, encoding="utf-8"))
    engine = args.tts or spec.get("voice", {}).get("engine", "edge")
    scenes = plan(spec, engine)
    total = scenes[-1].t1
    print(f"Thời lượng: {total:.2f}s")
    for s in scenes:
        print(f"  {s.t0:6.2f}–{s.t1:6.2f}  {s.cfg['id']:<12} {s.cfg.get('voice', '')}")
    r = Renderer(spec, scenes)

    out = path(args.out or spec.get("output", "output/video.mp4"))
    os.makedirs(os.path.dirname(out), exist_ok=True)

    if args.stills:
        for t in [float(x) for x in args.stills.split(",")]:
            # khung hình đọc tuần tự: tạo renderer mới cho mỗi ảnh
            r2 = Renderer(spec, plan(spec, engine))
            r2.clean = args.clean
            p = os.path.join(os.path.dirname(out), f"still_{t:05.2f}.jpg")
            r2.frame(t).save(p, quality=90)
            print("Ảnh:", p)
        return

    work = os.path.join(CACHE, "work")
    os.makedirs(work, exist_ok=True)
    audio = build_audio(spec, scenes, total, work)
    write_srt(r.subs, os.path.splitext(out)[0] + ".srt")

    nframes = int(round(total * FPS))
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
         "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-shortest", "-movflags", "+faststart", out],
        stdin=subprocess.PIPE,
    )
    for i in range(nframes):
        enc.stdin.write(r.frame(i / FPS).tobytes())
        if i % 60 == 0:
            print(f"\r  khung {i}/{nframes}", end="", flush=True)
    enc.stdin.close()
    enc.wait()
    print(f"\nXong: {out}")


if __name__ == "__main__":
    main()
