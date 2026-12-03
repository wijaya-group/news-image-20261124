#!/usr/bin/env python3
"""COPPER EDITION - news-image-20261124, round 4 rebuild.

Draws a 1024x1024 broadsheet that sums up Tuesday 24 November 2026 in
38 verified international stories. Warm metallic broadsheet: terracotta /
copper masthead, cream paper, dark-brown serif display type, gold rules.
No teal, no navy anywhere.

All art is drawn in code (Pillow). No network, no timestamps, no random
numbers: two runs produce byte-identical PNGs.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER    = (247, 239, 221)   # cream paper
PAPER2   = (242, 231, 205)   # slightly deeper cream for panels
COPPER   = (176, 84, 44)     # terracotta / copper masthead
COPPER_D = (143, 60, 30)     # deep copper
INK      = (59, 35, 20)      # dark brown display ink
INK_SOFT = (94, 64, 40)
GOLD     = (200, 155, 60)
GOLD_L   = (224, 186, 96)
RED      = (158, 43, 30)     # kicker red
GREEN    = (46, 125, 50)
AMBER    = (176, 124, 18)
GREY     = (110, 100, 88)
LINE     = (196, 168, 120)   # hairlines on cream
WHITE    = (255, 252, 244)
SEA_DUSK = (96, 66, 44)      # warm dark sea
SUN      = (232, 140, 40)

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/dejavu"
def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)

SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SANS    = lambda s: F("DejaVuSans.ttf", s)
SANS_B  = lambda s: F("DejaVuSans-Bold.ttf", s)
SANS_O  = lambda s: F("DejaVuSans.ttf", s)   # no oblique/italic DejaVu on this box

# ---------------------------------------------------------------- text tools
def text_w(draw, s, font):
    return draw.textlength(s, font=font)

def wrap(draw, s, font, maxw):
    """Greedy word wrap; returns list of lines, each <= maxw."""
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def draw_wrapped(draw, lines, x, y, font, fill, leading=None):
    if leading is None:
        leading = font.size + 3
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y

def fit_lines(draw, s, font, maxw, max_lines, what):
    lines = wrap(draw, s, font, maxw)
    assert len(lines) <= max_lines, f"{what}: {len(lines)} lines > {max_lines}: {s!r}"
    return lines

# ---------------------------------------------------------------- badges
BADGE_FILL = {
    "CONFIRMED": GREEN,
    "REPORTED": AMBER,
    "OFFICIAL": INK,
    "CLAIM": (196, 92, 20),
    "ONGOING": GREY,
    "DENIAL": RED,
}

def badge(draw, x, y, label, font=None, h=15):
    """Small pill badge; returns width used."""
    font = font or SANS_B(9)
    w = int(draw.textlength(label, font=font)) + 12
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2,
                           fill=BADGE_FILL[label])
    draw.text((x + 6, y + 2), label, font=font, fill=WHITE)
    return w

# ---------------------------------------------------------------- stories
# badge: CONFIRMED / REPORTED / OFFICIAL / CLAIM / ONGOING / DENIAL
LEADS = [
    dict(n=1, tag="SILICON VALLEY - AMERICAS - MARKETS", region="AMERICAS",
         headline="Huang is back - Nvidia soars 31.5%",
         summary="Huang returns as CEO; shares jump 31.5%, adding $952bn in a day. Nasdaq +6.5%.",
         source="Reuters", badge="CONFIRMED", art="nvidia",
         lon=-122.0, lat=37.4),
    dict(n=2, tag="TEHRAN - MIDDLE EAST - SECURITY", region="MIDDLE EAST",
         headline="Iran vows to break the US blockade",
         summary="Tehran vows 'every means' to break the blockade; Trump dares its tankers.",
         source="CBS News", badge="REPORTED", art="iran",
         lon=51.4, lat=35.7),
    dict(n=3, tag="GULF OF FINLAND - EUROPE - WAR", region="EUROPE",
         headline="Ukraine defends its far-flung strikes",
         summary="Zelenskiy confirms the Finland strike; defends the Libya sinking. Two Libyans die.",
         source="Reuters", badge="CONFIRMED", art="ukraine",
         lon=24.5, lat=59.8),
]

MEDIUMS = [
    dict(n=4, tag="DYMER, UKRAINE - WAR", region="EUROPE",
         headline="Dymer toll rises to 11",
         summary="A drone flattened a Kyiv block; a boy, 7, is pulled out alive.",
         source="Reuters", badge="CONFIRMED", art="dymer",
         lon=30.4, lat=50.8),
    dict(n=5, tag="WEST BANK - CONFLICT", region="MIDDLE EAST",
         headline="Eisenkot: 'Jewish terrorism'",
         summary="Eisenkot condemns overnight arson near Ramallah.",
         source="Reuters", badge="REPORTED", art="eisenkot",
         lon=35.2, lat=31.9),
    dict(n=6, tag="SHANGHAI - POLITICS", region="ASIA",
         headline="China probes Politburo member",
         summary="Shanghai chief Chen Jining probed in a graft crackdown.",
         source="Reuters", badge="OFFICIAL", art="chen",
         lon=121.5, lat=31.2),
    dict(n=7, tag="NEW YORK - TECH", region="AMERICAS",
         headline="Huawei convicted in US trial",
         summary="A US jury convicts the firm over its Iran business.",
         source="Reuters", badge="CONFIRMED", art="huawei",
         lon=-74.0, lat=40.7),
    dict(n=8, tag="WASHINGTON - CYBER", region="AMERICAS",
         headline="CIA and spy office hacked",
         summary="CIA and ODNI systems breached; FBI probes its crime database too.",
         source="New York Times", badge="REPORTED", art="cia",
         lon=-77.0, lat=38.9),
    dict(n=9, tag="RIYADH - SECURITY", region="MIDDLE EAST",
         headline="Riyadh tower hit again",
         summary="Houthis strike the PIF tower again; 11 hurt.",
         source="Arab News", badge="REPORTED", art="houthis",
         lon=46.7, lat=24.7),
    dict(n=10, tag="MADRID - SPORT", region="EUROPE",
         headline="Real Madrid roar back 5-1",
         summary="Mbappe scores twice in a five-goal comeback over PSV.",
         source="Reuters", badge="CONFIRMED", art="madrid",
         lon=-3.7, lat=40.4),
    dict(n=11, tag="LONDON - CLIMATE", region="EUROPE",
         headline="UK heat deaths hit record 5,258",
         summary="Summer heat killed 5,258 in England - a record since 2016.",
         source="Reuters", badge="OFFICIAL", art="heat",
         lon=-0.1, lat=51.5),
]

# one-liners: (n, text, source, badge, region, lon, lat, dx, dy)
ALSO = [
    (12, "US confidence 103.3", "Reuters", "REPORTED", "AMERICAS", -77.0, 38.9, 14, 10),
    (13, "Mexico tries El Chapo at home", "Reuters", "REPORTED", "AMERICAS", -99.1, 19.4, 0, 0),
    (14, "Zambia treason charge", "Reuters", "REPORTED", "AFRICA", 28.3, -15.4, 0, 0),
    (15, "Seoul scrambles jets", "Reuters", "REPORTED", "ASIA", 127.0, 37.5, 0, 0),
    (16, "Solomon Is. swaps China pact", "Reuters", "REPORTED", "OCEANIA", 160.0, -9.4, 0, 0),
    (17, "US blacklists Alibaba unit", "Reuters", "OFFICIAL", "AMERICAS", -77.0, 38.9, -16, -12),
    (18, "US eyes Iran ship hacks", "WSJ", "REPORTED", "MIDDLE EAST", 56.3, 26.6, 0, 0),
    (19, "Gaza strikes kill 7", "Reuters", "REPORTED", "MIDDLE EAST", 34.5, 31.5, 0, 0),
    (20, "Serbia school shooting, 2 hurt", "Anadolu", "REPORTED", "EUROPE", 20.5, 44.8, 0, 0),
    (21, "Sudan defectors join army", "Anadolu", "REPORTED", "AFRICA", 32.5, 15.6, 0, 0),
    (22, "MSF halts South Sudan work", "MSF", "OFFICIAL", "AFRICA", 31.6, 4.85, 0, 0),
    (23, "China extends mineral pause", "SCMP", "REPORTED", "ASIA", 116.4, 39.9, 0, 0),
    (24, "Amnesty: UN act on Ethiopia", "Amnesty Intl", "REPORTED", "AFRICA", 38.7, 9.0, 0, 0),
    (25, "36 Kuiper satellites launched", "Bloomberg", "CONFIRMED", "WORLD", -52.8, 5.2, 0, 0),
    (26, "Sanofi buys Insmed, $41BN", "WSJ", "OFFICIAL", "EUROPE", 2.35, 48.85, 0, 0),
    (27, "Bangladesh: 481 factories shut", "Reuters", "REPORTED", "ASIA", 90.4, 23.8, 0, 0),
    (28, "Gavi buys 1.5M Ebola doses", "Gavi", "OFFICIAL", "AFRICA", 29.5, 1.8, 0, 0),
    (29, "Leak: 490,000 Russian war dead", "Euronews", "REPORTED", "EUROPE", 37.6, 55.75, 0, 0),
    (30, "Gaza meningitis: 533 cases", "Anadolu", "OFFICIAL", "MIDDLE EAST", 34.5, 31.5, 16, 12),
    (31, "Merz approval 11%, record low", "Forsa", "OFFICIAL", "EUROPE", 13.4, 52.5, 0, 0),
    (32, "Sarkozy, Bruni face trial", "Reuters", "CONFIRMED", "EUROPE", 2.35, 48.85, 16, -12),
    (33, "Microsoft 'Code Red' alert", "Reuters", "REPORTED", "AMERICAS", -122.1, 47.7, 0, 0),
    (34, "Senegal AFCON title restored", "Reuters", "CONFIRMED", "AFRICA", -17.4, 14.7, 0, 0),
    (35, "Ebola teams trapped in Ituri", "UN News", "OFFICIAL", "AFRICA", 29.5, 1.8, 16, -10),
    (36, "Pakistan's first astronaut flies", "Xinhua", "REPORTED", "ASIA", 98.5, 41.0, 0, 0),
    (37, "Russian drone enters Poland", "Reuters", "CONFIRMED", "EUROPE", 23.5, 51.1, 0, 0),
    (38, "Hanoi blast kills 6", "AP", "CONFIRMED", "ASIA", 105.85, 21.0, 0, 0),
]

NUMBERS = [
    ("+31.5%", "NVIDIA SHARES, ONE DAY"),
    ("$952BN", "VALUE ADDED BY NVIDIA"),
    ("11", "KILLED IN DYMER, UKRAINE"),
    ("103.3", "US CONSUMER CONFIDENCE"),
    ("36", "SATELLITES FOR KUIPER"),
    ("490,000", "RUSSIAN WAR DEAD, LEAKED"),
]

TIMELINE = [
    ("EARLY", "Sanofi $41BN deal"),
    ("MORNING", "UK heat toll 5,258"),
    ("MIDDAY", "US confidence 103.3"),
    ("AFTERNOON", "Gavi Ebola doses"),
    ("EVENING", "Real Madrid 5-1"),
    ("LATE", "Zelenskiy ship strike"),
]

REGIONS = ["EUROPE", "MIDDLE EAST", "AFRICA", "ASIA", "AMERICAS", "OCEANIA", "WORLD"]
REGION_FILL = {
    "EUROPE": (143, 60, 30), "MIDDLE EAST": (120, 72, 32),
    "AFRICA": (46, 125, 50), "ASIA": (158, 43, 30),
    "AMERICAS": (176, 124, 18), "OCEANIA": (120, 72, 32),
    "WORLD": (94, 64, 40),
}

# ---------------------------------------------------------------- map data
# Rough continent outlines as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    # North America
    [(-168,66),(-165,60),(-158,58),(-152,60),(-140,60),(-135,58),(-130,54),(-125,49),(-124,42),(-120,34),(-114,29),(-110,24),(-105,20),(-97,16),(-94,17),(-90,14),(-86,12),(-83,9),(-79,9),(-81,13),(-83,15),(-87,16),(-90,21),(-91,19),(-97,26),(-93,30),(-89,30),(-84,30),(-81,25),(-80,32),(-76,35),(-75,38),(-74,40),(-70,42),(-68,44),(-65,44),(-60,47),(-55,47),(-60,50),(-65,50),(-55,52),(-60,55),(-65,58),(-68,58),(-78,62),(-85,66),(-92,66),(-95,69),(-110,68),(-125,70),(-140,70),(-155,71),(-165,68)],
    # South America
    [(-79,9),(-77,4),(-80,-3),(-81,-6),(-77,-12),(-72,-18),(-70,-23),(-70,-30),(-72,-37),(-73,-44),(-74,-50),(-70,-54),(-66,-55),(-65,-50),(-62,-45),(-58,-38),(-57,-30),(-52,-28),(-48,-27),(-41,-23),(-39,-17),(-35,-9),(-35,-6),(-38,-3),(-43,-2),(-50,0),(-53,4),(-58,6),(-62,9),(-68,11),(-72,12),(-76,10),(-79,9)],
    # Africa
    [(-17,15),(-17,21),(-15,27),(-10,31),(-6,33),(-1,35),(3,37),(10,37),(11,34),(15,32),(19,31),(25,32),(30,31),(32,31),(35,28),(37,22),(39,18),(40,15),(43,12),(48,11),(51,11),(51,7),(48,3),(44,-1),(41,-4),(40,-10),(40,-15),(36,-18),(35,-22),(32,-26),(31,-29),(28,-33),(20,-35),(17,-32),(15,-27),(13,-18),(12,-12),(13,-8),(12,-4),(9,0),(9,4),(6,4),(4,6),(-2,5),(-8,5),(-13,8),(-17,12)],
    # Eurasia
    [(-10,36),(-9,38),(-9,43),(-2,44),(-1,46),(-4,48),(-2,49),(0,50),(3,52),(5,53),(8,55),(8,57),(10,58),(12,56),(18,56),(21,55),(24,58),(21,60),(24,62),(28,64),(30,66),(32,68),(40,68),(50,69),(60,69),(68,70),(75,72),(85,74),(100,76),(110,74),(120,73),(130,72),(140,72),(150,70),(160,70),(170,67),(178,66),(178,64),(170,60),(162,60),(158,56),(156,52),(150,60),(142,55),(140,50),(135,45),(132,43),(128,38),(127,35),(122,38),(120,32),(122,28),(118,25),(110,21),(108,18),(105,10),(103,8),(100,7),(98,10),(97,15),(94,17),(92,21),(89,22),(86,20),(82,17),(80,13),(77,8),(75,12),(72,20),(68,23),(66,25),(62,25),(58,26),(56,27),(54,27),(52,28),(50,29),(48,30),(48,26),(51,24),(55,25),(57,26),(59,22),(58,20),(55,17),(52,15),(48,14),(44,13),(42,15),(40,15),(39,20),(37,24),(35,29),(34,31),(35,36),(33,36),(30,36),(27,37),(23,36),(22,37),(19,40),(16,40),(12,42),(10,44),(8,44),(4,43),(0,40),(-2,37),(-6,36),(-9,37)],
    # Australia
    [(114,-22),(114,-30),(115,-35),(118,-35),(124,-33),(129,-32),(132,-32),(135,-35),(137,-35),(140,-38),(145,-38),(150,-37),(153,-32),(153,-27),(150,-23),(146,-19),(142,-15),(142,-11),(140,-18),(136,-15),(135,-12),(132,-12),(130,-13),(126,-14),(122,-17),(118,-20),(114,-22)],
    # United Kingdom
    [(-5,50),(-3,53),(-5,56),(-2,58),(0,53),(-1,51)],
    # Japan
    [(130,31),(132,33),(135,34),(138,35),(140,37),(141,39),(143,42),(145,44),(142,44),(140,41),(138,38),(136,36),(133,34)],
    # SE Asia mainland
    [(95,5),(98,8),(100,10),(102,12),(105,9),(107,11),(109,13),(109,16),(106,20),(104,21),(100,21),(98,16),(97,12),(95,8)],
    # Borneo / Sumatra / New Guinea / NZ (small blobs)
    [(109,1),(113,4),(117,6),(119,1),(117,-2),(113,-3),(110,-2),(109,0)],
    [(95,5),(98,3),(100,0),(103,-3),(105,-5),(104,-3),(101,0),(98,3)],
    [(131,-1),(136,-2),(141,-3),(146,-6),(147,-9),(143,-8),(138,-7),(134,-4),(131,-1)],
    [(167,-45),(170,-42),(174,-38),(176,-38),(178,-38),(176,-40),(174,-42),(170,-45),(167,-47)],
]

# pin nudges (pixels) for the dense Europe / Middle East cluster
PIN_NUDGE = {
    3: (16, -10), 4: (12, -12), 5: (12, 8), 10: (-8, 10), 11: (-2, -10),
    20: (16, 6), 26: (2, -14), 29: (14, 2), 31: (14, -10), 32: (18, -14),
    37: (18, -12), 19: (-12, 8), 30: (16, 14), 2: (8, 8), 9: (10, 6),
    6: (8, 8), 23: (10, -8), 36: (10, 6),
}

# ---------------------------------------------------------------- art scenes
def sky_band(d, x, y, w, h, top, bot):
    """Vertical warm gradient built from horizontal strips."""
    steps = 24
    for i in range(steps):
        t = i / max(1, steps - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.rectangle([x, y + i * h // steps, x + w, y + (i + 1) * h // steps], fill=c)

def sun_disc(d, cx, cy, r, fill=SUN):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    d.ellipse([cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5], outline=(240, 190, 110), width=2)

def waves(d, x, y, w, n, color, amp=3, gap=9):
    for i in range(n):
        yy = y + i * gap
        d.arc([x + 4, yy - amp, x + w // 3, yy + amp], 200, 340, fill=color, width=2)
        d.arc([x + w // 3, yy - amp, x + 2 * w // 3, yy + amp], 200, 340, fill=color, width=2)
        d.arc([x + 2 * w // 3, yy - amp, x + w - 4, yy + amp], 200, 340, fill=color, width=2)

def figures(d, x, y, scale=1.0, suit=(59, 35, 20)):
    """Two tiny trader figures: head + torso + legs."""
    for k, fx in enumerate([x, x + 16 * scale]):
        d.ellipse([fx, y, fx + 7 * scale, y + 7 * scale], fill=suit)
        d.rectangle([fx - 1, y + 8 * scale, fx + 8 * scale, y + 20 * scale], fill=suit)
        d.line([fx + 1, y + 20 * scale, fx - 2, y + 30 * scale], fill=suit, width=2)
        d.line([fx + 6, y + 20 * scale, fx + 9, y + 30 * scale], fill=suit, width=2)
        if k == 0:
            d.line([fx + 7 * scale, y + 10 * scale, fx + 14 * scale, y + 4 * scale], fill=suit, width=2)

def art_nvidia(d, x, y, w, h):
    sky_band(d, x, y, w, h, (246, 214, 150), (214, 158, 92))
    # fab floor: clean-room panels
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(120, 72, 32))
    for i in range(5):
        d.line([x + i * w // 5, y + h * 0.62, x + i * w // 5, y + h], fill=(150, 100, 55), width=1)
    # wafer + chip
    cx, cy, r = x + w * 0.30, y + h * 0.38, int(h * 0.26)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 225, 160), outline=(120, 72, 32), width=3)
    for i in range(-2, 3):
        d.line([cx - r + 6, cy + i * r // 3, cx + r - 6, cy + i * r // 3], fill=(200, 155, 60), width=1)
        d.line([cx + i * r // 3, cy - r + 6, cx + i * r // 3, cy + r - 6], fill=(200, 155, 60), width=1)
    d.rectangle([cx - 13, cy - 13, cx + 13, cy + 13], fill=(59, 35, 20))
    d.rectangle([cx - 6, cy - 6, cx + 6, cy + 6], fill=(46, 125, 50))
    # rising chart with candlesticks
    pts = [(x + w * 0.52, y + h * 0.78), (x + w * 0.62, y + h * 0.66),
           (x + w * 0.72, y + h * 0.70), (x + w * 0.82, y + h * 0.50),
           (x + w * 0.94, y + h * 0.30)]
    d.line(pts, fill=GREEN, width=4)
    for (px, py) in pts[1:-1]:
        d.rectangle([px - 3, py - 8, px + 3, py + 8], fill=GREEN)
    d.polygon([(x + w * 0.94, y + h * 0.30), (x + w * 0.90, y + h * 0.38),
               (x + w * 0.98, y + h * 0.38)], fill=GREEN)
    # traders on the floor
    figures(d, x + w * 0.58, y + h * 0.82, scale=0.9)
    # ticker strip
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(59, 35, 20))
    d.text((x + 6, y + h - 11), "NVDA +31.5%  NASDAQ +6.5%", font=SANS_B(8), fill=(250, 225, 160))

def art_iran(d, x, y, w, h):
    sky_band(d, x, y, w, h * 0.55, (240, 178, 110), (214, 130, 70))
    sun_disc(d, x + w * 0.82, y + h * 0.30, int(h * 0.13))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=SEA_DUSK)
    # tanker: hull + containers + bridge
    tx, ty = x + w * 0.10, y + h * 0.60
    d.polygon([(tx, ty), (tx + w * 0.52, ty), (tx + w * 0.46, ty + h * 0.16),
               (tx + w * 0.04, ty + h * 0.16)], fill=(59, 35, 20))
    for i, c in enumerate([(176, 84, 44), (200, 155, 60), (46, 125, 50), (158, 43, 30)]):
        d.rectangle([tx + 8 + i * 22, ty - 16, tx + 26 + i * 22, ty - 2], fill=c)
    d.rectangle([tx + w * 0.40, ty - 26, tx + w * 0.50, ty - 2], fill=(247, 239, 221))
    # warship silhouette behind, to the right
    wx, wy = x + w * 0.62, y + h * 0.66
    d.polygon([(wx, wy), (wx + w * 0.30, wy), (wx + w * 0.26, wy + h * 0.10),
               (wx + w * 0.03, wy + h * 0.10)], fill=(40, 28, 22))
    d.rectangle([wx + w * 0.10, wy - 14, wx + w * 0.16, wy], fill=(40, 28, 22))
    d.line([wx + w * 0.13, wy - 26, wx + w * 0.13, wy - 14], fill=(40, 28, 22), width=2)
    waves(d, x + 4, y + h * 0.82, w - 8, 2, (224, 186, 96))
    d.text((x + w * 0.34, y + 4), "STRAIT OF HORMUZ", font=SANS_B(8), fill=(255, 252, 244))

def art_ukraine(d, x, y, w, h):
    sky_band(d, x, y, w, h * 0.60, (226, 205, 170), (190, 158, 118))
    # harbour cranes: thick mast, horizontal jib, hanging hook cable
    for kx in (0.10, 0.32, 0.54):
        cx = x + w * kx
        d.line([cx, y + h * 0.14, cx, y + h * 0.58], fill=(94, 64, 40), width=5)
        d.line([cx - 6, y + h * 0.14, cx + w * 0.20, y + h * 0.14], fill=(94, 64, 40), width=4)
        d.line([cx + w * 0.18, y + h * 0.14, cx + w * 0.18, y + h * 0.30], fill=(94, 64, 40), width=2)
        d.rectangle([cx + w * 0.18 - 4, y + h * 0.30, cx + w * 0.18 + 4, y + h * 0.30 + 7],
                    fill=(59, 35, 20))
    # smoke plumes
    for sx, sr in ((0.72, 12), (0.84, 16)):
        for i in range(3):
            d.ellipse([x + w * sx - sr + i * 4, y + h * 0.10 + i * 8,
                       x + w * sx + sr - i * 4, y + h * 0.10 + i * 8 + sr * 2],
                      fill=(150, 138, 122))
    # explosion flash
    ex, ey = x + w * 0.80, y + h * 0.42
    d.polygon([(ex, ey - 14), (ex + 6, ey - 4), (ex + 14, ey), (ex + 5, ey + 5),
               (ex + 2, ey + 14), (ex - 4, ey + 5), (ex - 13, ey + 2),
               (ex - 6, ey - 5)], fill=(232, 140, 40))
    # sea + cargo ship
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(120, 96, 70))
    sx, sy = x + w * 0.12, y + h * 0.66
    d.polygon([(sx, sy), (sx + w * 0.44, sy), (sx + w * 0.40, sy + h * 0.14),
               (sx + w * 0.03, sy + h * 0.14)], fill=(59, 35, 20))
    d.rectangle([sx + w * 0.30, sy - 16, sx + w * 0.38, sy], fill=(247, 239, 221))
    # drone above the ship
    dx, dy = x + w * 0.55, y + h * 0.30
    d.ellipse([dx - 5, dy - 3, dx + 5, dy + 3], fill=(40, 28, 22))
    for ox, oy in ((-12, -6), (12, -6), (-12, 6), (12, 6)):
        d.line([dx, dy, dx + ox, dy + oy], fill=(40, 28, 22), width=2)
        d.ellipse([dx + ox - 4, dy + oy - 2, dx + ox + 4, dy + oy + 2],
                  outline=(40, 28, 22), width=2)
    d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(232, 60, 40))
    waves(d, x + 4, y + h * 0.86, w - 8, 2, (224, 186, 96))

def art_dymer(d, x, y, w, h):
    sky_band(d, x, y, w, h, (246, 220, 168), (220, 182, 128))
    # apartment block, damaged corner
    bx, by = x + w * 0.10, y + h * 0.18
    d.rectangle([bx, by, bx + w * 0.42, y + h * 0.88], fill=(176, 130, 88))
    d.polygon([(bx + w * 0.42, by), (bx + w * 0.55, by + h * 0.20),
               (bx + w * 0.42, by + h * 0.30)], fill=(94, 64, 40))
    for r in range(3):
        for c in range(3):
            wx0 = bx + 6 + c * 22
            wy0 = by + 8 + r * 20
            d.rectangle([wx0, wy0, wx0 + 14, wy0 + 12], fill=(250, 225, 160),
                        outline=(120, 72, 32))
    # rescue crane + beam of light
    d.line([x + w * 0.62, y + h * 0.10, x + w * 0.62, y + h * 0.80], fill=(120, 72, 32), width=4)
    d.line([x + w * 0.62, y + h * 0.10, x + w * 0.88, y + h * 0.18], fill=(120, 72, 32), width=3)
    d.line([x + w * 0.88, y + h * 0.18, x + w * 0.88, y + h * 0.55], fill=(120, 72, 32), width=2)
    d.polygon([(x + w * 0.80, y + h * 0.55), (x + w * 0.96, y + h * 0.55),
               (x + w * 0.70, y + h * 0.92), (x + w * 0.60, y + h * 0.92)],
              fill=(250, 225, 160))
    # rescuer + child figures at the base (kept inside the art band)
    figures(d, x + w * 0.68, y + h * 0.52, scale=0.6, suit=(46, 125, 50))
    d.ellipse([x + w * 0.86, y + h * 0.60, x + w * 0.86 + 5, y + h * 0.60 + 5], fill=(59, 35, 20))

def art_eisenkot(d, x, y, w, h):
    sky_band(d, x, y, w, h, (240, 200, 140), (214, 164, 100))
    # burnt house: walls + charred roof + smoke
    hx, hy = x + w * 0.12, y + h * 0.34
    d.rectangle([hx, hy, hx + w * 0.46, y + h * 0.90], fill=(150, 100, 55))
    d.polygon([(hx - 6, hy), (hx + w * 0.23, hy - h * 0.22),
               (hx + w * 0.46 + 6, hy)], fill=(59, 35, 20))
    d.rectangle([hx + w * 0.18, hy + h * 0.28, hx + w * 0.30, y + h * 0.90], fill=(40, 28, 22))
    for i in range(3):
        d.ellipse([hx + w * 0.10 + i * 8, hy - h * 0.30 + i * 6,
                   hx + w * 0.10 + i * 8 + 18, hy - h * 0.30 + i * 6 + 18],
                  fill=(150, 138, 122))
    # flame tongues in the doorway
    d.polygon([(hx + w * 0.20, y + h * 0.90), (hx + w * 0.24, hy + h * 0.42),
               (hx + w * 0.28, y + h * 0.90)], fill=(232, 140, 40))
    # olive tree + stone fence
    tx = x + w * 0.70
    d.line([tx, y + h * 0.55, tx, y + h * 0.90], fill=(94, 64, 40), width=4)
    d.ellipse([tx - 16, y + h * 0.30, tx + 16, y + h * 0.60], fill=(110, 130, 70))
    for i in range(4):
        d.rectangle([x + w * 0.62 + i * 18, y + h * 0.86, x + w * 0.62 + i * 18 + 15, y + h], fill=(176, 150, 110))

def art_chen(d, x, y, w, h):
    sky_band(d, x, y, w, h, (246, 214, 150), (214, 158, 92))
    # Shanghai skyline: Oriental Pearl tower + towers
    base = y + h * 0.88
    d.rectangle([x, base, x + w, y + h], fill=(120, 72, 32))
    # pearl tower
    tx = x + w * 0.22
    d.line([tx, y + h * 0.12, tx, base], fill=(94, 64, 40), width=4)
    d.ellipse([tx - 12, y + h * 0.28, tx + 12, y + h * 0.28 + 24], fill=(232, 140, 40))
    d.ellipse([tx - 9, y + h * 0.55, tx + 9, y + h * 0.55 + 18], fill=(232, 140, 40))
    for bx, bh, bw in ((0.42, 0.55, 0.10), (0.56, 0.68, 0.09), (0.70, 0.48, 0.11), (0.84, 0.60, 0.08)):
        d.rectangle([x + w * bx, base - h * bh, x + w * (bx + bw), base], fill=(94, 64, 40))
        for wy in range(3):
            d.rectangle([x + w * bx + 3, base - h * bh + 6 + wy * 12,
                         x + w * (bx + bw) - 3, base - h * bh + 12 + wy * 12],
                        fill=(250, 225, 160))

def art_huawei(d, x, y, w, h):
    sky_band(d, x, y, w, h, (246, 220, 168), (220, 182, 128))
    # courthouse: pediment + columns
    cx, cy = x + w * 0.14, y + h * 0.30
    d.polygon([(cx, cy), (cx + w * 0.72, cy), (cx + w * 0.36, cy - h * 0.22)], fill=(176, 130, 88))
    for i in range(4):
        colx = cx + 8 + i * (w * 0.68 / 3.4)
        d.rectangle([colx, cy + 4, colx + 10, y + h * 0.88], fill=(247, 239, 221),
                    outline=(120, 72, 32))
    d.rectangle([cx, y + h * 0.88, cx + w * 0.72, y + h], fill=(120, 72, 32))
    # gavel + chip on the steps
    gx, gy = x + w * 0.80, y + h * 0.55
    d.rectangle([gx - 14, gy - 6, gx + 14, gy + 6], fill=(59, 35, 20))
    d.line([gx + 12, gy, gx + 30, gy + 16], fill=(59, 35, 20), width=4)
    d.rectangle([gx - 12, gy + 22, gx + 12, gy + 30], fill=(94, 64, 40))
    # small chip
    d.rectangle([x + w * 0.78, y + h * 0.16, x + w * 0.94, y + h * 0.16 + 16], fill=(59, 35, 20))
    d.rectangle([x + w * 0.82, y + h * 0.16 + 4, x + w * 0.90, y + h * 0.16 + 12], fill=(46, 125, 50))

def art_cia(d, x, y, w, h):
    sky_band(d, x, y, w, h, (240, 205, 150), (210, 160, 95))
    # server racks
    for i in range(3):
        rx = x + w * 0.08 + i * w * 0.20
        d.rectangle([rx, y + h * 0.14, rx + w * 0.16, y + h * 0.86], fill=(59, 35, 20))
        for r in range(4):
            d.rectangle([rx + 4, y + h * 0.20 + r * h * 0.16, rx + w * 0.16 - 4,
                         y + h * 0.20 + r * h * 0.16 + 8],
                        fill=(46, 125, 50) if r % 2 == 0 else (200, 155, 60))
    # padlock + warning triangle
    lx, ly = x + w * 0.68, y + h * 0.30
    d.rectangle([lx - 12, ly, lx + 12, ly + 22], fill=(232, 140, 40), outline=(59, 35, 20), width=2)
    d.arc([lx - 8, ly - 14, lx + 8, ly + 4], 180, 360, fill=(59, 35, 20), width=3)
    d.polygon([(x + w * 0.86, y + h * 0.62), (x + w * 0.78, y + h * 0.82),
               (x + w * 0.94, y + h * 0.82)], fill=RED)
    d.text((x + w * 0.845, y + h * 0.68), "!", font=SANS_B(12), fill=WHITE)
    d.text((x + 6, y + h - 14), "01001100 10101001", font=SANS_B(8), fill=(94, 64, 40))

def art_houthis(d, x, y, w, h):
    sky_band(d, x, y, w, h, (240, 190, 120), (214, 150, 80))
    # PIF tower: twisted tapering tower
    tx = x + w * 0.42
    d.polygon([(tx - 14, y + h * 0.90), (tx - 8, y + h * 0.10), (tx + 8, y + h * 0.10),
               (tx + 14, y + h * 0.90)], fill=(94, 64, 40))
    for i in range(6):
        yy = y + h * 0.16 + i * h * 0.12
        d.line([tx - 12 + i, yy, tx + 12 - i, yy], fill=(200, 155, 60), width=2)
    # missile streak + smoke at the top
    d.line([x + w * 0.70, y + h * 0.02, tx + 4, y + h * 0.16], fill=(232, 140, 40), width=3)
    d.ellipse([tx - 4, y + h * 0.06, tx + 20, y + h * 0.06 + 22], fill=(150, 138, 122))
    d.polygon([(tx + 2, y + h * 0.14), (tx + 8, y + h * 0.08), (tx + 12, y + h * 0.16)],
              fill=(232, 140, 40))
    # city skyline base
    for bx, bh in ((0.06, 0.30), (0.20, 0.42), (0.62, 0.36), (0.78, 0.48), (0.90, 0.30)):
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + 0.10), y + h], fill=(120, 72, 32))

def art_madrid(d, x, y, w, h):
    sky_band(d, x, y, w, h, (246, 220, 168), (220, 182, 128))
    # stadium bowl
    d.ellipse([x + w * 0.06, y + h * 0.18, x + w * 0.94, y + h * 0.92],
              outline=(120, 72, 32), width=4)
    d.ellipse([x + w * 0.14, y + h * 0.34, x + w * 0.86, y + h * 0.80], fill=(46, 125, 50))
    # pitch stripes
    for i in range(4):
        d.line([x + w * (0.20 + i * 0.16), y + h * 0.40, x + w * (0.16 + i * 0.16), y + h * 0.76],
               fill=(60, 150, 64), width=3)
    # goal + ball
    d.rectangle([x + w * 0.62, y + h * 0.42, x + w * 0.82, y + h * 0.42 + 16],
                outline=(255, 252, 244), width=2)
    d.ellipse([x + w * 0.44, y + h * 0.56, x + w * 0.44 + 14, y + h * 0.56 + 14], fill=WHITE,
              outline=(59, 35, 20))
    # crowd flags
    for i, c in enumerate([(232, 140, 40), (255, 252, 244), (232, 140, 40)]):
        d.polygon([(x + w * (0.18 + i * 0.08), y + h * 0.24),
                   (x + w * (0.18 + i * 0.08), y + h * 0.10),
                   (x + w * (0.26 + i * 0.08), y + h * 0.17)], fill=c)
    d.text((x + w * 0.70, y + 4), "5-1", font=SERIF_B(16), fill=(158, 43, 30))

def art_heat(d, x, y, w, h):
    sky_band(d, x, y, w, h, (250, 210, 130), (232, 160, 80))
    # big sun
    sun_disc(d, x + w * 0.78, y + h * 0.30, int(h * 0.22))
    # London skyline: Big Ben + dome
    base = y + h * 0.88
    d.rectangle([x, base, x + w, y + h], fill=(120, 72, 32))
    bx = x + w * 0.14
    d.rectangle([bx, y + h * 0.22, bx + 14, base], fill=(94, 64, 40))
    d.polygon([(bx - 2, y + h * 0.22), (bx + 7, y + h * 0.08), (bx + 16, y + h * 0.22)], fill=(94, 64, 40))
    d.ellipse([bx + 3, y + h * 0.28, bx + 11, y + h * 0.28 + 8], fill=(250, 225, 160))
    d.ellipse([x + w * 0.52, y + h * 0.55, x + w * 0.52 + 30, y + h * 0.55 + 20], fill=(94, 64, 40))
    # thermometer
    tx, ty = x + w * 0.62, y + h * 0.18
    d.rounded_rectangle([tx, ty, tx + 10, ty + h * 0.55], radius=5, fill=WHITE, outline=RED, width=2)
    d.ellipse([tx - 4, ty + h * 0.50, tx + 14, ty + h * 0.50 + 18], fill=RED)
    d.rectangle([tx + 3, ty + h * 0.28, tx + 7, ty + h * 0.55], fill=RED)
    d.text((x + w * 0.40, y + 4), "38C", font=SERIF_B(13), fill=RED)

ART = {"nvidia": art_nvidia, "iran": art_iran, "ukraine": art_ukraine,
       "dymer": art_dymer, "eisenkot": art_eisenkot, "chen": art_chen,
       "huawei": art_huawei, "cia": art_cia, "houthis": art_houthis,
       "madrid": art_madrid, "heat": art_heat}

# ---------------------------------------------------------------- build
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # region counts, recomputed from the story data
    counts = {r: 0 for r in REGIONS}
    for s in LEADS + MEDIUMS:
        counts[s["region"]] += 1
    for (_, _, _, _, region, _, _, _, _) in ALSO:
        counts[region] += 1
    total = sum(counts.values())
    assert total == 38, f"story total {total} != 38"
    assert all(counts[r] > 0 for r in REGIONS), f"empty region: {counts}"

    # ---- masthead (0-88): copper band, gold rules
    d.rectangle([0, 0, W, 88], fill=COPPER)
    d.rectangle([0, 0, W, 5], fill=GOLD)
    d.rectangle([0, 83, W, 88], fill=GOLD)
    ed = "THE WORLD IN ONE DAY  -  COPPER EDITION"
    f_ed = SANS_B(13)
    d.text(((W - text_w(d, ed, f_ed)) / 2, 8), ed, font=f_ed, fill=GOLD_L)
    date = "Tuesday 24 November 2026"
    f_date = SERIF_B(46)
    d.text(((W - text_w(d, date, f_date)) / 2, 22), date, font=f_date, fill=WHITE)
    sub = f"{total} STORIES  -  7 REGIONS  -  ALL FROM THIS ONE DAY"
    f_sub = SANS_B(14)
    d.text(((W - text_w(d, sub, f_sub)) / 2, 68), sub, font=f_sub, fill=(255, 230, 190))

    # ---- red kicker (88-110)
    d.rectangle([0, 88, W, 110], fill=RED)
    kick = "HUANG IS BACK   -   IRAN VOWS TO BREAK THE BLOCKADE   -   UKRAINE DEFENDS LIBYA STRIKE"
    f_kick = SANS_B(15)
    d.text(((W - text_w(d, kick, f_kick)) / 2, 93), kick, font=f_kick, fill=WHITE)

    # ---- region chips (110-134)
    chip_y, chip_h = 113, 18
    parts = [(r, counts[r]) for r in REGIONS]
    widths = []
    f_chip = SANS_B(12)
    for r, c in parts:
        label = f"{r} {c}"
        widths.append(int(text_w(d, label, f_chip)) + 20)
    gap = 8
    total_w = sum(widths) + gap * (len(widths) - 1)
    cx = (W - total_w) // 2
    for (r, c), wd in zip(parts, widths):
        d.rounded_rectangle([cx, chip_y, cx + wd, chip_y + chip_h], radius=10,
                            fill=REGION_FILL[r])
        label = f"{r} {c}"
        d.text((cx + (wd - text_w(d, label, f_chip)) / 2, chip_y + 2),
               label, font=f_chip, fill=WHITE)
        cx += wd + gap

    # ---- UTC timeline (134-160)
    d.text((16, 138), "THE DAY IN UTC", font=SANS_B(12), fill=COPPER_D)
    tl_x = 130
    tl_w = W - 16 - tl_x
    slot = tl_w // len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        x0 = tl_x + i * slot
        d.ellipse([x0 + 2, 142, x0 + 10, 150], fill=COPPER)
        if i < len(TIMELINE) - 1:
            d.line([x0 + 10, 146, x0 + slot, 146], fill=GOLD, width=2)
        d.text((x0 + 14, 136), when, font=SANS_B(10), fill=RED)
        lines = fit_lines(d, what, SANS(10), slot - 16, 1, f"timeline {when}")
        d.text((x0 + 14, 148), lines[0], font=SANS(10), fill=INK_SOFT)

    # ---- lead row (160-404): 3 panels, art 116 tall
    lead_y, lead_h = 160, 244
    lead_w = (W - 32 - 2 * 12) // 3
    for i, s in enumerate(LEADS):
        x0 = 16 + i * (lead_w + 12)
        d.rectangle([x0, lead_y, x0 + lead_w, lead_y + lead_h],
                    fill=PAPER2, outline=LINE, width=1)
        art_h = 116
        ART[s["art"]](d, x0 + 1, lead_y + 1, lead_w - 2, art_h)
        # number disc + badge on the art
        d.ellipse([x0 + 8, lead_y + 8, x0 + 32, lead_y + 32], fill=WHITE,
                  outline=COPPER, width=2)
        num = str(s["n"])
        f_num = SERIF_B(14)
        d.text((x0 + 20 - text_w(d, num, f_num) / 2, lead_y + 12), num,
               font=f_num, fill=COPPER_D)
        badge(d, x0 + lead_w - 92, lead_y + 10, s["badge"])
        # tag line
        ty = lead_y + art_h + 6
        d.text((x0 + 8, ty), s["tag"], font=SANS_B(10), fill=RED)
        # headline, 2 lines max
        hy = ty + 15
        hl = fit_lines(d, s["headline"], SERIF_B(26), lead_w - 16, 2, f"lead {s['n']}")
        draw_wrapped(d, hl, x0 + 8, hy, SERIF_B(26), INK, leading=28)
        # summary, 2 lines max
        sy = hy + 28 * len(hl) + 2
        sl = fit_lines(d, s["summary"], SANS(14), lead_w - 16, 2, f"lead {s['n']} summary")
        draw_wrapped(d, sl, x0 + 8, sy, SANS(14), INK_SOFT, leading=17)
        d.text((x0 + 8, lead_y + lead_h - 14), f"Source: {s['source']}",
               font=SANS_O(11), fill=INK_SOFT)

    # ---- numbers strip (404-452)
    num_y, num_h = 404, 48
    d.rectangle([0, num_y, W, num_y + num_h], fill=(232, 214, 170))
    d.rectangle([0, num_y, W, num_y + 2], fill=GOLD)
    d.rectangle([0, num_y + num_h - 2, W, num_y + num_h], fill=GOLD)
    d.text((16, num_y + 15), "THE DAY\nIN NUMBERS", font=SANS_B(12), fill=COPPER_D)
    slot = (W - 170) // len(NUMBERS)
    for i, (big, label) in enumerate(NUMBERS):
        x0 = 170 + i * slot
        f_big = SERIF_B(28)
        d.text((x0 + (slot - text_w(d, big, f_big)) / 2, num_y + 3), big,
               font=f_big, fill=INK)
        f_lab = SANS_B(8)
        d.text((x0 + (slot - text_w(d, label, f_lab)) / 2, num_y + 34), label,
               font=f_lab, fill=INK_SOFT)

    # ---- medium rows (452-780): 2 rows x 4, row 164, art 48
    med_y, med_h = 452, 164
    med_w = (W - 32 - 3 * 10) // 4
    for row in range(2):
        for col in range(4):
            s = MEDIUMS[row * 4 + col]
            x0 = 16 + col * (med_w + 10)
            y0 = med_y + row * med_h
            d.rectangle([x0, y0, x0 + med_w, y0 + med_h - 8],
                        fill=PAPER2, outline=LINE, width=1)
            art_h = 48
            ART[s["art"]](d, x0 + 1, y0 + 1, med_w - 2, art_h)
            # number disc + badge on the art band
            d.ellipse([x0 + 6, y0 + 6, x0 + 24, y0 + 24], fill=WHITE,
                      outline=COPPER, width=2)
            num = str(s["n"])
            f_num = SERIF_B(11)
            d.text((x0 + 15 - text_w(d, num, f_num) / 2, y0 + 8), num,
                   font=f_num, fill=COPPER_D)
            badge(d, x0 + med_w - 86, y0 + 7, s["badge"])
            # tag, headline, summary, source
            ty = y0 + art_h + 5
            d.text((x0 + 7, ty), s["tag"], font=SANS_B(9), fill=RED)
            hy = ty + 13
            hl = fit_lines(d, s["headline"], SERIF_B(21), med_w - 14, 2,
                           f"medium {s['n']}")
            draw_wrapped(d, hl, x0 + 7, hy, SERIF_B(21), INK, leading=23)
            sy = hy + 23 * len(hl) + 1
            sl = fit_lines(d, s["summary"], SANS(13), med_w - 14, 2,
                           f"medium {s['n']} summary")
            draw_wrapped(d, sl, x0 + 7, sy, SANS(13), INK_SOFT, leading=15)
            d.text((x0 + 7, y0 + med_h - 18), f"Source: {s['source']}",
                   font=SANS_O(10), fill=INK_SOFT)

    # ---- bottom block (780-984): ALSO ON left, map right
    bot_y, bot_h = 780, 204
    d.rectangle([0, bot_y, W, bot_y + 2], fill=GOLD)
    also_x, also_w = 16, 530
    map_x, map_w = 560, W - 560 - 16
    d.text((also_x, bot_y + 8),
           f"ALSO ON  -  TUESDAY 24 NOVEMBER  -  {len(ALSO)} MORE STORIES",
           font=SANS_B(13), fill=COPPER_D)
    # two columns of one-liners; compact letter badge at the right edge
    # (R = REPORTED, C = CONFIRMED, O = OFFICIAL - key in the footer)
    col_w = (also_w - 14) // 2
    f_also = SANS(10)
    f_src = SANS(9)
    rows = (len(ALSO) + 1) // 2
    row_h = 12
    ay = bot_y + 26
    for idx, item in enumerate(ALSO):
        (n, text, src, bdg, region, lon, lat, dx, dy) = item
        col = idx // rows
        row = idx % rows
        x0 = also_x + col * (col_w + 14)
        y0 = ay + row * row_h
        d.text((x0, y0), str(n), font=SANS_B(10), fill=COPPER_D)
        tx = x0 + 20
        # letter badge: small coloured square, right edge of the column
        letter = {"REPORTED": "R", "CONFIRMED": "C", "OFFICIAL": "O"}[bdg]
        bx = x0 + col_w - 11
        d.rectangle([bx, y0, bx + 11, y0 + 11], fill=BADGE_FILL[bdg])
        d.text((bx + 3, y0 + 1), letter, font=SANS_B(8), fill=WHITE)
        # text + source must fit before the badge
        full = f"{text} - {src}"
        tw = text_w(d, text, f_also)
        sw = text_w(d, f" - {src}", f_src)
        assert tx + tw + sw + 4 <= bx, f"also {n} too long: {full!r}"
        d.text((tx, y0), text, font=f_also, fill=INK)
        d.text((tx + tw + 3, y0 + 1), f"- {src}", font=f_src, fill=INK_SOFT)

    # ---- map (right side)
    d.text((map_x, bot_y + 8), "WHERE IT HAPPENED  -  38 STORIES PINNED",
           font=SANS_B(13), fill=COPPER_D)
    mx0, my0, mx1, my1 = map_x, bot_y + 26, map_x + map_w, bot_y + bot_h - 6
    d.rectangle([mx0, my0, mx1, my1], fill=(238, 226, 196), outline=LINE, width=1)

    def proj(lon, lat):
        px = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        py = my0 + (78 - lat) / 136 * (my1 - my0)
        return px, py

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(216, 188, 138), outline=(176, 150, 110))
    # graticule
    for lon in range(-150, 181, 30):
        x = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        d.line([x, my0, x, my1], fill=(228, 212, 172), width=1)
    for lat in range(-60, 79, 30):
        y = my0 + (78 - lat) / 136 * (my1 - my0)
        d.line([mx0, y, mx1, y], fill=(228, 212, 172), width=1)

    # pins: every story, numbered; shared spots nudged apart
    pins = []
    for s in LEADS + MEDIUMS:
        pins.append((s["n"], s["lon"], s["lat"]))
    for item in ALSO:
        pins.append((item[0], item[5], item[6]))
    for (n, lon, lat) in pins:
        px, py = proj(lon, lat)
        dx, dy = PIN_NUDGE.get(n, (0, 0))
        cx, cy = px + dx, py + dy
        cx = min(max(cx, mx0 + 11), mx1 - 11)
        cy = min(max(cy, my0 + 11), my1 - 11)
        if (dx, dy) != (0, 0):
            d.line([px, py, cx, cy], fill=COPPER_D, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=COPPER_D)
        r = 10 if n < 10 else 11
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=COPPER,
                  outline=WHITE, width=2)
        lab = str(n)
        f_pin = SANS_B(10 if n < 10 else 9)
        d.text((cx - text_w(d, lab, f_pin) / 2, cy - 6), lab, font=f_pin, fill=WHITE)

    # ---- footer (984-1024): DATE CHECK (2 lines) + HOW SURE + sources
    foot_y = 984
    d.rectangle([0, foot_y, W, foot_y + 2], fill=GOLD)
    d.rectangle([0, foot_y, W, H], fill=(232, 214, 170))
    foot_lines = [
        ("DATE CHECK - All 38 stories happened or were first reported Tue 24 Nov 2026.", SANS_B(10)),
        ("Left out - El Chapo capture 20 Nov - England T20I Sep - Brazil dengue 21 Nov - Libya sinking 22 Nov - Belgium strike 23 Nov - Cucuta attack 23 Nov - House 259 seats 23 Nov", SANS(9)),
        ("HOW SURE - REPORTED (R) one outlet - CONFIRMED (C) two or more - CLAIM one side's account - DENIAL disputed - ONGOING developing - OFFICIAL (O) govt / agency statement", SANS(9)),
        ("Sources: Reuters - CBS News - New York Times - Arab News - Anadolu - UN News - Xinhua - SCMP - MSF - Amnesty Intl - Bloomberg - WSJ - Gavi - Forsa - Euronews - AP  |  Drawn in code - COPPER EDITION", SANS(8)),
    ]
    for i, (line, font) in enumerate(foot_lines):
        assert text_w(d, line, font) <= W - 32, f"footer line {i} too long"
        d.text((16, foot_y + 4 + i * 9), line, font=font, fill=INK)

    # ---- global content checks
    assert "24 November 2026" in date

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    main()
