#!/usr/bin/env python3
"""Generate original, non-official artwork for Managed Democracy Meal Act.

Uses only Pillow and fonts installed with Windows. No game assets are copied.
Run from any directory: python Tools/generate_art.py
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "About"
FONT_DIR = Path(r"C:\Windows\Fonts")

NAVY_TOP = (7, 23, 42)
NAVY_BOTTOM = (11, 43, 66)
GOLD = (232, 183, 86)
GOLD_LIGHT = (255, 220, 145)
CREAM = (248, 237, 211)
MUTED = (160, 188, 205)
RED = (176, 62, 57)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONT_DIR / name
    if path.exists():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default(size=size)


def cn_bold(size: int) -> ImageFont.FreeTypeFont:
    return font("msyhbd.ttc", size)


def cn_regular(size: int) -> ImageFont.FreeTypeFont:
    return font("msyh.ttc", size)


def en_bold(size: int) -> ImageFont.FreeTypeFont:
    return font("segoeuib.ttf", size)


def en_semibold(size: int) -> ImageFont.FreeTypeFont:
    return font("seguisb.ttf", size)


def en_regular(size: int) -> ImageFont.FreeTypeFont:
    return font("segoeui.ttf", size)


def gradient(width: int, height: int, top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    y = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None, None]
    a = np.array(top, dtype=np.float32)[None, None, :]
    b = np.array(bottom, dtype=np.float32)[None, None, :]
    rgb = (a * (1.0 - y) + b * y).astype(np.uint8)
    rgb = np.repeat(rgb, width, axis=1)
    return Image.fromarray(rgb, "RGB").convert("RGBA")


def star(draw: ImageDraw.ImageDraw, cx: float, cy: float, outer: float, fill: tuple[int, int, int], inner: float | None = None) -> None:
    inner = outer * 0.43 if inner is None else inner
    pts = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        r = outer if i % 2 == 0 else inner
        pts.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    draw.polygon(pts, fill=fill)


def emblem(size: int) -> Image.Image:
    """Original emblem: a cream dinner plate between a fork and knife, three stars."""
    scale = 2
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def P(v: float) -> float:
        return v * s / 512.0

    # Utensils sit behind the plate.
    fork = (213, 194, 222, 242, 228, 403)
    d.rounded_rectangle([P(fork[0]), P(fork[1]), P(fork[2]), P(fork[3])], radius=P(8), fill=GOLD_LIGHT)
    d.ellipse([P(207), P(383), P(246), P(424)], fill=GOLD_LIGHT)
    for x in (76, 96, 116, 136):
        d.rounded_rectangle([P(x), P(132), P(x + 9), P(221)], radius=P(4), fill=GOLD_LIGHT)
    d.pieslice([P(76), P(178), P(145), P(248)], 0, 180, fill=GOLD_LIGHT)

    # Knife.
    blade = [(P(392), P(128)), (P(426), P(174)), (P(417), P(300)), (P(395), P(300)), (P(392), P(183)),
             (P(384), P(172))]
    d.polygon(blade, fill=GOLD_LIGHT)
    d.rounded_rectangle([P(392), P(290), P(416), P(424)], radius=P(9), fill=GOLD_LIGHT)

    # Plate with a soft shadow and cream rim.
    shadow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([P(114), P(159), P(398), P(431)], fill=(0, 0, 0, 115))
    shadow = shadow.filter(ImageFilter.GaussianBlur(P(11)))
    img.alpha_composite(shadow)
    d = ImageDraw.Draw(img)
    d.ellipse([P(119), P(140), P(393), P(414)], fill=CREAM, outline=GOLD, width=int(P(8)))
    d.ellipse([P(142), P(163), P(370), P(391)], outline=(214, 179, 115), width=int(P(4)))
    d.ellipse([P(169), P(190), P(343), P(364)], outline=(224, 197, 145), width=int(P(3)))

    # A check mark stamped in the plate: the "efficiency approved" seal.
    d.ellipse([P(203), P(224), P(309), P(330)], fill=(18, 56, 79), outline=GOLD, width=int(P(5)))
    d.line([(P(226), P(278)), (P(248), P(300)), (P(290), P(253))], fill=GOLD_LIGHT, width=int(P(16)), joint="curve")

    # Three small stars above the plate.
    star(d, P(256), P(72), P(19), GOLD_LIGHT)
    star(d, P(180), P(92), P(11), GOLD)
    star(d, P(332), P(92), P(11), GOLD)

    return img.resize((size, size), Image.Resampling.LANCZOS)


def make_icon() -> None:
    size = 512
    bg = gradient(size, size, (6, 20, 37), (14, 54, 78)).convert("RGB")
    # Subtle radial spotlight.
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    radius = np.sqrt((xx - 256) ** 2 + (yy - 240) ** 2)
    glow = np.clip(1.0 - radius / 360.0, 0, 1)[:, :, None]
    arr = np.asarray(bg).astype(np.float32)
    arr = arr + glow * np.array([7, 21, 24], dtype=np.float32)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([12, 12, 499, 499], radius=44, outline=GOLD, width=6)
    d.rounded_rectangle([24, 24, 487, 487], radius=35, outline=(124, 119, 90), width=2)
    img.alpha_composite(emblem(size))
    img.convert("RGB").save(OUT / "ModIcon.png", optimize=True)


def text_tracking(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, fnt: ImageFont.FreeTypeFont, fill: tuple[int, int, int], tracking: int = 0) -> None:
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        bbox = draw.textbbox((0, 0), ch, font=fnt)
        x += (bbox[2] - bbox[0]) + tracking


def make_preview() -> None:
    # Square Workshop preview: exactly 1024 x 1024 (1:1).
    w = h = 1024
    img = gradient(w, h, (5, 18, 33), (12, 48, 67)).convert("RGBA")

    # Soft diagonal light rays behind the notice.
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for x in range(-380, 1400, 153):
        od.line([(x, 0), (x + 610, h)], fill=(255, 229, 164, 8), width=39)
    img.alpha_composite(overlay.filter(ImageFilter.GaussianBlur(19)))
    d = ImageDraw.Draw(img)

    # Dark rounded decree panel.
    d.rounded_rectangle([48, 147, 976, 974], radius=58, fill=(10, 30, 47, 238), outline=(135, 145, 150), width=2)
    d.rounded_rectangle([63, 162, 961, 959], radius=46, outline=(31, 64, 83), width=2)

    # Small organization masthead, matching the state-industrial poster tone.
    text_tracking(d, (169, 68), "SUPER EARTH DEMOCRATIC MEAL COMMITTEE / NUTRITION", en_semibold(25), GOLD, 2)

    # Main title block.
    d.text((96, 181), "管理式民主配餐法", font=cn_bold(70), fill=CREAM)
    text_tracking(d, (101, 275), "MANAGED DEMOCRACY MEAL ACT", en_bold(24), GOLD_LIGHT, 2)
    d.line([(99, 329), (472, 329)], fill=GOLD, width=3)

    # Right-hand seal: our original plate/fork/knife/check emblem in a gilded ring.
    seal = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seal)
    sd.ellipse([42, 42, 982, 982], fill=(8, 32, 52, 248), outline=GOLD, width=10)
    sd.ellipse([76, 76, 948, 948], outline=(177, 143, 82), width=3)
    seal.alpha_composite(emblem(1024))
    seal = seal.resize((286, 286), Image.Resampling.LANCZOS)
    img.alpha_composite(seal, (687, 202))
    d = ImageDraw.Draw(img)

    # The single message the poster should carry: no more nutrition waste.
    # Two lines keep the exact requested wording readable at Workshop-preview size.
    d.rounded_rectangle([75, 541, 84, 835], radius=4, fill=GOLD)
    d.text((111, 520), "奢侈食物和精致食物", font=cn_bold(88), fill=CREAM)
    d.text((111, 637), "不再浪费营养", font=cn_bold(102), fill=GOLD_LIGHT)
    d.text((111, 789), "Lavish meals and fine meals no longer waste nutrition.", font=en_semibold(33), fill=MUTED)

    # Subtle completion ornaments, no statistics, slogans or technical footer.
    d.line([(112, 878), (521, 878)], fill=(156, 127, 78), width=2)
    star(d, 548, 878, 9, GOLD)
    star(d, 575, 878, 5, (172, 140, 82))

    # Mandatory square-corner 1.7 badge, drawn last so it sits on top of the panel.
    d.polygon([(0, 0), (210, 0), (0, 210)], fill=GOLD)
    d.text((24, 16), "1.7", font=font("bahnschrift.ttf", 84), fill=(8, 23, 38))

    assert img.size == (1024, 1024)
    img.convert("RGB").save(OUT / "Preview.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    make_icon()
    make_preview()
    print("Generated:", OUT / "ModIcon.png", OUT / "Preview.png")
