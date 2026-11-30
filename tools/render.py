#!/usr/bin/env python3
"""Draw entry.png — a one-page broadsheet of Sunday 29 November 2026, v2.

A "300 px-first" editorial redesign of the v1 front page: fewer, bigger
stories. A huge masthead and date band, three drawn lead stories, a second
row of three picture stories with flat scenes, a dotted world map and a UTC
timeline in one strip, then the remaining briefs in three flowing columns
with colour-blocked region headers and large type throughout. Reads
tools/stories.json (every story verified against the day's reporting).
Pure PIL, no network, deterministic.
"""
import json
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = json.load(open(os.path.join(HERE, "stories.json")))

W = H = 1024
MARGIN = 26
CW = W - 2 * MARGIN  # 972, content width

PAPER = (247, 243, 232)
PANEL = (253, 251, 244)
INK = (26, 24, 22)
BODY = (56, 53, 48)
MUTED = (92, 88, 80)
RED = (163, 30, 38)
MARK = (190, 30, 40)
DOT = (133, 141, 148)
RULE_C = (198, 192, 176)

REGION_COLORS = {
    "EUROPE": (33, 58, 96),
    "MIDDLE EAST": (140, 32, 32),
    "ASIA-PACIFIC": (16, 92, 88),
    "SOUTH ASIA": (96, 52, 110),
    "AFRICA": (146, 96, 20),
    "NORTH AMERICA": (52, 84, 120),
    "LATIN AMERICA": (34, 102, 52),
    "OCEANIA": (24, 80, 110),
    "BUSINESS & TECH": (64, 64, 70),
    "SPORT": (110, 44, 80),
}
REGION_ORDER = ["EUROPE", "MIDDLE EAST", "ASIA-PACIFIC", "SOUTH ASIA", "AFRICA",
                "NORTH AMERICA", "LATIN AMERICA", "OCEANIA", "BUSINESS & TECH", "SPORT"]

FD = "/usr/share/fonts/truetype"
SERIF_B = f"{FD}/liberation/LiberationSerif-Bold.ttf"
SANS = f"{FD}/liberation/LiberationSans-Regular.ttf"
SANS_B = f"{FD}/liberation/LiberationSans-Bold.ttf"
MONO_B = f"{FD}/liberation/LiberationMono-Bold.ttf"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, s, fnt, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for w_ in words:
        trial = f"{cur} {w_}".strip()
        if text_w(draw, trial, fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def spaced(draw, s, fnt, tracking):
    return sum(text_w(draw, ch, fnt) + tracking for ch in s) - tracking


def draw_spaced(draw, x, y, s, fnt, fill, tracking):
    for ch in s:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += text_w(draw, ch, fnt) + tracking
    return x


# ---------------------------------------------------------------- world map
# Coastlines as rough (lon, lat) polygons, hand-simplified for a dot grid.
LAND = [
    # North America + Greenland
    [(-168, 66), (-140, 70), (-125, 72), (-108, 73), (-95, 79), (-86, 69), (-80, 73),
     (-76, 71), (-68, 62), (-64, 60), (-55, 52), (-60, 46), (-66, 45), (-70, 42),
     (-74, 39), (-76, 35), (-79, 33), (-80, 27), (-82, 28), (-84, 30), (-89, 29),
     (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 15), (-86, 13), (-83, 9),
     (-79, 9), (-84, 12), (-90, 14), (-96, 16), (-102, 18), (-107, 23), (-110, 24),
     (-114, 29), (-117, 33), (-121, 34), (-123, 39), (-124, 46), (-129, 53),
     (-135, 57), (-152, 59), (-162, 61), (-168, 66)],
    [(-46, 60), (-38, 65), (-30, 68), (-22, 70), (-19, 76), (-28, 82), (-45, 80),
     (-56, 76), (-58, 68), (-54, 62), (-50, 60)],
    # South America
    [(-79, 9), (-75, 10), (-71, 12), (-64, 11), (-59, 8), (-52, 5), (-50, 0),
     (-44, -3), (-38, -5), (-35, -8), (-39, -13), (-39, -17), (-41, -23), (-48, -27),
     (-52, -33), (-57, -38), (-62, -41), (-65, -45), (-67, -50), (-68, -54),
     (-71, -54), (-73, -50), (-74, -44), (-73, -37), (-72, -30), (-70, -20),
     (-74, -15), (-77, -12), (-79, -8), (-81, -4), (-80, 1), (-77, 4), (-79, 9)],
    # Africa + Madagascar
    [(-6, 35), (0, 36), (6, 37), (10, 37), (15, 32), (20, 32), (30, 31), (32, 31),
     (34, 28), (35, 24), (37, 22), (39, 20), (41, 16), (43, 12), (44, 11), (48, 11),
     (51, 12), (48, 6), (42, -1), (40, -6), (40, -12), (37, -18), (35, -22),
     (33, -26), (31, -29), (27, -33), (20, -35), (18, -33), (16, -29), (14, -23),
     (13, -17), (12, -10), (13, -5), (9, -1), (9, 4), (6, 4), (-2, 5), (-8, 5),
     (-13, 8), (-17, 12), (-17, 16), (-17, 21), (-16, 27), (-13, 29), (-10, 31),
     (-6, 35)],
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25), (44, -21),
     (43, -18), (44, -16)],
    # Eurasia (Europe, Arabia, Asia in one silhouette)
    [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (-5, 48), (-1, 50), (2, 51), (5, 53),
     (7, 54), (8, 56), (8, 57), (10, 58), (6, 58), (5, 60), (6, 62), (11, 65),
     (16, 68), (20, 70), (28, 71), (35, 68), (45, 68), (58, 69), (70, 72),
     (85, 73), (100, 77), (113, 73), (128, 72), (145, 72), (158, 70), (170, 66),
     (178, 65), (178, 62), (170, 60), (162, 60), (160, 56), (157, 52), (156, 51),
     (143, 54), (142, 51), (141, 47), (139, 46), (135, 45), (132, 43), (129, 42),
     (127, 40), (126, 41), (124, 40), (122, 41), (120, 38), (122, 37), (121, 32),
     (121, 28), (118, 25), (114, 22), (110, 20), (108, 19), (106, 17), (109, 15),
     (106, 10), (104, 8), (103, 2), (101, 3), (99, 7), (98, 10), (98, 14),
     (95, 16), (93, 17), (91, 22), (89, 22), (86, 20), (83, 17), (80, 15),
     (80, 13), (77, 8), (76, 10), (73, 16), (72, 20), (69, 22), (66, 25),
     (61, 25), (57, 26), (56, 27), (51, 28), (50, 29), (48, 30), (49, 26),
     (52, 25), (54, 24), (56, 25), (58, 22), (59, 22), (57, 18), (55, 17),
     (52, 15), (45, 12), (43, 12), (42, 15), (39, 20), (37, 24), (35, 28),
     (34, 28), (36, 33), (36, 36), (31, 36), (27, 37), (23, 36), (22, 37),
     (19, 40), (15, 38), (16, 39), (18, 40), (15, 42), (13, 45), (10, 44),
     (8, 44), (6, 43), (3, 42), (3, 39), (0, 38), (-2, 37), (-6, 36), (-9, 37)],
    # Kamchatka
    [(156, 51), (158, 53), (160, 56), (162, 60), (161, 62), (158, 60), (156, 56),
     (156, 51)],
    # Britain, Ireland, Iceland
    [(-5, 50), (-2, 51), (0, 53), (-1, 55), (-2, 57), (-4, 58), (-6, 57), (-5, 55),
     (-3, 54), (-5, 52), (-5, 50)],
    [(-10, 52), (-6, 52), (-6, 54), (-8, 55), (-10, 54), (-10, 52)],
    [(-23, 64), (-15, 64), (-14, 66), (-19, 66), (-23, 65), (-23, 64)],
    # Japan
    [(130, 31), (133, 34), (136, 34), (138, 35), (140, 36), (141, 39), (141, 42),
     (140, 41), (139, 38), (136, 35), (133, 33), (131, 32), (130, 31)],
    [(140, 42), (142, 43), (144, 44), (145, 43), (143, 42), (141, 42), (140, 42)],
    # Indonesia / New Guinea / Philippines
    [(95, 5), (99, 2), (102, -1), (105, -4), (106, -6), (103, -5), (99, 1), (96, 4), (95, 5)],
    [(109, 1), (111, 3), (114, 4), (117, 6), (119, 3), (118, -1), (115, -3),
     (112, -3), (110, -1), (109, 1)],
    [(106, -6), (110, -7), (114, -8), (114, -9), (109, -8), (106, -7), (106, -6)],
    [(119, 0), (120, 1), (123, 1), (124, -1), (121, -3), (119, -2), (119, 0)],
    [(131, -1), (135, -2), (139, -2), (143, -3), (147, -6), (150, -9), (148, -10),
     (143, -8), (138, -7), (133, -4), (131, -2), (131, -1)],
    [(120, 18), (122, 17), (122, 15), (121, 13), (120, 14), (119, 16), (120, 18)],
    # Australia + New Zealand
    [(114, -22), (113, -26), (115, -32), (115, -34), (118, -35), (124, -33),
     (129, -32), (133, -32), (136, -35), (138, -35), (140, -38), (144, -38),
     (147, -38), (150, -37), (152, -33), (153, -28), (152, -25), (149, -20),
     (146, -19), (143, -15), (142, -11), (142, -15), (141, -17), (139, -18),
     (136, -15), (135, -12), (133, -11), (130, -12), (127, -14), (124, -16),
     (121, -18), (118, -20), (114, -22)],
    [(167, -45), (169, -44), (171, -42), (173, -40), (175, -38), (177, -37),
     (178, -38), (176, -40), (174, -41), (172, -43), (170, -44), (168, -46),
     (167, -45)],
]


def in_land(lon, lat):
    """Ray-casting point-in-polygon over the LAND silhouettes."""
    for poly in LAND:
        inside = False
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            if (y1 > lat) != (y2 > lat):
                xin = (x2 - x1) * (lat - y1) / (y2 - y1) + x1
                if lon < xin:
                    inside = not inside
        if inside:
            return True
    return False


# ---------------------------------------------------------------- scenes
def scene_results(d, x, y, w, h):
    """Spain election result: seat bars for the three big parties, scaled to
    the 350-seat Cortes, with a dashed majority line at 176."""
    d.rectangle([x, y, x + w, y + h], fill=(231, 236, 242))
    parties = [("PP", 133, (0, 110, 180)), ("PSOE", 115, (205, 40, 48)),
               ("VOX", 52, (95, 170, 60))]
    lab_f = font(SANS_B, 12)
    num_f = font(SANS_B, 12)
    tx0 = x + 52              # track left (after party labels)
    tx1 = x + w - 10          # track right
    tw = tx1 - tx0
    rows_y = [y + 7, y + 28, y + 49]
    bar_h = 13
    for (name, seats, col), ry in zip(parties, rows_y):
        d.text((x + 8, ry + 1), name, font=lab_f, fill=INK)
        d.rectangle([tx0, ry, tx1, ry + bar_h], fill=(216, 221, 228))
        bw = tw * seats / 350.0
        d.rectangle([tx0, ry, tx0 + bw, ry + bar_h], fill=col)
        d.text((tx0 + bw + 5, ry + 1), str(seats), font=num_f, fill=INK)
    # dashed majority line at 176 of 350, labelled above the track
    mx = tx0 + tw * 176 / 350.0
    yy = y + 3
    while yy < y + h - 3:
        d.line([mx, yy, mx, min(yy + 4, y + h - 3)], fill=(26, 24, 22), width=1)
        yy += 7
    d.text((mx - 11, y + h - 12), "176", font=font(SANS_B, 9), fill=INK)


def scene_strait(d, x, y, w, h):
    """A tanker in a narrow strait between two headlands, a mine in the water."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 234, 214))
    d.ellipse([x + 14, y + 8, x + 40, y + 34], fill=(236, 186, 60))
    sea_y = y + h * 0.46
    d.rectangle([x, sea_y, x + w, y + h], fill=(38, 92, 142))
    d.polygon([(x, y), (x + w * 0.52, y), (x + w * 0.44, sea_y + 1), (x + w * 0.18, sea_y + 6),
               (x, sea_y + 12)], fill=(199, 168, 108))
    d.polygon([(x + w, y + h), (x + w * 0.60, y + h), (x + w * 0.66, sea_y + 26),
               (x + w, sea_y + 30)], fill=(199, 168, 108))
    tx, ty = x + w * 0.30, sea_y + h * 0.21
    tw = w * 0.46
    d.polygon([(tx, ty), (tx + tw, ty), (tx + tw - 16, ty + 15), (tx + 10, ty + 15)], fill=(30, 32, 38))
    d.rectangle([tx + 8, ty - 7, tx + tw - 8, ty], fill=(120, 34, 34))
    d.rectangle([tx + tw * 0.62, ty - 20, tx + tw * 0.78, ty - 7], fill=(245, 244, 240))
    d.rectangle([tx + tw * 0.66, ty - 27, tx + tw * 0.74, ty - 20], fill=(178, 34, 44))
    for i in range(3):
        wx = tx - 10 - i * 9
        d.line([wx, ty + 12 + i * 2, wx - 8, ty + 12 + i * 2], fill=(210, 228, 242), width=2)
    mx, my, mr = x + w * 0.86, sea_y + h * 0.30, 8
    for a in range(0, 360, 45):
        rad = math.radians(a)
        d.line([mx, my, mx + (mr + 5) * math.cos(rad), my + (mr + 5) * math.sin(rad)],
               fill=(24, 26, 30), width=2)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(24, 26, 30))
    d.ellipse([mx - 3, my - 3, mx + 1, my + 1], fill=(120, 124, 130))


def scene_taipei(d, x, y, w, h):
    """Taipei skyline at dusk with the Taipei 101 tower and a results badge."""
    d.rectangle([x, y, x + w, y + h], fill=(46, 68, 112))
    d.ellipse([x + w - 52, y + 10, x + w - 26, y + 36], fill=(238, 232, 205))
    base = y + h
    sil = (17, 26, 48)
    heights = [0.34, 0.5, 0.42, 0.58, 0.38, 0.47, 0.33, 0.52, 0.4, 0.45]
    bw = w / len(heights)
    for i, hf in enumerate(heights):
        bx = x + i * bw
        d.rectangle([bx + 1, base - h * hf, bx + bw - 1, base], fill=sil)
    tw = w * 0.13
    tx = x + w * 0.60
    tiers = 6
    th = h * 0.78 / tiers
    for i in range(tiers):
        shrink = i * (tw * 0.055)
        ty1 = base - i * th
        d.polygon([(tx + shrink, ty1), (tx + tw - shrink, ty1),
                   (tx + tw - shrink - tw * 0.05, ty1 - th), (tx + shrink + tw * 0.05, ty1 - th)],
                  fill=(86, 118, 158))
    d.rectangle([tx + tw / 2 - 1.5, base - h * 0.78 - 9, tx + tw / 2 + 1.5, base - h * 0.78],
                fill=(86, 118, 158))
    for i in range(26):
        wx = tx + 5 + (i * 37) % int(tw - 10)
        wy = base - 8 - (i * 23) % int(h * 0.66)
        d.rectangle([wx, wy, wx + 3, wy + 4], fill=(240, 200, 90))
    for i, hf in enumerate(heights):
        bx = x + i * bw + bw * 0.3
        d.rectangle([bx, base - h * hf * 0.6, bx + 3, base - h * hf * 0.6 + 4], fill=(240, 200, 90))
    cx, cy, r = x + 30, y + h - 28, 17
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(178, 34, 44))
    d.line([cx - 8, cy, cx - 2, cy + 7], fill=(255, 255, 255), width=4)
    d.line([cx - 2, cy + 7, cx + 9, cy - 8], fill=(255, 255, 255), width=4)


def scene_myanmar(d, x, y, w, h):
    """Green hills, a pagoda on the ridge, village roofs, one smoke plume."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 208))  # hazy sky
    # far ridge
    d.polygon([(x, y + h * 0.62), (x + w * 0.2, y + h * 0.4), (x + w * 0.42, y + h * 0.55),
               (x + w * 0.66, y + h * 0.38), (x + w * 0.85, y + h * 0.52), (x + w, y + h * 0.45),
               (x + w, y + h), (x, y + h)], fill=(108, 142, 96))
    # pagoda on the ridge, right of the tag chip: stacked tiers + spire
    px, py = x + w * 0.42, y + h * 0.60
    gold = (196, 152, 44)
    for i, twd in enumerate([30, 24, 18]):
        ty = py - i * 5
        d.polygon([(px - twd / 2, ty), (px + twd / 2, ty), (px + twd / 2 - 4, ty - 5),
                   (px - twd / 2 + 4, ty - 5)], fill=gold)
    d.polygon([(px - 2, py - 19), (px + 2, py - 19), (px, py - 27)], fill=gold)
    # near ground
    d.rectangle([x, y + h * 0.74, x + w, y + h], fill=(84, 118, 70))
    # village roofs along the bottom
    for i, fx in enumerate([0.06, 0.3, 0.52, 0.74]):
        hx, hy = x + w * fx, y + h * 0.84
        hw = w * 0.13
        d.rectangle([hx, hy, hx + hw, y + h], fill=(122, 92, 60))
        d.polygon([(hx - 4, hy), (hx + hw + 4, hy), (hx + hw / 2, hy - h * 0.12)], fill=(88, 62, 40))
    # smoke plume right of centre: ellipses rising and lightening
    sx, sy = x + w * 0.68, y + h * 0.86
    for i in range(5):
        r = 6 + i * 3.2
        cx = sx + i * w * 0.03
        cy = sy - i * h * 0.16
        shade = 92 + i * 17
        d.ellipse([cx - r, cy - r * 0.72, cx + r, cy + r * 0.72], fill=(shade, shade, shade - 4))
    d.ellipse([sx - 7, sy - 4, sx + 7, sy + 4], fill=(66, 64, 60))


def scene_missiles(d, x, y, w, h):
    """Night sky over a city: three missile arcs, each ending in a burst."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 34, 64))
    for i in range(14):  # stars
        sx = x + (i * 53) % int(w - 8) + 3
        sy = y + (i * 29) % int(h * 0.4) + 3
        d.rectangle([sx, sy, sx + 2, sy + 2], fill=(210, 216, 230))
    base = y + h
    sil = (10, 14, 30)
    heights = [0.22, 0.34, 0.27, 0.4, 0.3, 0.24, 0.36, 0.26, 0.31, 0.22, 0.29, 0.25]
    bw = w / len(heights)
    for i, hf in enumerate(heights):
        bx = x + i * bw
        d.rectangle([bx + 1, base - h * hf, bx + bw - 1, base], fill=sil)
        d.rectangle([bx + bw * 0.35, base - h * hf * 0.55, bx + bw * 0.35 + 3,
                     base - h * hf * 0.55 + 4], fill=(240, 200, 90))
    # three arcs from upper left toward the skyline, bursting before impact
    for k, (fx, bx_) in enumerate([(0.08, 0.42), (0.2, 0.6), (0.34, 0.78)]):
        x0, y0 = x + w * fx, y + h * 0.06
        x1, y1 = x + w * bx_, y + h * (0.34 + 0.07 * k)
        pts = []
        for t in range(21):
            tt = t / 20
            px_ = x0 + (x1 - x0) * tt
            py_ = y0 + (y1 - y0) * tt - math.sin(tt * math.pi) * h * 0.16
            pts.append((px_, py_))
        d.line(pts, fill=(232, 178, 92), width=2)
        # burst: gold star at the arc's end
        cx, cy = pts[-1]
        for a in range(0, 360, 45):
            rad = math.radians(a)
            d.line([cx, cy, cx + 9 * math.cos(rad), cy + 9 * math.sin(rad)],
                   fill=(246, 205, 92), width=2)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(252, 230, 150))


def scene_drones(d, x, y, w, h):
    """Night over rooftops: a swarm of drone silhouettes, two searchlights."""
    d.rectangle([x, y, x + w, y + h], fill=(28, 30, 48))
    d.ellipse([x + w - 34, y + 6, x + w - 14, y + 26], fill=(226, 222, 200))  # moon
    base = y + h
    # searchlight beams from the rooftops
    for fx, tilt in [(0.2, 0.16), (0.72, -0.13)]:
        bx = x + w * fx
        d.polygon([(bx - 3, base - h * 0.18), (bx + 3, base - h * 0.18),
                   (bx + w * tilt + 14, y + 2), (bx + w * tilt - 14, y + 2)],
                  fill=(120, 128, 150))
    # drone swarm: small quadcopter silhouettes (x-arms + body)
    spots = [(0.1, 0.2), (0.2, 0.34), (0.3, 0.14), (0.4, 0.3), (0.5, 0.18),
             (0.58, 0.36), (0.68, 0.16), (0.78, 0.3), (0.88, 0.2), (0.24, 0.52),
             (0.46, 0.5), (0.66, 0.52), (0.36, 0.64), (0.56, 0.66), (0.82, 0.48)]
    for fx, fy in spots:
        cx, cy = x + w * fx, y + h * fy
        s = 5
        d.line([cx - s, cy - s, cx + s, cy + s], fill=(6, 7, 12), width=2)
        d.line([cx - s, cy + s, cx + s, cy - s], fill=(6, 7, 12), width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(6, 7, 12))
        d.rectangle([cx - 1, cy + 3, cx + 1, cy + 5], fill=(214, 60, 50))  # tail light
    # rooftops
    d.rectangle([x, base - h * 0.18, x + w, base], fill=(12, 13, 22))
    for fx in [0.08, 0.3, 0.52, 0.74, 0.9]:
        bx = x + w * fx
        d.rectangle([bx, base - h * 0.26, bx + w * 0.1, base - h * 0.18], fill=(12, 13, 22))
        d.rectangle([bx + w * 0.03, base - h * 0.22, bx + w * 0.03 + 3, base - h * 0.22 + 4],
                    fill=(240, 200, 90))


def scene_ukraine(d, x, y, w, h):
    """Night rooftops under a drone (wide mini scene)."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 44))
    d.ellipse([x + w - 34, y + 5, x + w - 20, y + 19], fill=(226, 228, 220))
    # rooftops along the bottom
    bx = x + 6
    while bx < x + w - 30:
        bw_ = 26 + (bx * 7) % 18
        bh_ = 10 + (bx * 13) % 9
        d.rectangle([bx, y + h - bh_, bx + bw_, y + h], fill=(10, 11, 18))
        d.polygon([(bx - 2, y + h - bh_), (bx + bw_ / 2, y + h - bh_ - 6),
                   (bx + bw_ + 2, y + h - bh_)], fill=(10, 11, 18))
        d.rectangle([bx + 6, y + h - bh_ + 4, bx + 10, y + h - bh_ + 8], fill=(240, 200, 90))
        bx += bw_ + 7
    # a drone: body, four arms, four rotor dots
    cx, cy = x + w * 0.42, y + 11
    d.line([cx - 12, cy - 5, cx + 12, cy + 5], fill=(200, 204, 214), width=2)
    d.line([cx - 12, cy + 5, cx + 12, cy - 5], fill=(200, 204, 214), width=2)
    d.ellipse([cx - 4, cy - 3, cx + 4, cy + 3], fill=(200, 204, 214))
    for dx, dy in [(-12, -5), (12, 5), (-12, 5), (12, -5)]:
        d.ellipse([cx + dx - 2, cy + dy - 2, cx + dx + 2, cy + dy + 2], fill=(240, 90, 80))


def scene_qatar(d, x, y, w, h):
    """A chequered flag on a pole, desert sun behind (wide mini scene)."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 234, 214))
    d.ellipse([x + w - 40, y + 4, x + w - 14, y + 30], fill=(232, 178, 32))
    px = x + w * 0.30
    d.rectangle([px, y + 3, px + 3, y + h - 2], fill=(70, 70, 76))
    fx, fy, fw, fh = px + 3, y + 4, 52, 30
    for r in range(5):
        for c in range(7):
            if (r + c) % 2 == 0:
                d.rectangle([fx + c * fw / 7, fy + r * fh / 5,
                             fx + (c + 1) * fw / 7, fy + (r + 1) * fh / 5], fill=(26, 24, 22))
    d.rectangle([fx, fy, fx + fw, fy + fh], outline=(120, 116, 106), width=1)
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(196, 164, 110))


def scene_davis(d, x, y, w, h):
    """A gold trophy cup, centred (wide mini scene)."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 230))
    cx = x + w / 2
    gold, shade = (216, 164, 32), (168, 124, 22)
    d.polygon([(cx - 15, y + 4), (cx + 15, y + 4), (cx + 10, y + 20), (cx - 10, y + 20)], fill=gold)
    d.arc([cx - 24, y + 5, cx - 8, y + 19], 90, 270, fill=shade, width=3)
    d.arc([cx + 8, y + 5, cx + 24, y + 19], 270, 90, fill=shade, width=3)
    d.rectangle([cx - 3, y + 20, cx + 3, y + 27], fill=shade)
    d.rectangle([cx - 11, y + 27, cx + 11, y + 31], fill=gold)
    d.rectangle([cx - 13, y + 31, cx + 13, y + 34], fill=shade)
    for sx in (x + 26, x + w - 30):
        d.polygon([(sx, y + 8), (sx + 3, y + 14), (sx + 9, y + 14), (sx + 4, y + 18),
                   (sx + 6, y + 24), (sx, y + 20), (sx - 6, y + 24), (sx - 4, y + 18),
                   (sx - 9, y + 14), (sx - 3, y + 14)], fill=(196, 60, 60))


def scene_ditwah(d, x, y, w, h):
    """A cyclone spiral over flood water, one rooftop above the line."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 208, 218))
    cx, cy = x + w * 0.30, y + 15
    for r in (13, 9, 5):
        d.arc([cx - r, cy - r * 0.62, cx + r, cy + r * 0.62], 20, 300, fill=(90, 110, 130), width=2)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(90, 110, 130))
    wy = y + h - 12
    d.rectangle([x, wy, x + w, y + h], fill=(60, 110, 150))
    for wx in range(int(x) + 8, int(x + w) - 16, 26):
        d.arc([wx, wy + 2, wx + 14, wy + 8], 180, 360, fill=(210, 228, 238), width=1)
    rx = x + w * 0.62
    d.polygon([(rx, wy + 2), (rx + 13, wy - 8), (rx + 26, wy + 2)], fill=(120, 62, 40))
    d.rectangle([rx + 5, wy + 1, rx + 21, wy + 4], fill=(90, 46, 30))


SCENES = {"results": scene_results, "strait": scene_strait, "taipei": scene_taipei,
          "ukraine": scene_ukraine, "qatar": scene_qatar, "davis": scene_davis,
          "ditwah": scene_ditwah,
          "myanmar": scene_myanmar, "missiles": scene_missiles, "drones": scene_drones}


# ---------------------------------------------------------------- the map
def draw_map(d, x, y, w, h, stories):
    lon0, lon1, lat1, lat0 = -180.0, 180.0, 74.0, -52.0

    def px(lon, lat):
        return (x + (lon - lon0) / (lon1 - lon0) * w,
                y + (lat1 - lat) / (lat1 - lat0) * h)

    step = 4.8
    nx = int(w / step)
    ny = int(h / step)
    for i in range(nx + 1):
        for j in range(ny + 1):
            lon = lon0 + (i * step) / w * (lon1 - lon0)
            lat = lat1 - (j * step) / h * (lat1 - lat0)
            if in_land(lon, lat):
                cx, cy = x + i * step, y + j * step
                d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=DOT)
    for s in stories:
        mx, my = px(s["lon"], s["lat"])
        r = 4.4 if s.get("lead") else 3.0
        d.ellipse([mx - r - 1.6, my - r - 1.6, mx + r + 1.6, my + r + 1.6], fill=(238, 240, 238))
        d.ellipse([mx - r, my - r, mx + r, my + r], fill=MARK)
    for s in stories:
        if not s.get("lead"):
            continue
        mx, my = px(s["lon"], s["lat"])
        fnt = font(SANS_B, 9.5)
        label = s["place"].upper()
        tw_ = text_w(d, label, fnt)
        lx = min(max(mx - tw_ / 2, x + 3), x + w - tw_ - 3)
        ly = my + 8 if my < y + h - 20 else my - 19
        d.rectangle([lx - 2, ly - 1, lx + tw_ + 2, ly + 11], fill=(238, 240, 238))
        d.text((lx, ly), label, font=fnt, fill=INK)


# ---------------------------------------------------------------- briefs
COL_W = 314
HDR_H = 23      # region header block (bar + following gap accounted inside)
ITEM_GAP = 7.5


def build_blocks(d, stories, hs, ls, hlead, llead):
    blocks = []
    by_region = {}
    for s in stories:
        by_region.setdefault(s["region"], []).append(s)
    hf, lf = font(SANS_B, hs), font(SANS, ls)
    for region in REGION_ORDER:
        items = by_region.get(region, [])
        if not items:
            continue
        blocks.append(("header", region, None, HDR_H))
        for s in items:
            hw = len(wrap(d, s["headline"], hf, COL_W))
            lw = len(wrap(d, s["label"], lf, COL_W))
            blocks.append(("item", region, s, hw * hlead + lw * llead + ITEM_GAP))
    return blocks


def partition(blocks, ncols):
    """Split the block sequence into ncols columns minimising the tallest
    column; a column may not end on a region header. Returns (cols, height)."""
    n = len(blocks)
    prefix = [0.0]
    for b in blocks:
        prefix.append(prefix[-1] + b[3])
    if ncols == 3:
        best = None
        for i in range(1, n - 1):
            if blocks[i - 1][0] == "header":
                continue
            for j in range(i + 1, n):
                if blocks[j - 1][0] == "header":
                    continue
                h = max(prefix[i], prefix[j] - prefix[i], prefix[n] - prefix[j])
                if best is None or h < best[0]:
                    best = (h, i, j)
        if best is None:
            return None, float("inf")
        h, i, j = best
        return [blocks[:i], blocks[i:j], blocks[j:]], h
    raise ValueError(ncols)


def fit_columns(d, stories, max_h, ncols):
    """Try type scales, largest first; keep the first whose optimal
    partition fits the zone height."""
    for hs, ls, hlead, llead in [(15.5, 12.5, 19, 15.5), (15, 12, 18.5, 15),
                                 (14.5, 12, 18, 15)]:
        blocks = build_blocks(d, stories, hs, ls, hlead, llead)
        cols, height = partition(blocks, ncols)
        if cols is not None and height <= max_h:
            return cols, (hs, ls, hlead, llead)
    return None, None


# ---------------------------------------------------------------- layout
def story_panel(d, x, y, w, h, s, scene_h, hsize, lsize, tag_size=12):
    """One picture story: scene on top (region/place as an overlay chip),
    then a serif headline and a sans label."""
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=RULE_C, width=1)
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, scene_h)
    tag = f"{s['region']} — {s['place'].upper()}"
    tf = font(SANS_B, tag_size - 2)
    tw_ = text_w(d, tag, tf)
    d.rectangle([x + 6, y + 6, x + 12 + tw_, y + 10 + tag_size], fill=INK)
    d.text((x + 9, y + 8), tag, font=tf, fill=(255, 252, 246))
    ty = y + scene_h + 7
    hf = font(SERIF_B, hsize)
    ty = draw_lines(d, x + 11, ty, wrap(d, s["headline"], hf, w - 22), hf, INK, hsize + 4)
    ty += 3
    lf = font(SANS, lsize)
    draw_lines(d, x + 11, ty, wrap(d, s["label"], lf, w - 22), lf, BODY, lsize + 3.5)


def strip_panel(d, x, y, w, h, s, scene_h=40):
    """One mini picture story for the pictorial strip: a wide flat scene,
    a region/place chip, then a serif headline (no label — the scene and
    the headline carry it)."""
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=RULE_C, width=1)
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, scene_h)
    tag = f"{s['region']} — {s['place'].upper()}"
    tf = font(SANS_B, 8.5)
    tw_ = text_w(d, tag, tf)
    d.rectangle([x + 5, y + 5, x + 10 + tw_, y + 18], fill=INK)
    d.text((x + 8, y + 7), tag, font=tf, fill=(255, 252, 246))
    hf = font(SERIF_B, 15.5)
    draw_lines(d, x + 9, y + scene_h + 6, wrap(d, s["headline"], hf, w - 18),
               hf, INK, 19)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    leads = DATA["leads"]
    picture = DATA["picture"]
    strip = DATA["strip"]

    briefs = list(DATA["stories"])
    BRIEF_Y, BRIEF_H, BRIEF_COLS = 664, 296, 3
    cols, scale = fit_columns(d, briefs, BRIEF_H, BRIEF_COLS)
    assert cols is not None, "briefs do not fit the briefs zone"

    total = len(leads) + len(picture) + len(strip) + len(briefs)
    regions = {s["region"] for s in leads + picture + strip + briefs}
    all_stories = [dict(s, lead=True) for s in leads] + picture + strip + briefs

    # ---- kicker
    kf = font(SANS_B, 13.5)
    d.text((MARGIN, 13), "ONE DAY'S WORLD NEWS", font=kf, fill=INK)
    right = f"{total} STORIES · {len(regions)} REGIONS · ALL OF IT FROM ONE DAY"
    d.text((W - MARGIN - text_w(d, right, kf), 13), right, font=kf, fill=RED)
    d.line([MARGIN, 36, W - MARGIN, 36], fill=INK, width=3)
    d.line([MARGIN, 41, W - MARGIN, 41], fill=INK, width=1)

    # ---- masthead
    title = "THE WORLD ON SUNDAY"
    size = 68
    while text_w(d, title, font(SERIF_B, size)) > CW and size > 30:
        size -= 2
    tf = font(SERIF_B, size)
    d.text(((W - text_w(d, title, tf)) / 2, 47), title, font=tf, fill=INK)

    # ---- date band: the day, huge, on red
    band_y, band_h = 114, 42
    d.rectangle([MARGIN, band_y, W - MARGIN, band_y + band_h], fill=RED)
    date = "SUNDAY 29 NOVEMBER 2026"
    df = font(SANS_B, 27)
    dw = spaced(d, date, df, 5)
    draw_spaced(d, (W - dw) / 2, band_y + 7, date, df, (255, 252, 246), 5)

    # ---- leads
    lw = (CW - 2 * 12) / 3
    for i, s in enumerate(leads):
        story_panel(d, MARGIN + i * (lw + 12), 162, lw, 144, s,
                    scene_h=54, hsize=19.5, lsize=12.5, tag_size=11.5)

    # ---- picture stories: a second row of three
    for i, s in enumerate(picture):
        story_panel(d, MARGIN + i * (lw + 12), 312, lw, 132, s,
                    scene_h=46, hsize=17, lsize=12, tag_size=10.5)

    # ---- pictorial strip: four mini picture stories
    sw = (CW - 3 * 12) / 4
    for i, s in enumerate(strip):
        strip_panel(d, MARGIN + i * (sw + 12), 450, sw, 102, s)

    # ---- strip: map (left) + UTC timeline (right)
    sy, sh = 560, 96
    map_w = 470
    d.rectangle([MARGIN, sy, MARGIN + map_w, sy + sh], fill=(238, 240, 238),
                outline=RULE_C, width=1)
    d.text((MARGIN + 9, sy + 4), "WHERE IT HAPPENED — ONE MARKER PER STORY",
           font=font(SANS_B, 10.5), fill=INK)
    cnt = f"{total} STORIES"
    d.text((MARGIN + map_w - 9 - text_w(d, cnt, font(SANS_B, 10.5)), sy + 4), cnt,
           font=font(SANS_B, 10.5), fill=RED)
    draw_map(d, MARGIN + 5, sy + 19, map_w - 10, sh - 23, all_stories)

    tx0 = MARGIN + map_w + 12
    d.rectangle([tx0, sy, W - MARGIN, sy + sh], fill=INK)
    d.text((tx0 + 11, sy + 5), "THE DAY IN UTC", font=font(SANS_B, 11.5), fill=(255, 252, 246))
    ey = sy + 19
    for ev in DATA["timeline"]:
        d.text((tx0 + 11, ey), ev["utc"], font=font(MONO_B, 11), fill=(240, 170, 90))
        d.text((tx0 + 56, ey + 1), ev["text"], font=font(SANS, 10.5), fill=(238, 236, 228))
        ey += 10.6

    # ---- briefs: three flowing columns with colour-blocked region headers
    hs, ls, hlead, llead = scale
    hf, lf = font(SANS_B, hs), font(SANS, ls)
    gap = (CW - BRIEF_COLS * COL_W) / (BRIEF_COLS - 1)
    for ci, col in enumerate(cols):
        x = MARGIN + ci * (COL_W + gap)
        y = BRIEF_Y
        for kind, region, payload, bh_ in col:
            if kind == "header":
                d.rectangle([x, y, x + COL_W, y + 19], fill=REGION_COLORS[region])
                d.text((x + 7, y + 3.5), region, font=font(SANS_B, 11.5), fill=(255, 252, 246))
                y += HDR_H
            else:
                story = payload
                y = draw_lines(d, x, y, wrap(d, story["headline"], hf, COL_W), hf, INK, hlead)
                y = draw_lines(d, x, y, wrap(d, story["label"], lf, COL_W), lf, BODY, llead)
                y += ITEM_GAP

    # ---- footer: the date check
    fy = 966
    d.line([MARGIN, fy, W - MARGIN, fy], fill=INK, width=2)
    check = ("DATE CHECK — every story here happened, or was first reported, on Sunday "
             "29 November 2026. Claims are labelled as claims.")
    cf = font(SANS_B, 12)
    d.text(((W - text_w(d, check, cf)) / 2, fy + 8), check, font=cf, fill=INK)
    src = "Compiled from the day's wire and newsroom reporting: Reuters · AP · SPA · BBC · Al Jazeera · Euronews · CNN · TechCrunch"
    d.text(((W - text_w(d, src, font(SANS, 9.5))) / 2, fy + 27), src, font=font(SANS, 9.5), fill=MUTED)

    out = os.path.join(ROOT, "entry.png")
    img.save(out, optimize=True)
    print(f"wrote {out}: {os.path.getsize(out)} bytes, brief scale={scale}, "
          f"{total} stories ({len(briefs)} briefs), {len(regions)} regions")


if __name__ == "__main__":
    main()
