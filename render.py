#!/usr/bin/env python3
"""Render one day's world news as a single smooth vector-style image.

Reads data.json beside this file and writes entry.png beside it.
Deterministic: same data in, same bytes out.
"""
import json
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

NAVY_TOP = (9, 26, 54)
NAVY_BOT = (18, 52, 102)
INK = (16, 28, 48)
MUTED = (92, 108, 130)
CARD = (247, 249, 252)
AMBER = (245, 166, 35)
WHITE = (255, 255, 255)
CHIP_COLORS = [
    (214, 69, 65), (36, 110, 190), (24, 150, 110), (150, 84, 200),
    (222, 125, 30), (20, 140, 160), (190, 60, 110), (90, 120, 40),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w, max_lines):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines:
        joined = " ".join(lines)
        if len(joined) < len(text):
            lines[-1] = lines[-1].rstrip(" ,.;") + "…"
    return lines


def gradient_bg():
    img = Image.new("RGB", (W, H), NAVY_TOP)
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t) for i in range(3))
        for x in range(0, W, 4):
            for dx in range(4):
                px[x + dx, y] = c
    d = ImageDraw.Draw(img, "RGBA")
    # soft globe rings, top right
    for r in (210, 160, 110):
        d.ellipse([W - 150 - r, -140 - r, W - 150 + r, -140 + r],
                  outline=(255, 255, 255, 36), width=3)
    d.ellipse([W - 165, -155, W - 135, -125], fill=(245, 166, 35, 200))
    return img


def chip(draw, x, y, label, color):
    f = font(BOLD, 13)
    tw = draw.textlength(label, font=f)
    draw.rounded_rectangle([x, y, x + tw + 16, y + 20], radius=10, fill=color)
    draw.text((x + 8, y + 2), label, font=f, fill=WHITE)
    return x + tw + 16


def fit_font(draw, text, path, size, max_w):
    while size > 10 and draw.textlength(text, font=font(path, size)) > max_w:
        size -= 1
    return font(path, size)


def main():
    with open(os.path.join(HERE, "data.json"), encoding="utf-8") as fh:
        data = json.load(fh)

    img = gradient_bg()
    d = ImageDraw.Draw(img)
    margin = 36

    # Header
    d.text((margin, 26), "WORLD NEWS", font=font(BOLD, 62), fill=WHITE)
    d.text((margin + 2, 98), data["date_line"], font=font(BOLD, 30), fill=AMBER)
    d.text((margin + 2, 134), data["strapline"], font=font(REG, 19), fill=(190, 205, 228))

    # Lead card
    lead = data["lead"]
    ly = 164
    lh = 140
    d.rounded_rectangle([margin, ly, W - margin, ly + lh], radius=18, fill=CARD)
    d.rounded_rectangle([margin, ly, margin + 14, ly + lh], radius=7, fill=AMBER)
    chip(d, margin + 30, ly + 14, lead["region"], CHIP_COLORS[0])
    d.text((margin + 30, ly + 42), lead["headline"], font=font(BOLD, 38), fill=INK)
    sub_lines = wrap(d, lead["sub"], font(REG, 20), W - margin * 2 - 60, 2)
    for i, ln in enumerate(sub_lines):
        d.text((margin + 30, ly + 88 + i * 24), ln, font=font(REG, 20), fill=MUTED)

    # Story grid: 3 columns x 6 rows
    stories = data["stories"][:18]
    gx, gy = margin, ly + lh + 12
    gap = 10
    cw = (W - margin * 2 - gap * 2) // 3
    ch = 84
    for i, s in enumerate(stories):
        col, row = i % 3, i // 3
        x = gx + col * (cw + gap)
        y = gy + row * (ch + gap)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=12, fill=CARD)
        chip(d, x + 11, y + 7, s["region"], CHIP_COLORS[i % len(CHIP_COLORS)])
        hl = wrap(d, s["headline"], font(BOLD, 18), cw - 22, 2)
        for j, ln in enumerate(hl):
            d.text((x + 11, y + 29 + j * 19), ln, font=font(BOLD, 18), fill=INK)
        sl = wrap(d, s["sub"], font(REG, 14), cw - 22, 1)
        if sl:
            d.text((x + 11, y + ch - 17), sl[0], font=font(REG, 14), fill=MUTED)

    grid_bottom = gy + 6 * ch + 5 * gap

    # Ticker strip
    ty = grid_bottom + 10
    d.rounded_rectangle([margin, ty, W - margin, ty + 38], radius=10, fill=(7, 18, 38))
    tick_f = fit_font(d, data["ticker"], BOLD, 19, W - margin * 2 - 28)
    d.text((margin + 14, ty + 8), data["ticker"], font=tick_f, fill=AMBER)

    # Date-check strip
    dy = ty + 48
    d.rounded_rectangle([margin, dy, W - margin, dy + 52], radius=10, fill=(255, 255, 255))
    dc = wrap(d, data["date_check"], font(REG, 16), W - margin * 2 - 28, 2)
    for i, ln in enumerate(dc):
        d.text((margin + 14, dy + 8 + i * 21), ln, font=font(REG, 16), fill=INK)

    # Footer
    d.text((margin, dy + 62), data["footer"], font=font(REG, 15), fill=(160, 178, 205))

    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print(out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
