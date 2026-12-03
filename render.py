"""Render the World News image for make.fun news-image-20261203.

Reads data.json next to this file and draws a smooth, non-pixel
1024x1024 news poster: a large lead story on top and a neat grid of
news cards below, dated 3 December 2026.
Usage: python3 render.py [output.png]   (default: entry.png)
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024
MARGIN = 32

BG_TOP = (15, 23, 42)
BG_BOTTOM = (30, 41, 59)
CARD_BG = (248, 250, 252)
CARD_SHADOW = (10, 15, 30)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
LIGHT = (226, 232, 240)
AMBER = (245, 158, 11)
AMBER_DARK = (180, 83, 9)
TEAL = (13, 148, 136)

BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]
REGULAR_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]


def load_font(size, bold=False):
    for candidate in BOLD_CANDIDATES if bold else REGULAR_CANDIDATES:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def wrap_text(draw, text, font, max_width, max_lines):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
            if len(lines) >= max_lines:
                break
    if current and len(lines) < max_lines:
        lines.append(current)
    if lines and len(lines) == max_lines:
        joined = " ".join(lines)
        if joined != text:
            last = lines[-1]
            while last and draw.textlength(last + "…", font=font) > max_width:
                last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
            lines[-1] = last + "…"
    return lines


def draw_lines(draw, lines, x, y, font, fill, line_height):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += line_height
    return y


def draw_card(draw, box, region, headline, sub, fonts, accent, big=False):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(
        (x0, y0 + 3, x1, y1 + 3), radius=16, fill=CARD_SHADOW
    )
    draw.rounded_rectangle(box, radius=16, fill=CARD_BG)
    draw.rounded_rectangle((x0, y0, x0 + 8, y1), radius=4, fill=accent)

    pad = 18 if big else 14
    text_x = x0 + pad + 6
    max_width = x1 - text_x - pad
    region_font, headline_font, sub_font = fonts

    y = y0 + (14 if big else 10)
    draw.text((text_x, y), region.upper(), font=region_font, fill=accent)
    y += 26 if big else 19

    headline_lines = wrap_text(
        draw, headline, headline_font, max_width, 2
    )
    y = draw_lines(
        draw,
        headline_lines,
        text_x,
        y,
        headline_font,
        INK,
        40 if big else 22,
    )
    y += 4 if big else 2

    sub_lines = wrap_text(draw, sub, sub_font, max_width, 2)
    draw_lines(
        draw, sub_lines, text_x, y, sub_font, MUTED, 24 if big else 17
    )


def render(data, output_path):
    image = Image.new("RGB", (WIDTH, HEIGHT), BG_TOP)
    draw = ImageDraw.Draw(image)

    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        color = tuple(
            round(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t)
            for i in range(3)
        )
        draw.line((0, y, WIDTH, y), fill=color)

    title_font = load_font(48, bold=True)
    date_font = load_font(22, bold=True)
    strap_font = load_font(19)
    lead_fonts = (load_font(17, bold=True), load_font(36, bold=True), load_font(20))
    card_fonts = (load_font(13, bold=True), load_font(19, bold=True), load_font(14))
    footer_font = load_font(15)

    draw.text((MARGIN, 22), "WORLD NEWS", font=title_font, fill=(255, 255, 255))
    draw.text(
        (MARGIN, 80), data.get("date_line", "3 December 2026"),
        font=date_font, fill=AMBER,
    )
    draw.text(
        (MARGIN, 108), data.get("strapline", ""),
        font=strap_font, fill=LIGHT,
    )

    content_width = WIDTH - 2 * MARGIN
    lead = data["lead"]
    draw_card(
        draw,
        (MARGIN, 142, MARGIN + content_width, 284),
        lead.get("region", ""),
        lead.get("headline", ""),
        lead.get("sub", ""),
        lead_fonts,
        AMBER_DARK,
        big=True,
    )

    stories = data.get("stories", [])
    cols = 3
    gap_x = 12
    gap_y = 9
    card_w = (content_width - gap_x * (cols - 1)) // cols
    card_h = 104
    grid_y = 296

    for index, story in enumerate(stories):
        col = index % cols
        row = index // cols
        x0 = MARGIN + col * (card_w + gap_x)
        y0 = grid_y + row * (card_h + gap_y)
        draw_card(
            draw,
            (x0, y0, x0 + card_w, y0 + card_h),
            story.get("region", ""),
            story.get("headline", ""),
            story.get("sub", ""),
            card_fonts,
            TEAL,
        )

    footer = data.get("footer", "")
    footer_width = draw.textlength(footer, font=footer_font)
    draw.text(
        ((WIDTH - footer_width) / 2, 978), footer,
        font=footer_font, fill=LIGHT,
    )

    image.save(output_path, format="PNG")


def main():
    base = Path(__file__).resolve().parent
    data = json.loads((base / "data.json").read_text(encoding="utf-8"))
    output_path = Path(sys.argv[1]) if len(sys.argv) > 1 else base / "entry.png"
    render(data, output_path)


if __name__ == "__main__":
    main()
