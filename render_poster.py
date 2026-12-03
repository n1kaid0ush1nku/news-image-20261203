#!/usr/bin/env python3
"""Draw entry.png: a newspaper front page summing up Thursday 3 December 2026.

One lead story across the top (Kim Jong Un's state visit to China ending), then six
smaller stories in a 3-by-2 grid: the US Epstein bill, the Russian strikes on Kyiv,
Bougainville's rejected independence bid, the first month past 2C of warming,
Southern California's record storm, and the BBC's review of its Gaza coverage.
Every story was reported on 3 December 2026 by the outlets listed in SOURCES.md.
All artwork is drawn with Pillow primitives -- no photos, no copied images.

Output: entry.png beside this file, 1024 x 1024, well under the 1 MiB cap.
"""
import math
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 36
CW = W - 2 * MARGIN

PAPER = (247, 243, 232)
INK = (24, 21, 16)
BODY = (52, 47, 38)
RED = (168, 24, 34)
BLUE = (28, 66, 118)
GOLD = (176, 128, 28)
FAINT = (196, 187, 166)
FOOT = (110, 102, 84)
SKY = (214, 228, 238)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, maxw):
    """Greedy word wrap; returns a list of lines that fit maxw."""
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split():
            trial = (cur + " " + word).strip()
            if d.textlength(trial, font=fnt) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_tracked(d, xy, text, fnt, fill, tracking=3):
    """Uppercase text with extra letter spacing; returns the width used."""
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill)
        x += d.textlength(ch, font=fnt) + tracking
    return x - tracking - xy[0]


def draw_tag(d, x, y, text, bg):
    """Small filled kicker label; returns the width it took."""
    fnt = F(SANS_B, 15)
    w = d.textlength(text, font=fnt) + 16
    d.rounded_rectangle([x, y, x + w, y + 24], radius=3, fill=bg)
    d.text((x + 8, y + 4), text, font=fnt, fill=PAPER)
    return w


# ---- small drawn illustrations, one per story (Pillow primitives only) ----

def icon_train(d, x, y, w, h):
    """A locomotive under two small flags, for the Kim state-visit story."""
    d.rectangle([x, y + h - 8, x + w, y + h - 4], fill=INK)
    d.rectangle([x, y + h - 16, x + w, y + h - 12], fill=INK)
    body = [x + 8, y + 26, x + w - 8, y + h - 20]
    d.rounded_rectangle(body, radius=8, fill=BLUE)
    d.rounded_rectangle([x + w - 52, y + 12, x + w - 8, y + 40], radius=6, fill=BLUE)
    for i in range(5):
        wx = x + 22 + i * 30
        d.rectangle([wx, y + 38, wx + 20, y + 58], fill=SKY)
    d.rectangle([x + w - 46, y + 18, x + w - 26, y + 34], fill=SKY)
    for wx in (x + 34, x + w - 36):
        d.ellipse([wx - 11, y + h - 30, wx + 11, y + h - 8], fill=INK)
        d.ellipse([wx - 4, y + h - 23, wx + 4, y + h - 15], fill=PAPER)
    # two flags on poles above the train
    for fx, col in ((x + 30, RED), (x + 62, (200, 40, 40))):
        d.line([fx, y + 2, fx, y + 26], fill=INK, width=3)
        d.rectangle([fx, y + 2, fx + 26, y + 14], fill=col)
    d.ellipse([x + 36, y + 6, x + 42, y + 12], fill=GOLD)


def icon_capitol(d, x, y, w, h):
    """The US Capitol dome, for the Epstein bill story."""
    cx = x + w // 2
    d.polygon([(cx - 52, y + 46), (cx + 52, y + 46), (cx, y + 14)], fill=INK)
    d.ellipse([cx - 26, y + 22, cx + 26, y + 62], fill=INK)
    d.rectangle([cx - 4, y + 6, cx + 4, y + 18], fill=INK)
    d.ellipse([cx - 7, y + 2, cx + 7, y + 12], fill=INK)
    d.rectangle([cx - 58, y + 46, cx + 58, y + 54], fill=INK)
    for i in range(6):
        colx = cx - 48 + i * 19
        d.rectangle([colx, y + 54, colx + 9, y + h - 10], fill=INK)
    d.rectangle([x + 6, y + h - 10, x + w - 6, y + h - 2], fill=INK)


def icon_kyiv(d, x, y, w, h):
    """A city skyline with a flame and smoke, for the Kyiv strikes."""
    base = y + h - 6
    for bx, bw, bh in ((x + 4, 26, 52), (x + 34, 20, 74), (x + 58, 30, 44),
                       (x + 92, 22, 66), (x + 118, 26, 38)):
        d.rectangle([bx, base - bh, bx + bw, base], fill=INK)
        d.rectangle([bx + 6, base - bh - 8, bx + bw - 6, base - bh], fill=INK)
    # starburst blast rising from the middle building
    fx, fy = x + 68, base - 88
    pts = []
    for i in range(16):
        ang = math.pi * i / 8 - math.pi / 2
        r = 26 if i % 2 == 0 else 11
        pts.append((fx + r * math.cos(ang), fy + r * math.sin(ang)))
    d.polygon(pts, fill=(214, 90, 20))
    d.ellipse([fx - 9, fy - 9, fx + 9, fy + 9], fill=RED)


def icon_ballot(d, x, y, w, h):
    """A ballot box with a cross, for the Bougainville vote."""
    d.polygon([(x + 18, y + 30), (x + w - 18, y + 30), (x + w - 30, y + 14),
               (x + 30, y + 14)], fill=INK)
    d.rectangle([x + 18, y + 30, x + w - 18, y + h - 8], fill=BLUE)
    d.rectangle([x + w // 2 - 16, y + 18, x + w // 2 + 16, y + 26], fill=PAPER)
    cx = x + w // 2
    d.line([cx - 30, y + 60, cx - 10, y + 80], fill=RED, width=6)
    d.line([cx - 10, y + 80, cx + 32, y + 46], fill=RED, width=6)


def icon_thermo(d, x, y, w, h):
    """A thermometer past the 2C mark, for the warming record."""
    cx = x + w // 2
    d.rounded_rectangle([cx - 13, y + 8, cx + 13, y + h - 30], radius=12, fill=PAPER,
                        outline=INK, width=3)
    d.ellipse([cx - 24, y + h - 42, cx + 24, y + h + 2], fill=RED, outline=INK, width=3)
    d.rounded_rectangle([cx - 6, y + 16, cx + 6, y + h - 26], radius=3, fill=RED)
    for i, ty in enumerate((y + 22, y + 44, y + 66)):
        d.line([cx + 13, ty, cx + 24, ty], fill=INK, width=3)
    d.text((x + w - 34, y + 10), "2C", font=F(SANS_B, 20), fill=RED)


def icon_storm(d, x, y, w, h):
    """Rain cloud over a flooded road, for the California storm."""
    d.ellipse([x + 10, y + 14, x + 58, y + 46], fill=INK)
    d.ellipse([x + 44, y + 6, x + 96, y + 44], fill=INK)
    d.ellipse([x + 84, y + 16, x + 126, y + 48], fill=INK)
    d.rectangle([x + 12, y + 34, x + 124, y + 48], fill=INK)
    for i, rx in enumerate((x + 26, x + 56, x + 86, x + 116)):
        d.line([rx, y + 58, rx - 8, y + 78], fill=BLUE, width=4)
    for wy in (y + 88, y + 100):
        d.arc([x + 8, wy - 8, x + 44, wy + 8], 0, 180, fill=BLUE, width=4)
        d.arc([x + 52, wy - 8, x + 88, wy + 8], 0, 180, fill=BLUE, width=4)
        d.arc([x + 96, wy - 8, x + 132, wy + 8], 0, 180, fill=BLUE, width=4)


def icon_review(d, x, y, w, h):
    """A television with a magnifier, for the BBC review."""
    d.rounded_rectangle([x + 8, y + 16, x + w - 8, y + h - 22], radius=8,
                        outline=INK, width=4)
    d.line([x + w // 2 - 22, y + 16, x + w // 2 - 40, y + 2], fill=INK, width=3)
    d.line([x + w // 2 + 22, y + 16, x + w // 2 + 40, y + 2], fill=INK, width=3)
    d.ellipse([x + w // 2 - 6, y - 4, x + w // 2 + 6, y + 8], fill=RED)
    d.ellipse([x + 30, y + 34, x + 78, y + 82], outline=BLUE, width=5)
    d.line([x + 70, y + 74, x + 96, y + 100], fill=BLUE, width=5)
    d.text((x + 46, y + 48), "?", font=F(SERIF_B, 34), fill=BLUE)


# ---- story content ----

LEAD = {
    "kicker": "CHINA  ·  NORTH KOREA",
    "headline": "Kim heads home after historic China state visit",
    "body": ("Kim Jong Un boarded his train for Pyongyang after two days of pomp in "
             "Beijing, where he and Xi agreed to deepen ties."),
}

STORIES = [
    {"kicker": "WASHINGTON", "icon": icon_capitol,
     "headline": "Senate sends Epstein files bill to Trump",
     "body": ("A second disclosure bill passes by unanimous consent. Trump has not "
              "said if he will sign.")},
    {"kicker": "KYIV", "icon": icon_kyiv,
     "headline": "Russia pounds Kyiv; embassy hit",
     "body": ("Drone attacks kill 24 across Ukraine and hit the German embassy; "
              "Berlin vows support.")},
    {"kicker": "PORT MORESBY", "icon": icon_ballot,
     "headline": "Bougainville's independence bid rejected",
     "body": ("Parliament votes 81-25 against the 2019 referendum. Bougainville's "
              "leader vows the push will go on.")},
    {"kicker": "CLIMATE", "icon": icon_thermo,
     "headline": "World passes 2\u00b0C \u2014 for a whole month",
     "body": ("November averaged 2\u00b0C above pre-industrial levels, a first on "
              "record. Hottest day: 2.3\u00b0C.")},
    {"kicker": "CALIFORNIA", "icon": icon_storm,
     "headline": "Record storm drowns Southern California",
     "body": ("A rare deluge floods freeways and strands drivers. At least two die "
              "as towns see a month's rain in a day.")},
    {"kicker": "LONDON", "icon": icon_review,
     "headline": "BBC orders review of Gaza war coverage",
     "body": ("A panel will judge the BBC's reporting on the Israel-Palestinian "
              "conflict, 2023-2025.")},
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    name_fnt = F(SERIF_B, 66)
    name = "THE WORLD TODAY"
    nw = d.textlength(name, font=name_fnt)
    d.text(((W - nw) / 2, 22), name, font=name_fnt, fill=INK)
    d.rectangle([MARGIN, 100, W - MARGIN, 104], fill=RED)
    date_fnt = F(SANS_B, 24)
    dateline = "THURSDAY  3  DECEMBER  2026"
    dw = sum(d.textlength(c, font=date_fnt) for c in dateline) + 3 * (len(dateline) - 1)
    draw_tracked(d, ((W - dw) / 2, 112), dateline, date_fnt, RED, tracking=3)
    d.rectangle([MARGIN, 146, W - MARGIN, 149], fill=INK)
    d.rectangle([MARGIN, 153, W - MARGIN, 154], fill=INK)

    # ---- lead story ----
    ly = 162
    lead_h = 224
    d.rectangle([MARGIN, ly, W - MARGIN, ly + lead_h], outline=INK, width=2)
    d.line([MARGIN, ly + 40, W - MARGIN, ly + 40], fill=FAINT, width=1)
    draw_tag(d, MARGIN + 14, ly + 8, "LEAD  ·  " + LEAD["kicker"], RED)
    d.text((MARGIN + 330, ly + 10), "The day in one picture",
           font=F(SERIF, 20), fill=FOOT)
    icon_train(d, W - MARGIN - 210, ly + 52, 196, 140)
    head_fnt = F(SERIF_B, 37)
    for i, line in enumerate(wrap(d, LEAD["headline"], head_fnt, 560)):
        d.text((MARGIN + 14, ly + 52 + i * 44), line, font=head_fnt, fill=INK)
    body_fnt = F(SANS, 19)
    for i, line in enumerate(wrap(d, LEAD["body"], body_fnt, 560)):
        d.text((MARGIN + 14, ly + 146 + i * 25), line, font=body_fnt, fill=BODY)

    # ---- six stories in a 3 x 2 grid ----
    gy = ly + lead_h + 14
    gap = 14
    colw = (CW - 2 * gap) // 3
    rowh = 268
    for idx, s in enumerate(STORIES):
        row, col = divmod(idx, 3)
        x = MARGIN + col * (colw + gap)
        y = gy + row * (rowh + gap)
        d.rectangle([x, y, x + colw, y + rowh], outline=INK, width=2)
        draw_tag(d, x + 12, y + 10, s["kicker"], INK)
        s["icon"](d, x + colw - 150, y + 8, 138, 96)
        hf = F(SERIF_B, 23)
        lines = wrap(d, s["headline"], hf, colw - 24)
        hy = y + 112
        for i, line in enumerate(lines[:3]):
            d.text((x + 12, hy + i * 29), line, font=hf, fill=INK)
        bf = F(SANS, 16)
        blines = wrap(d, s["body"], bf, colw - 24)
        by = hy + len(lines[:3]) * 29 + 8
        for i, line in enumerate(blines[:3]):
            d.text((x + 12, by + i * 20), line, font=bf, fill=BODY)

    # ---- footer ----
    fy = gy + 2 * rowh + gap + 14
    d.rectangle([MARGIN, fy, W - MARGIN, fy + 2], fill=INK)
    foot_fnt = F(SANS, 15)
    foot = ("Sources: Yonhap, AP, AFP, Reuters, CNN, Copernicus Climate Change Service, "
            "BBC \u2014 full list in SOURCES.md. Drawn by a program; no photographs.")
    for i, line in enumerate(wrap(d, foot, foot_fnt, CW)):
        d.text((MARGIN, fy + 10 + i * 20), line, font=foot_fnt, fill=FOOT)

    img.save("entry.png", optimize=True)


if __name__ == "__main__":
    main()
