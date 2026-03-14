"""Analog clock renderers for LED Panel."""

from __future__ import annotations

import math
from datetime import datetime
from PIL import Image, ImageDraw

W = 128  # working size


def _finish(img: Image.Image) -> Image.Image:
    return img.resize((32, 32), Image.LANCZOS)


def _hand(d: ImageDraw.Draw, cx: int, cy: int, angle_deg: float,
          length: int, col: tuple, width: int = 4):
    a = math.radians(angle_deg - 90)
    x2 = cx + int(length * math.cos(a))
    y2 = cy + int(length * math.sin(a))
    d.line([(cx, cy), (x2, y2)], fill=col, width=width)


def render_analog_clock(
    now: datetime | None = None,
    colors: dict | None = None,
) -> Image.Image:
    """Circular analog clock, 128×128 → 32×32."""
    if now is None:
        now = datetime.now()
    c = {
        "bg":     (0,   0,   0),
        "face":   (20,  20,  40),
        "rim":    (80,  80, 120),
        "hour":   (255, 255, 255),
        "minute": (200, 200, 255),
        "second": (255, 80,  80),
        "tick":   (100, 100, 140),
        "center": (255, 200, 50),
        **(colors or {}),
    }

    img = Image.new("RGB", (W, W), c["bg"])
    d   = ImageDraw.Draw(img)
    cx = cy = W // 2
    R  = W // 2 - 6

    # Face
    d.ellipse([cx-R, cy-R, cx+R, cy+R], fill=c["face"])
    # Rim
    d.ellipse([cx-R, cy-R, cx+R, cy+R], outline=c["rim"], width=5)

    # Ticks
    for i in range(60):
        a = math.radians(i * 6 - 90)
        r1 = R - (10 if i % 5 == 0 else 5)
        d.line(
            [(cx + int(r1 * math.cos(a)), cy + int(r1 * math.sin(a))),
             (cx + int(R  * math.cos(a)), cy + int(R  * math.sin(a)))],
            fill=c["tick"], width=(3 if i % 5 == 0 else 1),
        )

    h  = now.hour % 12
    m  = now.minute
    s  = now.second

    h_angle = (h * 30) + (m * 0.5)
    m_angle = m * 6
    s_angle = s * 6

    _hand(d, cx, cy, h_angle, int(R * 0.55), c["hour"],   width=7)
    _hand(d, cx, cy, m_angle, int(R * 0.80), c["minute"], width=5)
    _hand(d, cx, cy, s_angle, int(R * 0.88), c["second"], width=3)

    # Center dot
    d.ellipse([cx-8, cy-8, cx+8, cy+8], fill=c["center"])

    return _finish(img)


def render_analog_clock_square(
    now: datetime | None = None,
    colors: dict | None = None,
) -> Image.Image:
    """Square pixel-art analog clock, drawn directly at 32×32."""
    if now is None:
        now = datetime.now()
    c = {
        "bg":     (0,   0,   0),
        "face":   (10,  10,  25),
        "border": (60,  60, 100),
        "hour":   (255, 255, 255),
        "minute": (180, 180, 255),
        "second": (255, 60,  60),
        "tick_maj": (120, 120, 160),
        "tick_min": (50,  50,  80),
        "center": (255, 180, 40),
        **(colors or {}),
    }

    SIZE = 32
    img    = Image.new("RGB", (SIZE, SIZE), c["bg"])
    pixels = list(img.getdata())

    def sp(x, y, col):
        if 0 <= x < SIZE and 0 <= y < SIZE:
            pixels[y * SIZE + x] = col

    def line(x0, y0, x1, y1, col, w=1):
        dx = x1 - x0; dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            fx = x0 + dx * i / steps
            fy = y0 + dy * i / steps
            for ow in range(-(w//2), w//2+1):
                sp(int(round(fx)) + ow, int(round(fy)), col)
                sp(int(round(fx)), int(round(fy)) + ow, col)

    # Border
    for t in range(2):
        for x in range(SIZE): sp(x, t, c["border"]); sp(x, SIZE-1-t, c["border"])
        for y in range(SIZE): sp(t, y, c["border"]); sp(SIZE-1-t, y, c["border"])

    # Face fill
    for y in range(2, SIZE-2):
        for x in range(2, SIZE-2):
            sp(x, y, c["face"])

    cx = cy = SIZE // 2

    # Ticks
    for i in range(60):
        a = math.radians(i * 6 - 90)
        r = 14 if i % 5 == 0 else 13
        col = c["tick_maj"] if i % 5 == 0 else c["tick_min"]
        x = int(round(cx + r * math.cos(a)))
        y = int(round(cy + r * math.sin(a)))
        sp(x, y, col)
        if i % 5 == 0:
            for dr in [-1, 0, 1]:
                sp(int(round(cx + (r+dr) * math.cos(a))),
                   int(round(cy + (r+dr) * math.sin(a))), col)

    h = now.hour % 12
    m = now.minute
    s = now.second

    h_angle = math.radians((h * 30 + m * 0.5) - 90)
    m_angle = math.radians(m * 6 - 90)
    s_angle = math.radians(s * 6 - 90)

    for length, angle, col, w in [
        (7,  h_angle, c["hour"],   2),
        (11, m_angle, c["minute"], 1),
        (13, s_angle, c["second"], 1),
    ]:
        line(cx, cy,
             int(round(cx + length * math.cos(angle))),
             int(round(cy + length * math.sin(angle))),
             col, w)

    # Center
    sp(cx, cy, c["center"])
    sp(cx-1, cy, c["center"]); sp(cx+1, cy, c["center"])
    sp(cx, cy-1, c["center"]); sp(cx, cy+1, c["center"])

    img.putdata(pixels)
    return img
