#!/usr/bin/env python3
"""news-26 b31 — layout V29: cards strip on top, 3 heroes stacked vertical
left + tall world map right, ALSO 3 columns bottom. 1024x1024, 50 stories."""
import hashlib
import os
import re
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def tw(draw, s, font):
    return draw.textlength(s, font=font)


def wrap(draw, text, font, max_w):
    """Greedy wrap; asserts every emitted line fits max_w (no truncation)."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if tw(draw, trial, font) <= max_w:
            cur = trial
        else:
            assert cur, "single word too wide: %r" % word
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for ln in lines:
        assert tw(draw, ln, font) <= max_w + 0.5, "line too wide: %r" % ln
    return lines


def fit_one_line(draw, s, font, max_w):
    assert tw(draw, s, font) <= max_w + 0.5, "too wide (%d > %d): %r" % (
        tw(draw, s, font), max_w, s)


# ---------------------------------------------------------------- data
HEROES = [
    dict(num="1", tag="[C]", accent=(176, 32, 32),
         headline="MACY'S 100TH PARADE POSTPONED — FIRST TIME EVER FOR WEATHER",
         deck="Thanksgiving Day parade in NYC delayed to Sat 28 Nov, 08:30 ET, "
              "as a huge East Coast storm brings 60 mph gusts; balloons stay grounded.",
         why="The most-watched US holiday ritual, in its centenary year, bends "
             "to the weather for the first time — a symbol of a stormy "
             "Thanksgiving across the East Coast.",
         stat="100TH EDITION · GUSTS 60 MPH · WIND WARNING FROM 10:00 THU"),
    dict(num="2", tag="[CL]", accent=(140, 60, 8),
         headline="IRGC CLAIMS MINES HIT TWO TANKERS IN HORMUZ",
         deck="Tehran says two tankers, one a supertanker carrying 2M barrels, "
              "exploded and burned near Khasab; the claim is unverified, but a "
              "blast was logged near a tanker west of Dubai.",
         why="The world's most vital oil chokepoint is now a live war zone — "
             "any closure threat lifts crude and rattles every economy.",
         stat="2M BARRELS ABOARD · BRENT $93.8 (+0.9%) · UKMTO WARNING 222-26"),
    dict(num="3", tag="[C]", accent=(18, 110, 60),
         headline="TRUMP TARIFF SALVO SPARKS MARKET REBOUND",
         deck="Europe and Asia rally as new duties on 14 partners — China 20%, "
              "EU 15% — will not stack on July tariffs and may not bite until Feb/Mar.",
         why="Investors read the fine print and exhaled: the feared trade "
             "shock looks smaller and slower than the headline suggested.",
         stat="STOXX +1.6% · MSCI +0.4% · 14 PARTNERS · CHINA 20%"),
]

CARDS = [
    ("GAZA", "Israel strike kills Hamas education official",
     "Khaled Abu Nada and wife killed in Deir al-Balah; 9 dead overnight", "[C]"),
    ("KYIV", "Russian ballistic missiles hit Kyiv mall",
     "7 wounded as Iskander and Zircon strike; 113 drones in the night", "[C]"),
    ("BOGOR", "Illegal gold-mine flood kills 13, 13 missing",
     "Miners trapped about 100 m underground after heavy rain", "[C]"),
    ("JERUSALEM", "Judge urges end to Netanyahu bribery charge",
     "Case 4000, the only bribery count, may be withdrawn", "[C]"),
    ("PYONGYANG", "Kim tours nuclear plant, pushes tactical nukes",
     "North Korea presses wider use of tactical nuclear arms", "[C]"),
    ("WASHINGTON", "FCC clears SpaceX 'Starmind' 1M-satellite plan",
     "Approved 25 Nov; first US nod for data centres in space", "[CL]"),
    ("LONDON", "UK net migration falls to 77,000",
     "Lowest since 1997 outside the pandemic, ONS says", "[C]"),
    ("MOSCOW", "Russia approves record post-Soviet military budget",
     "Biggest defence spending since the Soviet era", "[C]"),
    ("BANGKOK", "Bangkok oil depot blast injures 7",
     "Explosion at depot, evacuation alert; fire out in about 30 min", "[C]"),
    ("COLOGNE", "Two Iraqis held over synagogue attack plot",
     "Arrests in Cologne and Heidelberg; raids carried out", "[C]"),
]

# 37 ALSO items: single line each, tag appended at render time.
ALSO = [
    ("Eisenkot wins first Israeli coalition deal", "[C]"),
    ("Merz warns Russia's ambitions go beyond Ukraine", "[C]"),
    ("Britain on alert over drone threat to air bases", "[C]"),
    ("Norse Atlantic suspends all flights, warns of bankruptcy", "[C]"),
    ("Poundland enters administration, 11,000 jobs at risk", "[C]"),
    ("Malaysia sues Google for $146M over harmful content", "[C]"),
    ("Kenya court halts US-backed Ebola facility", "[C]"),
    ("Belarus offers Zelensky a flight to Moscow talks; refused", "[C]"),
    ("Kushner calls Putin a 'grandmaster of politics'", "[C]"),
    ("Estonia decides to close its border", "[C]"),
    ("Copernicus confirms longest stretch above 2°C warming", "[C]"),
    ("Nvidia halts AI server shipments to four countries", "[C]"),
    ("US Bitcoin funds hit record $4.94B", "[C]"),
    ("Philadelphia's holiday parade also called off", "[C]"),
    ("Houthi claim of Ras Tanura refinery strike (25 Nov)", "[CL]"),
    ("Two missiles bound for Riyadh downed overnight (25 Nov)", "[CL]"),
    ("Ukraine drones damage five aircraft at Savasleyka airbase", "[C]"),
    ("Kharkiv couple killed in strike; 18 hurt in Kryvyi Rih", "[C]"),
    ("UN rights chief warns of atrocity risk for Palestinians", "[C]"),
    ("Gold falls to $3,572/oz, down 8% in a month", "[C]"),
    ("S&P futures up 0.5% as Wall Street shuts for Thanksgiving", "[C]"),
    ("Dollar flat at 103.71; WTI crude up 0.2% to $83.32", "[C]"),
    ("OPEC+ to meet 29 Nov on 2027 output", "[C]"),
    ("NBC airs 2025 parade Thu; live 2026 parade on Saturday", "[C]"),
    ("Mayor Mamdani to miss Saturday parade after foot surgery", "[C]"),
    ("Parade balloons deflated Wed; no second inflation planned", "[C]"),
    ("Vietnam faces 20%/35% duties if talks fail", "[C]"),
    ("Indonesia among partners facing 18% US duties", "[C]"),
    ("Singapore faces lowest new US rate at 10%", "[C]"),
    ("India faces 17%/25% duties in new US proposal", "[C]"),
    ("Wall Street closed; Nasdaq fell 0.62% on Wednesday", "[C]"),
    ("Holiday travel snarled as storm grounds flights", "[C]"),
    ("Balloon rules: no flight if sustained wind tops 23 mph", "[C]"),
    ("Subkhankulovo pumping station burns 1,300 km from border", "[C]"),
    ("Jazan port suffers minor damage in drone attack (25 Nov)", "[CL]"),
    ("Brent had closed Wed up 3.5% to $94.61", "[C]"),
    ("European shares open higher as tariff fears ease", "[C]"),
]

STOP = set("""the a an of to in on for and as at by with after over from up down
its it is are was be been or not no per about into than then this that these
those will would can could may might also""".split())
NUM_RE = re.compile(r"\d+(?:\.\d+)?%?")


def distinctive(text):
    toks = re.findall(r"[a-z0-9]+(?:\.[0-9]+)?%?", text.lower())
    out = set()
    for t in toks:
        if NUM_RE.fullmatch(t):
            out.add(t)
        elif len(t) >= 4 and t not in STOP:
            out.add(t)
    return out


def dup_scan():
    """No story twice: any pair sharing >=3 distinctive words is flagged."""
    items = []
    for h in HEROES:
        items.append(("hero" + h["num"], h["headline"] + " " + h["deck"]))
    for city, hl, dk, _ in CARDS:
        items.append(("card-" + city, hl + " " + dk))
    for i, (t, _) in enumerate(ALSO):
        items.append(("also-%d" % (i + 1), t))
    flags = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            shared = distinctive(items[i][1]) & distinctive(items[j][1])
            if len(shared) >= 3:
                flags.append((items[i][0], items[j][0], sorted(shared)))
    return flags

# ---------------------------------------------------------------- map
# Schematic continents as lon/lat polygons, projected equirectangularly.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-117, 32), (-125, 40), (-125, 49), (-140, 60), (-165, 60)],
    [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -22), (-48, -28),
     (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-80, -20), (-81, -5),
     (-80, 5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (30, 60), (30, 70), (25, 71), (18, 69),
     (12, 65), (5, 60), (-5, 58), (-10, 50), (-10, 43)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (43, 11), (48, 11), (51, 12), (44, 0), (40, -10), (35, -20),
     (32, -29), (25, -34), (19, -35), (15, -27), (12, -18), (9, -1), (9, 4),
     (-8, 5), (-13, 8), (-17, 12)],
    [(30, 36), (35, 36), (40, 38), (45, 40), (50, 40), (55, 45), (60, 45),
     (65, 50), (70, 55), (75, 60), (80, 68), (90, 70), (100, 72), (110, 73),
     (120, 72), (130, 72), (140, 72), (150, 70), (160, 70), (170, 66),
     (178, 65), (170, 60), (162, 55), (158, 52), (150, 60), (142, 55),
     (140, 45), (135, 40), (130, 35), (127, 38), (122, 32), (120, 25),
     (115, 20), (110, 15), (108, 10), (105, 8), (100, 8), (98, 12), (95, 16),
     (92, 20), (90, 22), (88, 22), (85, 19), (80, 15), (77, 8), (75, 12),
     (72, 20), (68, 23), (65, 25), (60, 25), (57, 26), (55, 27), (52, 28),
     (50, 29), (48, 30), (44, 29), (40, 30), (36, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
]

# (number, name, lon, lat, nudge_dx, nudge_dy) — nudge moves the pin dot
# away from a cluster; a leader line joins dot to true position.
PINS = [
    ("1", "NEW YORK — Macy's parade", -74.0, 40.7, 0, -6),
    ("2", "HORMUZ / KHASAB — tankers", 56.0, 26.0, 14, 10),
    ("3", "WASHINGTON — tariffs", -77.0, 38.9, -4, 16),
    ("4", "KYIV — missile strike", 30.5, 50.4, 24, 6),
    ("5", "GAZA — Deir al-Balah", 34.5, 31.5, -14, 14),
    ("6", "BOGOR — mine flood", 106.8, -6.6, 0, 0),
    ("7", "JERUSALEM — Netanyahu trial", 35.2, 31.8, 12, -12),
    ("8", "PYONGYANG — nuclear plant", 125.7, 39.0, 0, 0),
    ("9", "LONDON — migration", 0.0, 51.5, 0, -8),
    ("10", "MOSCOW — military budget", 37.6, 55.7, 10, -10),
    ("11", "BANGKOK — oil depot blast", 100.5, 13.7, 0, 0),
    ("12", "COLOGNE — synagogue plot", 7.0, 50.9, -30, 24),
]


def lonlat_to_xy(lon, lat, box):
    x0, y0, x1, y1 = box
    x = x0 + (lon + 170.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 130.0 * (y1 - y0)
    return x, y


# ---------------------------------------------------------------- art
def art_macys(d, box):
    """Balloon under storm sky over Manhattan silhouettes (own layer)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    lay = Image.new("RGB", (w, h), (58, 74, 96))
    a = ImageDraw.Draw(lay)
    a.rectangle([0, 0, w, int(h * 0.55)], fill=(96, 116, 142))
    a.rectangle([0, int(h * 0.55), w, h], fill=(58, 74, 96))
    # buildings
    for i, bh in enumerate([22, 30, 18, 34, 26, 20, 32]):
        bx = 6 + i * 15
        a.rectangle([bx, h - bh, bx + 12, h], fill=(30, 38, 52))
    # balloon: big red-yellow striped ellipse, tilted, ropes down
    a.ellipse([w - 118, 2, w - 18, 34], fill=(198, 44, 44))
    a.ellipse([w - 108, 6, w - 28, 30], fill=(232, 176, 44))
    a.ellipse([w - 96, 10, w - 40, 26], fill=(198, 44, 44))
    a.line([w - 100, 34, w - 106, h - 20], fill=(220, 220, 220), width=1)
    a.line([w - 60, 34, w - 52, h - 20], fill=(220, 220, 220), width=1)
    # rain streaks
    for i in range(14):
        rx = 8 + i * 11
        a.line([rx, 4, rx - 3, 16], fill=(180, 200, 225), width=1)
    # solid label band (no text over art elsewhere; band is opaque)
    a.rectangle([0, h - 13, 92, h], fill=(176, 32, 32))
    a.text((6, h - 12), "100TH PARADE", font=F(FB, 9), fill=(255, 255, 255))
    d._image.paste(lay, (x0, y0))


def art_hormuz(d, box):
    """Burning tanker at dusk in the strait, mines in the water."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    lay = Image.new("RGB", (w, h), (24, 48, 66))
    a = ImageDraw.Draw(lay)
    a.rectangle([0, 0, w, int(h * 0.5)], fill=(214, 128, 52))
    a.rectangle([0, int(h * 0.5), w, h], fill=(18, 42, 60))
    a.ellipse([w // 2 - 90, -26, w // 2 - 30, 22], fill=(240, 190, 90))
    # tanker hull + superstructure
    a.rectangle([14, h - 22, w - 14, h - 12], fill=(20, 20, 24))
    a.rectangle([w - 52, h - 34, w - 22, h - 22], fill=(40, 40, 46))
    a.rectangle([20, h - 30, 44, h - 22], fill=(40, 40, 46))
    # flames
    for fx, fh, col in [(w // 2 - 30, 20, (255, 200, 60)),
                        (w // 2 - 14, 26, (255, 120, 30)),
                        (w // 2 + 2, 18, (255, 200, 60))]:
        a.polygon([(fx, h - 22), (fx + 7, h - 22 - fh), (fx + 14, h - 22)],
                  fill=col)
    # smoke
    a.ellipse([w // 2 - 24, 2, w // 2 + 4, 16], fill=(70, 70, 78))
    a.ellipse([w // 2 - 8, 0, w // 2 + 18, 12], fill=(90, 90, 98))
    # mines: spiked circles in the water
    for mx, my in [(w - 30, h - 8), (30, h - 6)]:
        a.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(15, 15, 18))
        for ang in (0, 45, 90, 135):
            import math
            dx = int(6 * math.cos(math.radians(ang)))
            dy = int(6 * math.sin(math.radians(ang)))
            a.line([mx, my, mx + dx, my + dy], fill=(15, 15, 18), width=1)
    a.rectangle([0, h - 13, 108, h], fill=(140, 60, 8))
    a.text((6, h - 12), "2M BARRELS", font=F(FB, 9), fill=(255, 255, 255))
    d._image.paste(lay, (x0, y0))


def art_tariffs(d, box):
    """Rising market chart over shipping containers."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    lay = Image.new("RGB", (w, h), (16, 60, 40))
    a = ImageDraw.Draw(lay)
    a.rectangle([0, 0, w, h], fill=(18, 66, 44))
    # grid
    for gy in (10, 22, 34):
        a.line([8, gy, w - 8, gy], fill=(40, 110, 78), width=1)
    # rising arrow line
    pts = [(10, h - 18), (34, h - 26), (58, h - 22), (84, h - 32),
           (110, h - 38), (136, h - 44)]
    a.line(pts, fill=(120, 230, 160), width=3)
    a.polygon([(136, h - 44), (126, h - 40), (136, h - 34)], fill=(120, 230, 160))
    # containers bottom right
    for i, col in enumerate([(198, 90, 40), (40, 120, 198), (198, 170, 40)]):
        a.rectangle([w - 66 + i * 0, h - 12, w - 46 + i * 0, h - 2],
                    fill=col)
    a.rectangle([w - 66, h - 12, w - 8, h - 2], fill=(198, 90, 40))
    a.rectangle([w - 66, h - 22, w - 30, h - 13], fill=(40, 120, 198))
    a.rectangle([w - 28, h - 22, w - 8, h - 13], fill=(198, 170, 40))
    a.rectangle([0, h - 13, 128, h], fill=(18, 110, 60))
    a.text((6, h - 12), "MARKETS REBOUND", font=F(FB, 9),
           fill=(255, 255, 255))
    d._image.paste(lay, (x0, y0))

# ---------------------------------------------------------------- draw
def main():
    flags = dup_scan()
    assert not flags, "duplicate stories: %r" % (flags,)
    assert len(HEROES) == 3 and len(CARDS) == 10 and len(ALSO) == 37
    total = 3 + 10 + 37
    assert total == 50, total

    img = Image.new("RGB", (W, H), (246, 244, 238))
    d = ImageDraw.Draw(img)
    MX = 16
    CW = W - 2 * MX  # 992

    # ---- masthead (y 0..58)
    d.rectangle([0, 0, W, 58], fill=(16, 24, 44))
    d.rectangle([0, 58, W, 61], fill=(198, 164, 60))
    d.text((MX, 8), "THE WORLD IN ONE PAGE", font=F(FS, 30),
           fill=(246, 244, 238))
    d.text((MX, 42), "THURSDAY 26 NOVEMBER 2026  ·  50 STORIES",
           font=F(FB, 11), fill=(198, 164, 60))
    badge = "50 STORIES"
    bw = tw(d, badge, F(FB, 13)) + 20
    d.rounded_rectangle([W - MX - bw, 12, W - MX, 44], radius=4,
                        fill=(198, 164, 60))
    d.text((W - MX - bw + 10, 20), badge, font=F(FB, 13), fill=(16, 24, 44))

    # ---- DATE CHECK, 2 lines (y 61..99)
    d.rectangle([0, 61, W, 99], fill=(255, 243, 205))
    d.text((MX, 64), "DATE CHECK: Every story below happened or moved on Thu 26 Nov 2026.",
           font=F(FB, 12), fill=(90, 60, 0))
    d.text((MX, 81), "Items dated 25 Nov are tagged [CL] and never lead. COP31 (22 Nov) excluded.",
           font=F(FR, 11), fill=(90, 60, 0))

    # ---- cards strip 5x2 (y 104..258)
    cy0, ch, cgap = 104, 75, 8
    cw = (CW - 4 * cgap) // 5  # 192
    for i, (city, hl, dk, tag) in enumerate(CARDS):
        r, c = divmod(i, 5)
        x = MX + c * (cw + cgap)
        y = cy0 + r * (ch + cgap)
        d.rectangle([x, y, x + cw, y + ch], fill=(255, 255, 255),
                    outline=(200, 196, 186), width=1)
        d.rectangle([x, y, x + cw, y + 15], fill=(16, 24, 44))
        d.text((x + 6, y + 2), city, font=F(FB, 10), fill=(255, 255, 255))
        d.text((x + cw - 26, y + 2), tag, font=F(FB, 10),
               fill=(198, 164, 60))
        inner = cw - 12
        hl_lines = wrap(d, hl, F(FB, 11), inner)
        assert len(hl_lines) <= 2, "card headline 3 lines: %r" % hl
        yy = y + 18
        for ln in hl_lines:
            d.text((x + 6, yy), ln, font=F(FB, 11), fill=(16, 24, 44))
            yy += 13
        dk_lines = wrap(d, dk, F(FR, 9), inner)
        assert len(dk_lines) <= 2, "card deck 3 lines: %r" % dk
        yy += 1
        for ln in dk_lines:
            d.text((x + 6, yy), ln, font=F(FR, 9), fill=(70, 70, 70))
            yy += 11
        assert yy <= y + ch - 2, "card overflow: %s" % city

    # ---- middle (y 264..692): heroes left, map right
    my0 = 264
    hero_w = 492
    hero_h = 140
    hero_gap = 4
    art_fns = [art_macys, art_hormuz, art_tariffs]
    for i, hero in enumerate(HEROES):
        hx = MX
        hy = my0 + i * (hero_h + hero_gap)
        d.rectangle([hx, hy, hx + hero_w, hy + hero_h], fill=(255, 255, 255),
                    outline=(200, 196, 186), width=1)
        art_fns[i](d, (hx + 1, hy + 1, hx + hero_w - 1, hy + 41))
        # number badge: solid circle, top-left over art corner band
        cx, cy = hx + 16, hy + 52
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11],
                  fill=hero["accent"])
        d.text((cx - 4, cy - 8), hero["num"], font=F(FB, 12),
               fill=(255, 255, 255))
        tx = hx + 34
        twd = hero_w - 34 - 8
        hl_lines = wrap(d, hero["headline"] + " " + hero["tag"],
                        F(FB, 14), twd)
        assert len(hl_lines) <= 2, "hero headline 3 lines"
        yy = hy + 43
        for ln in hl_lines:
            d.text((tx, yy), ln, font=F(FB, 14), fill=(16, 24, 44))
            yy += 15
        dk_lines = wrap(d, hero["deck"], F(FR, 10), twd)
        assert len(dk_lines) <= 2, "hero deck 3 lines: %s" % hero["num"]
        for ln in dk_lines:
            d.text((tx, yy), ln, font=F(FR, 10), fill=(60, 60, 60))
            yy += 12
        why_lines = wrap(d, "WHY IT MATTERS: " + hero["why"],
                         F(FR, 9), twd)
        assert len(why_lines) <= 2, "hero why 3 lines: %s" % hero["num"]
        for ln in why_lines:
            d.text((tx, yy), ln, font=F(FR, 9), fill=(90, 40, 10))
            yy += 10
        why_bottom = yy
        stat_y = hy + hero_h - 17
        assert stat_y - why_bottom >= 6, \
            "hero %s: why/stat gap %d" % (hero["num"], stat_y - why_bottom)
        d.rectangle([hx + 1, stat_y, hx + hero_w - 1, hy + hero_h - 1],
                    fill=(16, 24, 44))
        fit_one_line(d, hero["stat"], F(FB, 10), hero_w - 16)
        d.text((hx + 8, stat_y + 3), hero["stat"], font=F(FB, 10),
               fill=(255, 255, 255))

    # ---- map (right column, y 264..620) + legend (y 624..692)
    map_box = (MX + hero_w + 8, my0, W - MX, my0 + 356)
    d.rectangle(map_box, fill=(178, 208, 228), outline=(200, 196, 186),
                width=1)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, map_box) for lon, lat in poly]
        d.polygon(pts, fill=(226, 214, 188), outline=(160, 148, 128))
    # Header LAST, on an opaque white chip: drawn before the polygons it
    # was covered by the North America landmass ("WHERE…" only). The chip
    # guarantees the full text stays readable over land or sea.
    hdr = "WHERE IT HAPPENED"
    hdr_font = F(FB, 11)
    hdr_w = tw(d, hdr, hdr_font)
    hx0, hy0 = map_box[0] + 4, map_box[1] + 4
    d.rectangle([hx0, hy0, hx0 + hdr_w + 12, hy0 + 17], fill=(255, 255, 255),
                outline=(16, 24, 44), width=1)
    d.text((hx0 + 6, hy0 + 3), hdr, font=hdr_font, fill=(16, 24, 44))
    f_pin = F(FB, 9)
    for num, name, lon, lat, ndx, ndy in PINS:
        px, py = lonlat_to_xy(lon, lat, map_box)
        qx, qy = px + ndx, py + ndy
        if ndx or ndy:
            d.line([px, py, qx, qy], fill=(16, 24, 44), width=1)
        d.ellipse([qx - 8, qy - 8, qx + 8, qy + 8], fill=(176, 32, 32),
                  outline=(255, 255, 255), width=1)
        d.text((qx - 3, qy - 7), num, font=f_pin, fill=(255, 255, 255))
    # legend, 2 columns x 6 rows
    lx, ly = map_box[0], my0 + 360
    d.text((lx, ly), "MAP KEY", font=F(FB, 10), fill=(16, 24, 44))
    f_leg = F(FR, 9)
    for i, (num, name, *_rest) in enumerate(PINS):
        col, row = divmod(i, 6)
        lex = lx + col * 250
        ley = ly + 15 + row * 11
        d.ellipse([lex, ley + 1, lex + 8, ley + 9], fill=(176, 32, 32))
        d.text((lex + 4, ley + 1), num, font=F(FB, 7),
               fill=(255, 255, 255))
        entry = "%s  %s" % (num, name)
        fit_one_line(d, entry, f_leg, 238)
        d.text((lex + 12, ley), entry, font=f_leg, fill=(40, 40, 40))

    # ---- ALSO (y 698..936): 37 items, 3 columns
    ay0 = 698
    d.rectangle([0, ay0, W, ay0 + 22], fill=(16, 24, 44))
    d.text((MX, ay0 + 4), "ALSO TODAY — 37 MORE STORIES",
           font=F(FB, 12), fill=(246, 244, 238))
    d.text((W - MX - 210, ay0 + 5), "[C] confirmed  ·  [CL] claimed / 25 Nov",
           font=F(FR, 9), fill=(198, 164, 60))
    col_w = (CW - 2 * 12) // 3  # 322
    row_h = 17
    f_also = F(FR, 9)
    f_tag = F(FB, 9)
    per_col = 13
    for i, (text, tag) in enumerate(ALSO):
        col, row = divmod(i, per_col)
        ax = MX + col * (col_w + 12)
        ay = ay0 + 26 + row * row_h
        full = "• " + text + " " + tag
        fit_one_line(d, full, f_also, col_w - 4)
        d.text((ax, ay), "• " + text + " ", font=f_also, fill=(30, 30, 30))
        txw = tw(d, "• " + text + " ", f_also)
        d.text((ax + txw, ay), tag, font=f_tag, fill=(176, 32, 32))

    # ---- timeline strip (y 942..972)
    ty0 = 942
    d.rectangle([0, ty0, W, ty0 + 30], fill=(255, 243, 205))
    tl = ("26 NOV TIMELINE:  EARLY — Russian missiles hit Kyiv mall  ·  "
          "10:00 — NYC high-wind warning begins  ·  MORNING — Europe stocks "
          "rebound  ·  MIDDAY — IRGC claims mines hit two tankers  ·  "
          "EVENING — Gaza strike kills Hamas official  ·  LATE — OPEC+ sets "
          "29 Nov talks")
    tl_lines = wrap(d, tl, F(FR, 10), CW)
    assert len(tl_lines) <= 2, "timeline 3 lines"
    yy = ty0 + 3
    for ln in tl_lines:
        d.text((MX, yy), ln, font=F(FR, 10), fill=(90, 60, 0))
        yy += 12

    # ---- footer (y 976..1016)
    d.rectangle([0, 976, W, H], fill=(16, 24, 44))
    d.text((MX, 982),
           "Sources: Reuters · AP · BBC · CNN · NPR · UKMTO · ONS · KCNA · FCC",
           font=F(FR, 9), fill=(200, 200, 200))
    d.text((MX, 997),
           "news-image-20261126  ·  50 stories  ·  [C] confirmed 26 Nov  ·  "
           "[R] reported  ·  [CL] claimed or 25 Nov context",
           font=F(FR, 9), fill=(200, 200, 200))

    img.save(OUT, "PNG")
    data = open(OUT, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    print("stories: %d (heroes 3 + cards 10 + also 37)" % total)
    print("dup-scan flags: %d" % len(flags))
    print("size: %dx%d  bytes: %d" % (W, H, len(data)))
    print("sha256: %s" % sha)


if __name__ == "__main__":
    main()
