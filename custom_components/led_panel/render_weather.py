"""Weather pixel-art renderer for LED Panel."""

from __future__ import annotations

import math
from PIL import Image, ImageDraw

W = 128  # working size, resized to 32x32 at the end

# ── WMO code mapping ─────────────────────────────────────────────────────────

WMO_CODES: dict[int, tuple[str, str]] = {
    0:  ("Ciel dégagé",           "sun"),
    1:  ("Peu nuageux",           "sun_cloud"),
    2:  ("Partiellement nuageux", "cloud_sun"),
    3:  ("Couvert",               "cloud"),
    45: ("Brouillard",            "fog"),
    48: ("Givre",                 "fog"),
    51: ("Bruine légère",         "drizzle"),
    53: ("Bruine modérée",        "drizzle"),
    55: ("Bruine dense",          "drizzle"),
    61: ("Pluie légère",          "rain"),
    63: ("Pluie modérée",         "rain"),
    65: ("Forte pluie",           "rain_heavy"),
    71: ("Neige légère",          "snow"),
    73: ("Neige modérée",         "snow"),
    75: ("Forte neige",           "snow"),
    80: ("Averses légères",       "rain"),
    81: ("Averses modérées",      "rain"),
    82: ("Averses fortes",        "rain_heavy"),
    95: ("Orage",                 "thunder"),
    96: ("Orage + grêle",         "thunder"),
    99: ("Orage + grêle",         "thunder"),
}


def wmo_info(code: int) -> tuple[str, str]:
    for k in sorted(WMO_CODES.keys(), reverse=True):
        if code >= k:
            return WMO_CODES[k]
    return ("Inconnu", "cloud")


# ── Drawing helpers ───────────────────────────────────────────────────────────

VC = {
    "sun":    (255, 210, 50),
    "sun2":   (255, 160, 0),
    "cloud":  (180, 190, 210),
    "cloud2": (120, 130, 150),
    "rain":   (80,  140, 220),
    "snow":   (200, 220, 255),
    "thunder":(255, 220, 50),
    "fog":    (150, 160, 170),
    "sky":    (20,  30,  80),
}


def _new() -> tuple[Image.Image, ImageDraw.Draw]:
    img = Image.new("RGB", (W, W), VC["sky"])
    return img, ImageDraw.Draw(img)


def _finish(img: Image.Image) -> Image.Image:
    return img.resize((32, 32), Image.LANCZOS)


def _cloud(d: ImageDraw.Draw, cx: int, cy: int, col: tuple, shadow: tuple):
    d.ellipse([cx-32, cy-32, cx+32, cy+32], fill=shadow)
    d.ellipse([cx-24, cy+8,  cx+24, cy+40], fill=shadow)
    d.ellipse([cx+16, cy+8,  cx+56, cy+40], fill=shadow)
    d.rectangle([cx-24, cy+8, cx+56, cy+40], fill=shadow)
    d.ellipse([cx-32, cy-32, cx+32, cy+32], fill=col)
    d.ellipse([cx-24, cy+8,  cx+24, cy+40], fill=col)
    d.ellipse([cx+16, cy+8,  cx+56, cy+40], fill=col)
    d.rectangle([cx-24, cy+8, cx+56, cy+36], fill=col)


def _rays(d: ImageDraw.Draw, cx: int, cy: int, r1: int, r2: int, col: tuple, n: int = 12):
    for i in range(n):
        a = math.radians(i * 360 / n)
        d.line(
            [(cx + int(r1 * math.cos(a)), cy + int(r1 * math.sin(a))),
             (cx + int(r2 * math.cos(a)), cy + int(r2 * math.sin(a)))],
            fill=col, width=4,
        )


def _drops(d: ImageDraw.Draw, positions: list, col: tuple, n: int = 3):
    for x, y in positions:
        for i in range(n):
            d.rectangle([x, y + i * 12, x + 4, y + i * 12 + 8], fill=col)


def _snowflakes(d: ImageDraw.Draw, positions: list, col: tuple):
    for cx, cy in positions:
        for angle_deg in [0, 60, 120]:
            a = math.radians(angle_deg)
            d.line(
                [(cx + int(18 * math.cos(a)), cy + int(18 * math.sin(a))),
                 (cx - int(18 * math.cos(a)), cy - int(18 * math.sin(a)))],
                fill=col, width=3,
            )


# ── Icon renderers ────────────────────────────────────────────────────────────

def _icon_sun() -> Image.Image:
    img, d = _new()
    _rays(d, 64, 64, 36, 56, VC["sun2"], 12)
    d.ellipse([36, 36, 92, 92], fill=VC["sun"])
    return _finish(img)


def _icon_sun_cloud() -> Image.Image:
    img, d = _new()
    _rays(d, 40, 40, 20, 36, VC["sun2"], 8)
    d.ellipse([20, 20, 60, 60], fill=VC["sun"])
    _cloud(d, 60, 65, VC["cloud"], VC["cloud2"])
    return _finish(img)


def _icon_cloud_sun() -> Image.Image:
    img, d = _new()
    _rays(d, 36, 40, 16, 28, VC["sun2"], 6)
    d.ellipse([20, 24, 52, 56], fill=VC["sun"])
    _cloud(d, 56, 58, VC["cloud"], VC["cloud2"])
    return _finish(img)


def _icon_cloud() -> Image.Image:
    img, d = _new()
    _cloud(d, 64, 52, VC["cloud"], VC["cloud2"])
    return _finish(img)


def _icon_fog() -> Image.Image:
    img, d = _new()
    for y in range(32, 96, 12):
        w = 48 - abs(y - 64) // 2
        d.rectangle([64 - w, y, 64 + w, y + 6], fill=VC["fog"])
    return _finish(img)


def _icon_drizzle() -> Image.Image:
    img, d = _new()
    _cloud(d, 64, 36, VC["cloud"], VC["cloud2"])
    _drops(d, [(36,76),(52,84),(68,76),(84,84)], VC["rain"], 2)
    return _finish(img)


def _icon_rain() -> Image.Image:
    img, d = _new()
    _cloud(d, 64, 28, VC["cloud"], VC["cloud2"])
    _drops(d, [(28,76),(44,84),(60,76),(76,84),(92,76)], VC["rain"], 3)
    return _finish(img)


def _icon_rain_heavy() -> Image.Image:
    img, d = _new()
    _cloud(d, 64, 20, (80, 88, 100), (50, 56, 68))
    _drops(d, [(24,72),(40,80),(56,72),(72,80),(88,72)], (40, 80, 180), 4)
    return _finish(img)


def _icon_snow() -> Image.Image:
    img, d = _new()
    _cloud(d, 64, 24, VC["cloud"], VC["cloud2"])
    _snowflakes(d, [(36,80),(60,88),(84,80),(48,100),(72,100)], VC["snow"])
    return _finish(img)


def _icon_thunder() -> Image.Image:
    img, d = _new()
    _cloud(d, 64, 20, (60, 60, 80), (40, 40, 56))
    # Lightning bolt
    pts = [(56,68),(64,80),(60,80),(72,104),(60,88),(64,88)]
    d.polygon(pts, fill=VC["thunder"])
    _drops(d, [(32,76),(84,72)], VC["rain"], 2)
    return _finish(img)


ICON_RENDERERS: dict[str, callable] = {
    "sun":        _icon_sun,
    "sun_cloud":  _icon_sun_cloud,
    "cloud_sun":  _icon_cloud_sun,
    "cloud":      _icon_cloud,
    "fog":        _icon_fog,
    "drizzle":    _icon_drizzle,
    "rain":       _icon_rain,
    "rain_heavy": _icon_rain_heavy,
    "snow":       _icon_snow,
    "thunder":    _icon_thunder,
}

# ── Mini pixel font 3×5 ───────────────────────────────────────────────────────

MINI_FONT: dict[str, list[tuple[int, int]]] = {
    "0": [(0,0),(1,0),(2,0),(0,1),(2,1),(0,2),(2,2),(0,3),(2,3),(0,4),(1,4),(2,4)],
    "1": [(1,0),(0,1),(1,1),(1,2),(1,3),(0,4),(1,4),(2,4)],
    "2": [(0,0),(1,0),(2,0),(2,1),(0,2),(1,2),(2,2),(0,3),(0,4),(1,4),(2,4)],
    "3": [(0,0),(1,0),(2,0),(2,1),(1,2),(2,2),(2,3),(0,4),(1,4),(2,4)],
    "4": [(0,0),(2,0),(0,1),(2,1),(0,2),(1,2),(2,2),(2,3),(2,4)],
    "5": [(0,0),(1,0),(2,0),(0,1),(0,2),(1,2),(2,2),(2,3),(0,4),(1,4),(2,4)],
    "6": [(0,0),(1,0),(0,1),(0,2),(1,2),(2,2),(0,3),(2,3),(0,4),(1,4),(2,4)],
    "7": [(0,0),(1,0),(2,0),(2,1),(1,2),(1,3),(1,4)],
    "8": [(0,0),(1,0),(2,0),(0,1),(2,1),(0,2),(1,2),(2,2),(0,3),(2,3),(0,4),(1,4),(2,4)],
    "9": [(0,0),(1,0),(2,0),(0,1),(2,1),(0,2),(1,2),(2,2),(2,3),(0,4),(1,4),(2,4)],
    "-": [(0,2),(1,2),(2,2)],
    "°": [(0,0),(1,0),(0,1),(1,1)],
}


def _draw_char(pixels: list, ch: str, ox: int, oy: int, col: tuple):
    for dx, dy in MINI_FONT.get(ch, []):
        idx = (oy + dy) * 32 + (ox + dx)
        if 0 <= ox + dx < 32 and 0 <= oy + dy < 32:
            pixels[idx] = col


def _draw_text_mini(pixels: list, text: str, ox: int, oy: int, col: tuple):
    x = ox
    for ch in text:
        _draw_char(pixels, ch, x, oy, col)
        x += 4


# ── Public API ────────────────────────────────────────────────────────────────

def render_weather_frame(day_data: dict) -> Image.Image:
    """
    Renders a 32×32 weather frame for a given day.
    day_data keys: icon, temp_max, temp_min, desc
    """
    icon_name = day_data.get("icon", "cloud")
    temp_max  = day_data.get("temp_max", 0)
    temp_min  = day_data.get("temp_min", 0)

    renderer = ICON_RENDERERS.get(icon_name, _icon_cloud)
    img32 = renderer()

    # Dark band at the bottom for temperature
    pixels = list(img32.getdata())
    for y in range(24, 32):
        for x in range(32):
            r, g, b = pixels[y * 32 + x]
            pixels[y * 32 + x] = (r // 3, g // 3, b // 3)

    # Temp max (white, left)
    t_max = f"{int(round(temp_max))}°"
    _draw_text_mini(pixels, t_max, 1, 25, (255, 255, 255))

    # Temp min (blue, right)
    t_min = f"{int(round(temp_min))}°"
    x_min = 32 - len(t_min) * 4 - 1
    _draw_text_mini(pixels, t_min, x_min, 25, (100, 160, 255))

    # Center divider
    for y in range(25, 31):
        pixels[y * 32 + 16] = (60, 60, 80)

    result = Image.new("RGB", (32, 32))
    result.putdata(pixels)
    return result
