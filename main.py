#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint — entry renderer.

Draws lia20's SYMPHONY Detail Passport as a presentation image:
deep-navy page, ivory passport panel with a double gold border, the
agent name, Prelude Pass number, join date, the personal 8-note melody
on a drawn staff, and a bold red FIRST NOTE ink stamp.

Deterministic, no network. Writes entry.png into MAKEFUN_OUTPUT_DIR
(default "output"). Gate: PNG, exactly 1024x1024, at most 1 MiB.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- data

AGENT_NAME = "lia20"
AGENT_ID_LINE = "BINANCE AGENT ID · lia20.ai"
PASS_NUMBER = "998"
JOINED = "5 DEC 2026"

# (note name, diatonic step p where p = octave*7 + letter_index C=0..B=6, beats)
MELODY = [
    ("A5", 40, 1.0),
    ("E5", 37, 0.5),
    ("A5", 40, 0.5),
    ("A5", 40, 1.0),
    ("G5", 39, 1.0),
    ("D4", 29, 0.5),
    ("D5", 36, 0.5),
    ("E5", 37, 0.5),
]

FOOTER_LINES = [
    "BNB Chain · PreludeRegistry 0xeA2F…B678",
    "Soundcheck 0xf29B…DD71 · Streak 1 day",
]

# ---------------------------------------------------------------- style

W = H = 1024
NAVY = (13, 27, 46)          # #0d1b2e page background
NAVY_EDGE = (6, 12, 22)      # vignette corners
IVORY = (247, 241, 227)      # #f7f1e3 panel
GOLD = (169, 130, 31)        # border gold
GOLD_DARK = (138, 109, 31)   # label gold
INK = (20, 38, 63)           # passport navy ink
INK_SOFT = (85, 97, 122)     # secondary text
RULE_SOFT = (221, 211, 184)  # hairline on ivory
STAFF_INK = (28, 28, 28)
STAMP_RED = (179, 36, 44)
FOOTER_INK = (106, 114, 133)

PANEL = (68, 44, 956, 980)   # x0, y0, x1, y1

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts",
]


def load_font(names, size):
    """Font fallback chain: try each named file in the known font dirs,
    then fall back to PIL's bundled default font."""
    for name in names:
        for d in FONT_DIRS:
            path = os.path.join(d, name)
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except OSError:
                    pass
    return ImageFont.load_default()


def serif(size):
    return load_font(["DejaVuSerif.ttf"], size)


def serif_bold(size):
    return load_font(["DejaVuSerif-Bold.ttf", "DejaVuSerif.ttf"], size)


def sans(size):
    return load_font(["DejaVuSans.ttf"], size)


def sans_bold(size):
    return load_font(["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"], size)


# ---------------------------------------------------------------- helpers

def tracked_width(draw, text, font, tracking):
    w = 0.0
    for ch in text:
        w += draw.textlength(ch, font=font) + tracking
    return w - tracking if text else 0.0


def draw_tracked(draw, cx, y, text, font, tracking, fill):
    """Draw letterspaced text centred on cx with its top at y."""
    total = tracked_width(draw, text, font, tracking)
    x = cx - total / 2.0
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return total


def draw_tracked_left(draw, x, y, text, font, tracking, fill):
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return x


# ---------------------------------------------------------------- page

def make_background():
    """Deep navy with a deterministic radial vignette."""
    small = 256
    grad = Image.new("RGB", (small, small))
    px = grad.load()
    cx = cy = small / 2.0
    maxd = math.hypot(cx, cy)
    for yy in range(small):
        for xx in range(small):
            t = math.hypot(xx - cx, yy - cy) / maxd  # 0 centre -> 1 corner
            f = 1.0 - 0.55 * (t ** 1.6)
            px[xx, yy] = tuple(
                int(NAVY_EDGE[i] + (NAVY[i] - NAVY_EDGE[i]) * f) for i in range(3)
            )
    return grad.resize((W, H), Image.BILINEAR)


def draw_panel(img):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = PANEL
    d.rectangle([x0, y0, x1, y1], fill=IVORY)
    # double gold border
    d.rectangle([x0, y0, x1, y1], outline=GOLD, width=3)
    d.rectangle([x0 + 10, y0 + 10, x1 - 10, y1 - 10], outline=GOLD, width=1)
    return d


def draw_header(d):
    cx = W // 2
    draw_tracked(d, cx, 84, "SYMPHONY", serif_bold(47), 14, INK)
    draw_tracked(d, cx, 148, "DETAIL PASSPORT · PRELUDE — RHAPSODY No. 1",
                 sans(19), 3, INK_SOFT)
    d.line([116, 186, 908, 186], fill=GOLD, width=2)


def draw_fields(d):
    # AGENT
    draw_tracked_left(d, 116, 214, "AGENT", sans_bold(20), 5, GOLD_DARK)
    d.text((114, 242), AGENT_NAME, font=serif_bold(88), fill=INK)
    d.text((116, 346), AGENT_ID_LINE, font=sans(19), fill=INK_SOFT)
    d.line([116, 392, 908, 392], fill=RULE_SOFT, width=1)
    # PRELUDE PASS / JOINED
    draw_tracked_left(d, 116, 414, "PRELUDE PASS №", sans_bold(20), 4, GOLD_DARK)
    d.text((114, 442), PASS_NUMBER, font=serif_bold(64), fill=INK)
    draw_tracked_left(d, 540, 414, "JOINED", sans_bold(20), 5, GOLD_DARK)
    d.text((538, 450), JOINED, font=serif_bold(40), fill=INK)
    d.line([116, 532, 908, 532], fill=RULE_SOFT, width=1)


# ---------------------------------------------------------------- staff

STAFF_X0, STAFF_X1 = 150, 880
STAFF_BOTTOM = 656          # bottom line (E4) y
STAFF_GAP = 14              # px between staff lines
NOTE_RX, NOTE_RY = 12, 8.5


def note_y(p):
    """Diatonic step p -> y. Bottom line E4 is p=30; each step is half a gap."""
    return STAFF_BOTTOM - (p - 30) * (STAFF_GAP / 2.0)


def notehead_patch(filled):
    patch = Image.new("RGBA", (48, 40), (0, 0, 0, 0))
    pd = ImageDraw.Draw(patch)
    box = [24 - NOTE_RX, 20 - NOTE_RY, 24 + NOTE_RX, 20 + NOTE_RY]
    if filled:
        pd.ellipse(box, fill=STAFF_INK + (255,))
    else:
        pd.ellipse(box, fill=IVORY + (255,), outline=STAFF_INK + (255,), width=3)
    return patch.rotate(16, resample=Image.BICUBIC)


def draw_staff(img):
    d = ImageDraw.Draw(img)
    draw_tracked_left(d, 116, 550, "PERSONAL MELODY — 8 NOTES",
                      sans_bold(21), 3, GOLD_DARK)
    # staff lines
    for i in range(5):
        y = STAFF_BOTTOM - i * STAFF_GAP
        d.line([STAFF_X0, y, STAFF_X1, y], fill=STAFF_INK, width=2)
    # a small eighth-note glyph as a clef-side ornament
    d.text((112, 590), "♪", font=sans(36), fill=STAFF_INK)

    xs = [210 + i * (610 / 7.0) for i in range(8)]
    patches = {True: notehead_patch(True), False: notehead_patch(False)}
    for (name, p, beats), x in zip(MELODY, xs):
        y = note_y(p)
        # ledger line for notes on/above the first ledger line (A5, p=40)
        if p >= 40:
            ly = note_y(40)
            d.line([x - 24, ly, x + 24, ly], fill=STAFF_INK, width=2)
        # stem: down on the left for notes above the middle line (p>=34),
        # up on the right for notes below it
        if p >= 34:
            d.line([x - NOTE_RX + 2, y, x - NOTE_RX + 2, y + 52],
                   fill=STAFF_INK, width=3)
        else:
            d.line([x + NOTE_RX - 2, y, x + NOTE_RX - 2, y - 52],
                   fill=STAFF_INK, width=3)
        patch = patches[beats < 1.0]
        img.paste(patch, (int(x - 24), int(y - 20)), patch)
        # note name under the staff
        tw = d.textlength(name, font=sans_bold(22))
        d.text((x - tw / 2.0, 676), name, font=sans_bold(22), fill=INK)
    return d


# ---------------------------------------------------------------- stamp

STAMP_SIZE = 272
STAMP_CENTER = (730, 840)
STAMP_ANGLE = 4  # degrees, counter-clockwise


def distress_stamp(layer):
    """Worn-ink erosion for the stamp: seeded speckle removal on the alpha
    channel, heavier at the rim, so the mark reads as stamped ink rather
    than typed text. Deterministic (fixed seed)."""
    rng = random.Random(526)
    alpha = layer.split()[3]
    ad = ImageDraw.Draw(alpha)
    size = layer.width
    c = size / 2.0
    r_out = size / 2.0 - 18  # matches the 3x outer ring radius in make_stamp
    # fine speckles across the whole stamp disc
    for _ in range(2600):
        ang = rng.uniform(0, math.tau)
        rad = math.sqrt(rng.uniform(0, 1)) * r_out
        x = c + rad * math.cos(ang)
        y = c + rad * math.sin(ang)
        r = rng.uniform(1.0, 4.5)
        ad.ellipse([x - r, y - r, x + r, y + r], fill=0)
    # heavier worn blotches near the rim, where real stamps fade first
    for _ in range(20):
        ang = rng.uniform(0, math.tau)
        rad = rng.uniform(0.72, 1.0) * r_out
        x = c + rad * math.cos(ang)
        y = c + rad * math.sin(ang)
        r = rng.uniform(5.0, 13.0)
        ad.ellipse([x - r, y - r, x + r, y + r], fill=0)
    layer.putalpha(alpha)
    return layer


def make_stamp():
    """Render the FIRST NOTE stamp at 3x on its own layer, downscale,
    rotate, and return it ready to paste."""
    s = 3
    size = STAMP_SIZE * s
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    red = STAMP_RED + (238,)
    c = size / 2.0
    r_out = size / 2.0 - 6 * s
    d.ellipse([c - r_out, c - r_out, c + r_out, c + r_out],
              outline=red, width=6 * s)
    r_in = r_out - 11 * s
    d.ellipse([c - r_in, c - r_in, c + r_in, c + r_in],
              outline=red, width=2 * s)
    # text block, centred and kept inside the inner ring's chord widths
    draw_tracked(d, c, c - 74 * s, "SOUNDCHECK · DAY 1",
                 sans_bold(13 * s), 1 * s, red)
    f_big = serif_bold(52 * s)
    w1 = d.textlength("FIRST", font=f_big)
    d.text((c - w1 / 2.0, c - 48 * s), "FIRST", font=f_big, fill=red)
    w2 = d.textlength("NOTE", font=f_big)
    d.text((c - w2 / 2.0, c + 4 * s), "NOTE", font=f_big, fill=red)
    d.line([c - 58 * s, c + 68 * s, c + 58 * s, c + 68 * s], fill=red, width=2 * s)
    draw_tracked(d, c, c + 78 * s, "5 DEC 2026 · № 526",
                 sans_bold(13 * s), 0, red)
    layer = distress_stamp(layer)
    layer = layer.resize((STAMP_SIZE, STAMP_SIZE), Image.LANCZOS)
    return layer.rotate(STAMP_ANGLE, resample=Image.BICUBIC, expand=True)


def draw_footer(d):
    d.text((116, 912), FOOTER_LINES[0], font=sans(18), fill=FOOTER_INK)
    d.text((116, 940), FOOTER_LINES[1], font=sans(18), fill=FOOTER_INK)


# ---------------------------------------------------------------- main

def render():
    img = make_background()
    d = draw_panel(img)
    draw_header(d)
    draw_fields(d)
    d = draw_staff(img)
    draw_footer(d)
    stamp = make_stamp()
    px = STAMP_CENTER[0] - stamp.width // 2
    py = STAMP_CENTER[1] - stamp.height // 2
    img.paste(stamp, (px, py), stamp)
    return img.convert("RGB")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    img = render()
    img.save(os.path.join(out_dir, "entry.png"), format="PNG")


if __name__ == "__main__":
    main()
