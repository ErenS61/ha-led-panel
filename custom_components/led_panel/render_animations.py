"""Animation frame generators for LED Panel."""

from __future__ import annotations

import math
import random
import colorsys
from PIL import Image


W = 32  # panel size


def _new_frame() -> Image.Image:
    return Image.new("RGB", (W, W), (0, 0, 0))


# ── Fire ─────────────────────────────────────────────────────────────────────

class FireAnimation:
    def __init__(self):
        H = W + 4
        self.H   = H
        self.buf = [[0.0] * W for _ in range(H)]

    def next_frame(self) -> Image.Image:
        H = self.H
        buf = self.buf

        for x in range(W):
            buf[H-1][x] = random.uniform(0.7, 1.0)
            buf[H-2][x] = random.uniform(0.5, 0.9)

        new_buf = [row[:] for row in buf]
        for y in range(1, H-1):
            for x in range(W):
                v = (buf[y][x] +
                     buf[y+1][x] +
                     buf[y+1][(x-1) % W] +
                     buf[y+1][(x+1) % W]) / 4.0
                v *= random.uniform(0.92, 0.99)
                new_buf[y-1][x] = max(0.0, v)
        self.buf = new_buf

        img = _new_frame()
        pixels = []
        for y in range(W):
            fy = y + (H - W)
            for x in range(W):
                t = max(0.0, min(1.0, self.buf[fy][x]))
                if t < 0.3:
                    r, g, b = int(t * 3 * 80), 0, 0
                elif t < 0.6:
                    r = 180 + int((t - 0.3) * 3 * 75)
                    g = int((t - 0.3) * 3 * 80)
                    b = 0
                else:
                    r = 255
                    g = 80 + int((t - 0.6) * 2.5 * 175)
                    b = int((t - 0.6) * 2.5 * 60)
                pixels.append((min(255, r), min(255, g), min(255, b)))
        img.putdata(pixels)
        return img


# ── Matrix ────────────────────────────────────────────────────────────────────

class MatrixAnimation:
    CHARS = list("0123456789ABCDEF@#$%アイウエオカキクケコ")

    def __init__(self):
        self.cols = [
            {
                "head":  random.randint(0, W),
                "speed": random.uniform(0.4, 1.2),
                "len":   random.randint(4, 14),
                "chars": [random.choice(self.CHARS) for _ in range(W)],
            }
            for _ in range(W)
        ]
        self.buf = [[(0, 0, 0)] * W for _ in range(W)]

    def next_frame(self) -> Image.Image:
        self.buf = [
            [(int(r * 0.7), int(g * 0.75), int(b * 0.7)) for r, g, b in row]
            for row in self.buf
        ]
        for x, col in enumerate(self.cols):
            col["head"] = (col["head"] + col["speed"]) % (W + col["len"])
            head_y = int(col["head"]) - col["len"]
            for i in range(col["len"]):
                y = head_y + i
                if 0 <= y < W:
                    intensity = (i + 1) / col["len"]
                    if i == col["len"] - 1:
                        self.buf[y][x] = (200, 255, 200)
                    else:
                        gv = int(40 + 215 * intensity)
                        self.buf[y][x] = (0, gv, int(gv * 0.3))
            if random.random() < 0.3:
                ry = random.randint(0, W - 1)
                col["chars"][ry] = random.choice(self.CHARS)

        img = _new_frame()
        img.putdata([p for row in self.buf for p in row])
        return img


# ── Snow ──────────────────────────────────────────────────────────────────────

class SnowAnimation:
    def __init__(self):
        self.flakes = [
            {
                "x":      random.uniform(0, W),
                "y":      random.uniform(0, W),
                "vy":     random.uniform(0.2, 0.8),
                "vx":     random.uniform(-0.1, 0.1),
                "r":      random.uniform(0.4, 1.2),
                "bright": random.randint(180, 255),
                "osc":    random.uniform(0, 2 * math.pi),
            }
            for _ in range(40)
        ]
        self.sky = []
        for y in range(W):
            t = y / W
            self.sky.append((int(5 + 15 * t), int(10 + 25 * t), int(30 + 50 * t)))
        self.frame = 0

    def next_frame(self) -> Image.Image:
        pixels = [self.sky[y] for y in range(W) for _ in range(W)]

        for fl in self.flakes:
            fl["y"] += fl["vy"]
            fl["x"] += fl["vx"] + 0.15 * math.sin(fl["osc"] + self.frame * 0.1)
            fl["x"] = fl["x"] % W
            if fl["y"] >= W:
                fl["y"] = 0
                fl["x"] = random.uniform(0, W)
                fl["vy"] = random.uniform(0.2, 0.8)

            ix, iy = int(fl["x"]), int(fl["y"])
            b = fl["bright"]
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    nx, ny = ix + dx, iy + dy
                    if 0 <= nx < W and 0 <= ny < W:
                        fade = 1.0 - (abs(dx) + abs(dy)) * 0.4
                        bv   = int(b * fade * fl["r"])
                        idx  = ny * W + nx
                        pr, pg, pb = pixels[idx]
                        pixels[idx] = (min(255, pr + bv), min(255, pg + bv), min(255, pb + bv))

        self.frame += 1
        img = _new_frame()
        img.putdata(pixels)
        return img


# ── Aurora ────────────────────────────────────────────────────────────────────

class AuroraAnimation:
    def __init__(self):
        self.t = 0.0

    def next_frame(self) -> Image.Image:
        pixels = []
        for y in range(W):
            for x in range(W):
                r, g, b = 2, 2, 8
                for i in range(3):
                    freq  = 0.18 + i * 0.07
                    speed = 0.04 + i * 0.02
                    phase = i * 2.1
                    wave_y = W * 0.35 + 6 * math.sin(x * freq + self.t * speed + phase)
                    dist   = abs(y - wave_y)
                    width  = 4.0 + 2 * math.sin(x * 0.3 + self.t * 0.03 + i)
                    intensity = math.exp(-dist * dist / (2 * width * width))
                    if i == 0:
                        g += int(1.0 * intensity * 200)
                        b += int(0.4 * intensity * 160)
                    elif i == 1:
                        r += int(0.2 * intensity * 120)
                        g += int(0.6 * intensity * 180)
                        b += int(1.0 * intensity * 220)
                    else:
                        r += int(0.8 * intensity * 160)
                        g += int(0.1 * intensity * 80)
                        b += int(1.0 * intensity * 200)
                star = (random.Random(x * 1000 + y).random() > 0.94)
                if star:
                    sv = int(150 + 105 * math.sin(self.t * 2 + x * y * 0.1))
                    r = max(r, sv); g = max(g, sv); b = max(b, sv)
                pixels.append((min(255, r), min(255, g), min(255, b)))
        self.t += 1.0
        img = _new_frame()
        img.putdata(pixels)
        return img


# ── Waves ─────────────────────────────────────────────────────────────────────

class WavesAnimation:
    def __init__(self):
        self.t = 0.0

    def next_frame(self) -> Image.Image:
        pixels = []
        for y in range(W):
            for x in range(W):
                wave1   = math.sin(x * 0.5  + self.t * 0.8) * 3
                wave2   = math.sin(x * 0.3  - self.t * 0.5) * 2
                wave3   = math.sin(x * 0.8  + self.t * 1.1) * 1.5
                surface = W * 0.42 + wave1 + wave2 + wave3
                depth   = y - surface

                if depth < 0:
                    sky_t = max(0, min(1, (-depth) / (W * 0.5)))
                    r = int(30  + 80  * sky_t)
                    g = int(80  + 100 * sky_t)
                    b = int(160 + 80  * sky_t)
                    sun_d = abs(x - (W * 0.7 + 4 * math.sin(self.t * 0.2)))
                    if sun_d < 3 and depth > -8:
                        glow = max(0, 1 - sun_d / 3) * max(0, 1 - (-depth) / 8)
                        r = int(r + 200 * glow); g = int(g + 150 * glow); b = int(b + 50 * glow)
                else:
                    d_norm = min(1.0, depth / (W * 0.6))
                    r = int(0   + 20  * (1 - d_norm))
                    g = int(40  + 80  * (1 - d_norm))
                    b = int(120 + 100 * (1 - d_norm))
                    if depth < 1.5:
                        foam = max(0, 1 - depth / 1.5)
                        r = int(r + 200 * foam); g = int(g + 220 * foam); b = int(b + 240 * foam)
                    refl = math.sin(x * 0.6 + self.t * 1.5) * math.cos(y * 0.4 + self.t * 0.9)
                    if refl > 0.6:
                        r = min(255, r + 40); g = min(255, g + 60); b = min(255, b + 80)
                pixels.append((min(255, max(0, r)), min(255, max(0, g)), min(255, max(0, b))))
        self.t += 0.15
        img = _new_frame()
        img.putdata(pixels)
        return img


# ── Rainbow ───────────────────────────────────────────────────────────────────

class RainbowAnimation:
    def __init__(self):
        self.t = 0.0

    def next_frame(self) -> Image.Image:
        pixels = []
        for y in range(W):
            for x in range(W):
                hue = (x / W + y / W * 0.3 + self.t * 0.05) % 1.0
                val = 0.9 + 0.1 * math.sin(x * 0.4 + y * 0.3 + self.t * 2)
                r, g, b = colorsys.hsv_to_rgb(hue, 1.0, val)
                pixels.append((int(r * 255), int(g * 255), int(b * 255)))
        self.t += 0.5
        img = _new_frame()
        img.putdata(pixels)
        return img


# ── Plasma ────────────────────────────────────────────────────────────────────

class PlasmaAnimation:
    def __init__(self):
        self.t = 0.0

    def next_frame(self) -> Image.Image:
        pixels = []
        for y in range(W):
            for x in range(W):
                v  = math.sin(x * 0.4 + self.t)
                v += math.sin(y * 0.3 + self.t * 0.7)
                v += math.sin((x + y) * 0.25 + self.t * 1.3)
                v += math.sin(math.sqrt(x * x + y * y) * 0.4 + self.t * 0.9)
                v  = (v + 4) / 8
                r, g, b = colorsys.hsv_to_rgb(v, 1.0, 1.0)
                pixels.append((int(r * 255), int(g * 255), int(b * 255)))
        self.t += 0.12
        img = _new_frame()
        img.putdata(pixels)
        return img


# ── Factory ───────────────────────────────────────────────────────────────────

ANIMATION_CLASSES = {
    "fire":    FireAnimation,
    "matrix":  MatrixAnimation,
    "snow":    SnowAnimation,
    "aurora":  AuroraAnimation,
    "waves":   WavesAnimation,
    "rainbow": RainbowAnimation,
    "plasma":  PlasmaAnimation,
}


def create_animation(name: str):
    """Crée une instance d'animation par son nom."""
    cls = ANIMATION_CLASSES.get(name)
    if cls is None:
        raise ValueError(f"Animation inconnue : {name}")
    return cls()
