#!/usr/bin/env python3
"""Build the 27 November 2026 front-page image (1024x1024) from 5 panels.

All five panels are AI-generated editorial illustrations in panels/,
center-cropped to fill their boxes.
"""
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PANELS = os.path.join(HERE, "panels")
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 28
PAPER = (253, 252, 247)
INK = (18, 18, 18)
RULE = (120, 110, 95)
ACCENT = (158, 28, 28)
MUTED = (90, 86, 78)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def fit_panel(path, tw, th):
    """Center-crop the panel to fill the target box exactly (no dead space)."""
    img = Image.open(path).convert("RGB")
    scale = max(tw / img.width, th / img.height)
    nw, nh = int(img.width * scale + 0.5), int(img.height * scale + 0.5)
    img = img.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return img.crop((x0, y0, x0 + tw, y0 + th))


def main():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    # ---------- masthead ----------
    title_f = font(SERIF, 56)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=title_f)
    d.text(((W - tw) / 2, 22), title, font=title_f, fill=INK)
    d.line([(MARGIN, 96), (W - MARGIN, 96)], fill=RULE, width=2)
    date_f = font(SANS_BOLD, 27)
    date = "FRIDAY  ·  27 NOVEMBER 2026"
    dw = d.textlength(date, font=date_f)
    d.text(((W - dw) / 2, 106), date, font=date_f, fill=ACCENT)
    sub_f = font(SANS, 18)
    sub = "Five stories from around the globe"
    sw = d.textlength(sub, font=sub_f)
    d.text(((W - sw) / 2, 142), sub, font=sub_f, fill=MUTED)
    d.line([(MARGIN, 172), (W - MARGIN, 172)], fill=RULE, width=2)

    # ---------- stories ----------
    # (kicker, headline, body, panel file)
    stories = [
        ("UNITED STATES",
         "Black Friday crowds brave the storm",
         "Shoppers return to the malls for the year's biggest sales day "
         "as a Thanksgiving storm leaves hundreds of thousands without "
         "power along the US East Coast.",
         "media-generation-panel1-blackfriday-0-15e68250-9128-4912-b680-66bbd63932ae.png"),
        ("MIDDLE EAST",
         "Trump backs Iraq's crackdown on militias",
         "The US president backs Baghdad's drive to assert state control, "
         "halt oil smuggling and bring all weapons under the state.",
         "media-generation-panel2-iraq-0-325ccfe1-0712-4702-9d17-faa0296cbf68.png"),
        ("EUROPE",
         "Eight dead on migrant boat off Canary Islands",
         "At least eight migrants are found dead as a boat carrying about "
         "100 people is rescued off Spain's Canary Islands, as arrivals "
         "hit a record high.",
         "media-generation-panel3-canary-rescue-0-70453347-4ac4-4b81-a3f4-616c34b5c8a3.webp"),
        ("MIDDLE EAST",
         "Hamas chief's son survives Gaza strike",
         "Izzeldeen al-Hayya and his family survive a dawn Israeli "
         "airstrike; several are wounded, Hamas says.",
         "media-generation-panel4-gaza-0-081a49b6-cea9-4c9a-a558-ff0631e977eb.png"),
        ("ASIA-PACIFIC",
         "New Zealand vote ends in deadlock",
         "The final election result leaves no clear winner, and a "
         "centrist newcomer holds the balance of power.",
         "media-generation-panel5-nzelection-0-f1548914-8e52-42f6-9580-9c180ed83962.png"),
    ]

    # lead story: image left, text right
    lead = stories[0]
    ly = 190
    lw, lh = 470, 252
    panel = fit_panel(os.path.join(PANELS, lead[3]), lw, lh)
    page.paste(panel, (MARGIN, ly))
    tx = MARGIN + lw + 18
    twidth = W - MARGIN - tx
    y = ly + 2
    kf = font(SANS_BOLD, 17)
    d.text((tx, y), lead[0], font=kf, fill=ACCENT)
    y += 26
    hf = font(SERIF, 31)
    for line in wrap(d, lead[1], hf, twidth):
        d.text((tx, y), line, font=hf, fill=INK)
        y += 38
    y += 6
    bf = font(SANS, 19)
    for line in wrap(d, lead[2], bf, twidth):
        d.text((tx, y), line, font=bf, fill=(40, 38, 34))
        y += 27

    # grid: 2 x 2
    gy = 468
    cell_w = (W - 2 * MARGIN - 16) // 2
    cell_h = 246
    row_gap = 14
    for i, st in enumerate(stories[1:]):
        col = i % 2
        row = i // 2
        cx0 = MARGIN + col * (cell_w + 16)
        cy0 = gy + row * (cell_h + row_gap)
        iw, ih = 196, cell_h
        panel = fit_panel(os.path.join(PANELS, st[3]), iw, ih)
        page.paste(panel, (cx0, cy0))
        tx = cx0 + iw + 12
        twidth = cx0 + cell_w - tx
        y = cy0 + 2
        kf = font(SANS_BOLD, 14)
        d.text((tx, y), st[0], font=kf, fill=ACCENT)
        y += 21
        hf = font(SERIF, 21)
        for line in wrap(d, st[1], hf, twidth):
            d.text((tx, y), line, font=hf, fill=INK)
            y += 26
        y += 4
        bf = font(SANS, 15)
        for line in wrap(d, st[2], bf, twidth):
            d.text((tx, y), line, font=bf, fill=(40, 38, 34))
            y += 20

    # ---------- footer ----------
    fy = 988
    d.line([(MARGIN, 976), (W - MARGIN, 976)], fill=RULE, width=1)
    ff = font(SANS, 15)
    foot = "Sources: Reuters  ·  Associated Press        27 NOVEMBER 2026"
    fw = d.textlength(foot, font=ff)
    d.text(((W - fw) / 2, fy), foot, font=ff, fill=MUTED)

    page.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
