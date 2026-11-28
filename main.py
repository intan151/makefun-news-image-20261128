#!/usr/bin/env python3
"""Draw the world-news summary image for Saturday 28 November 2026.

Writes /output/entry.png: a 1024x1024 newspaper-style front page with six
panels, one per story, each drawn with Pillow shapes (no external images,
no network). Deterministic: the same bytes on every run.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = "/output/entry.png"

NAVY = (16, 36, 62)
GOLD = (245, 197, 24)
PAPER = (247, 243, 234)
INK = (26, 26, 26)
GREY = (74, 74, 74)
CARD = (255, 255, 255)
BORDER = (203, 205, 209)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]
FONT_CANDIDATES_REG = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]


def load_font(bold, size):
    for path in FONT_CANDIDATES if bold else FONT_CANDIDATES_REG:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def fit_font(bold, text, max_width, start_size):
    """Largest font size (down to 14) at which text fits max_width."""
    size = start_size
    while size > 14:
        font = load_font(bold, size)
        if font.getlength(text) <= max_width:
            return font
        size -= 1
    return load_font(bold, 14)


def wrap(draw, text, font, max_width):
    """Greedy word wrap; returns list of lines."""
    lines, line = [], ""
    for word in text.split(" "):
        trial = (line + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def star_points(cx, cy, r_out, r_in, n=5, rot=-90):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_explosion(d, cx, cy, r, color):
    d.polygon(star_points(cx, cy, r, r * 0.45, n=8), fill=color)
    d.ellipse([cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32],
              fill=(255, 255, 255))


def draw_drone(d, cx, cy, r, color):
    arm = r * 0.85
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.line([cx, cy, cx + sx * arm, cy + sy * arm], fill=color, width=3)
        d.ellipse([cx + sx * arm - 6, cy + sy * arm - 6,
                   cx + sx * arm + 6, cy + sy * arm + 6], fill=color)
    d.rounded_rectangle([cx - r * 0.55, cy - r * 0.28,
                         cx + r * 0.55, cy + r * 0.28], radius=5, fill=color)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255))


def draw_ballot(d, cx, cy, r, color):
    d.rectangle([cx - r * 0.75, cy - r * 0.1, cx + r * 0.75, cy + r * 0.75],
                fill=color)
    d.line([cx - r * 0.4, cy - r * 0.1, cx + r * 0.4, cy - r * 0.1],
           fill=(255, 255, 255), width=3)
    d.polygon([(cx - r * 0.35, cy - r * 0.85), (cx + r * 0.15, cy - r * 0.85),
               (cx + r * 0.3, cy - r * 0.15), (cx - r * 0.2, cy - r * 0.15)],
              fill=(255, 255, 255), outline=color)
    d.line([(cx - r * 0.25, cy - r * 0.5), (cx - r * 0.05, cy - r * 0.3),
            (cx + r * 0.2, cy - r * 0.65)], fill=color, width=3)


def draw_star(d, cx, cy, r, color):
    d.polygon(star_points(cx, cy, r, r * 0.45, n=5), fill=color)


def draw_jet(d, cx, cy, r, color):
    d.polygon([(cx + r, cy), (cx - r * 0.2, cy - r * 0.25),
               (cx - r * 0.7, cy - r * 0.9), (cx - r * 0.55, cy - r * 0.1),
               (cx - r, cy - r * 0.15), (cx - r, cy + r * 0.15),
               (cx - r * 0.55, cy + r * 0.1), (cx - r * 0.7, cy + r * 0.9),
               (cx - r * 0.2, cy + r * 0.25)], fill=color)


def draw_gavel(d, cx, cy, r, color):
    # Head: rectangle rotated -45 deg, centred up-right; handle down-left.
    a = math.radians(-45)
    ca, sa = math.cos(a), math.sin(a)
    hx, hy = cx + r * 0.3, cy - r * 0.3
    hw, hh = r * 0.85, r * 0.38
    corners = []
    for px, py in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
        corners.append((hx + px * ca - py * sa, hy + px * sa + py * ca))
    d.polygon(corners, fill=color)
    d.line([hx - hw * 0.4 * ca, hy - hw * 0.4 * sa,
            cx - r * 0.85, cy + r * 0.85], fill=color, width=5)


ICONS = {
    "explosion": draw_explosion,
    "drone": draw_drone,
    "ballot": draw_ballot,
    "star": draw_star,
    "jet": draw_jet,
    "gavel": draw_gavel,
}

# (country, accent, icon, headline, sub-line, key number)
STORIES = [
    ("AFGHANISTAN", (192, 57, 43), "explosion",
     "Blast at mine explosives depot beside a school in Kunar",
     "Saturday morning in Asadabad",
     "7-10 pupils killed, ~100 hurt"),
    ("UKRAINE", (31, 97, 141), "drone",
     "Russia claims record 1,246 drones shot down overnight",
     "Kyiv proposes a Black Sea ceasefire",
     "1,246 drones - 9 civilians killed"),
    ("TAIWAN", (17, 122, 101), "ballot",
     "Opposition KMT holds Taipei in local elections",
     "Vote on scrapping nuclear-free policy",
     "33 jets, 8 warships near island"),
    ("AUSTRALIA", (108, 52, 131), "star",
     "Conservatives sweep Victoria, ending 12 years of Labor",
     "Jess Wilson to become premier",
     "12 years of Labor rule ends"),
    ("MYANMAR", (202, 111, 30), "jet",
     "Airstrike hits a wedding reception",
     "Guests, including children, among the dead",
     "~20 people killed"),
    ("KENYA", (30, 132, 73), "gavel",
     "Doomsday cult leader guilty of murdering 123 followers",
     "Followers starved in Shakahola forest",
     "123 followers murdered"),
]


def draw_panel(d, x, y, w, h, story):
    country, accent, icon, headline, sub, stat = story
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=CARD,
                        outline=BORDER, width=2)
    # Country band
    d.rounded_rectangle([x, y, x + w, y + 52], radius=10, fill=accent)
    d.rectangle([x, y + 26, x + w, y + 52], fill=accent)
    d.rectangle([x, y, x + w, y + 52], outline=accent)
    label_font = load_font(True, 29)
    d.text((x + 18, y + 10), country, font=label_font, fill=(255, 255, 255))
    # Icon in white circle at right of the band
    icx, icy, ir = x + w - 40, y + 26, 21
    d.ellipse([icx - ir, icy - ir, icx + ir, icy + ir], fill=(255, 255, 255))
    ICONS[icon](d, icx, icy, 15, accent)
    # Headline
    head_font = load_font(True, 27)
    lines = wrap(d, headline, head_font, w - 36)[:3]
    ty = y + 66
    for line in lines:
        d.text((x + 18, ty), line, font=head_font, fill=INK)
        ty += 34
    # Sub-line
    sub_font = load_font(False, 22)
    for line in wrap(d, sub, sub_font, w - 36)[:2]:
        d.text((x + 18, ty + 2), line, font=sub_font, fill=GREY)
        ty += 29
    # Key number, bottom of panel, auto-fit
    stat_font = fit_font(True, stat, w - 36, 27)
    d.text((x + 18, y + h - 46), stat, font=stat_font, fill=accent)


def draw_globe(d, cx, cy, r, color):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=3)
    d.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
              outline=color, width=2)
    d.line([cx - r, cy, cx + r, cy], fill=color, width=2)
    d.arc([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55],
          start=200, end=340, fill=color, width=2)
    d.arc([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55],
          start=20, end=160, fill=color, width=2)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Header
    d.rectangle([0, 0, W, 168], fill=NAVY)
    d.rectangle([0, 168, W, 172], fill=GOLD)
    title_font = load_font(True, 72)
    title = "WORLD NEWS"
    tw = d.textlength(title, font=title_font)
    d.text(((W - tw) / 2, 18), title, font=title_font, fill=(255, 255, 255))
    draw_globe(d, 78, 84, 34, GOLD)
    d.rounded_rectangle([W - 218, 58, W - 42, 108], radius=8,
                        outline=GOLD, width=3)
    tag_font = load_font(True, 26)
    d.text((W - 196, 66), "6 STORIES", font=tag_font, fill=GOLD)
    date_font = load_font(True, 34)
    date = "SATURDAY, 28 NOVEMBER 2026"
    dw = d.textlength(date, font=date_font)
    d.text(((W - dw) / 2, 118), date, font=date_font, fill=GOLD)

    # Grid of six panels: 2 columns x 3 rows
    margin, gap = 24, 16
    top, row_h = 186, 256
    pw = (W - 2 * margin - gap) // 2
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = margin + col * (pw + gap)
        y = top + row * (row_h + gap)
        draw_panel(d, x, y, pw, row_h, story)

    # Footer
    foot_font = load_font(False, 17)
    foot = "Reported on 28 November 2026  |  Sources: AP, Reuters, BBC"
    fw = d.textlength(foot, font=foot_font)
    d.text(((W - fw) / 2, 996), foot, font=foot_font, fill=GREY)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)
    print(f"Wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
