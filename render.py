#!/usr/bin/env python3
"""Draw entry.png — a one-page broadsheet of Sunday 29 November 2026.

Reads tools/stories.json (every story verified against the day's reporting)
and renders a 1024x1024 front page: masthead with the date, three drawn lead
stories, a dotted world map with a marker per story, a UTC timeline, and the
remaining stories in regional columns. Pure PIL, no network, deterministic.
"""
import json
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = json.load(open(os.path.join(HERE, "stories.json")))

W = H = 1024
MARGIN = 28

PAPER = (247, 243, 232)
PANEL = (253, 251, 244)
INK = (26, 24, 22)
MUTED = (92, 88, 80)
RED = (163, 30, 38)
BLUE = (28, 66, 110)
GOLD = (178, 132, 30)
DOT = (133, 141, 148)
MARK = (190, 30, 40)

FD = "/usr/share/fonts/truetype"
SERIF_B = f"{FD}/liberation/LiberationSerif-Bold.ttf"
SERIF = f"{FD}/liberation/LiberationSerif-Regular.ttf"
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
    """Width of a string with extra per-character tracking."""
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
def scene_ballot(d, x, y, w, h):
    """A ballot paper sliding into a ballot box, Spanish colours beside it."""
    d.rectangle([x, y, x + w, y + h], fill=(231, 236, 242))
    # flag ribbon: red-gold-red on a pole, top-right
    px = x + w - 66
    d.rectangle([px, y + 8, px + 3, y + 44], fill=(70, 70, 76))
    fw, fh = 44, 26
    d.rectangle([px + 3, y + 10, px + 3 + fw, y + 10 + fh * 0.3], fill=(178, 34, 44))
    d.rectangle([px + 3, y + 10 + fh * 0.3, px + 3 + fw, y + 10 + fh * 0.7], fill=(232, 178, 32))
    d.rectangle([px + 3, y + 10 + fh * 0.7, px + 3 + fw, y + 10 + fh], fill=(178, 34, 44))
    # ballot box
    bx0, by0, bx1, by1 = x + w * 0.36, y + h * 0.52, x + w * 0.88, y + h - 10
    d.polygon([(bx0 - 8, by0), (bx1 + 8, by0), (bx1, by0 - 12), (bx0, by0 - 12)], fill=(52, 66, 88))
    d.rectangle([bx0, by0, bx1, by1], fill=(66, 82, 104))
    d.rectangle([bx0 + 14, by0 + 14, bx1 - 14, by0 + 20], fill=(240, 240, 240))
    slot_x = (bx0 + bx1) / 2
    d.rounded_rectangle([slot_x - 34, by0 - 14, slot_x + 34, by0 - 8], 3, fill=(20, 22, 26))
    # ballot paper above the slot, with a red cross
    pw, ph = 52, 40
    d.rectangle([slot_x - pw / 2, y + 8, slot_x + pw / 2, y + 8 + ph], fill=(253, 252, 248),
                outline=(150, 148, 140), width=1)
    cx, cy = slot_x, y + 8 + ph / 2
    d.line([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED, width=4)
    d.line([cx - 9, cy + 9, cx + 9, cy - 9], fill=RED, width=4)
    d.line([slot_x - pw / 2 + 7, y + 15, slot_x - pw / 2 + 20, y + 15], fill=(170, 168, 160), width=2)
    d.line([slot_x + 6, y + 40, slot_x + pw / 2 - 7, y + 40], fill=(170, 168, 160), width=2)


def scene_strait(d, x, y, w, h):
    """A tanker in a narrow strait between two headlands, a mine in the water."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 234, 214))
    d.ellipse([x + 14, y + 8, x + 40, y + 34], fill=(236, 186, 60))  # sun
    sea_y = y + h * 0.46
    d.rectangle([x, sea_y, x + w, y + h], fill=(38, 92, 142))
    # headlands: Iran (top-left into the channel) and Oman (bottom-right)
    d.polygon([(x, y), (x + w * 0.52, y), (x + w * 0.44, sea_y + 1), (x + w * 0.18, sea_y + 6),
               (x, sea_y + 12)], fill=(199, 168, 108))
    d.polygon([(x + w, y + h), (x + w * 0.60, y + h), (x + w * 0.66, sea_y + 26),
               (x + w, sea_y + 30)], fill=(199, 168, 108))
    # tanker
    tx, ty = x + w * 0.30, sea_y + h * 0.21
    tw = w * 0.46
    d.polygon([(tx, ty), (tx + tw, ty), (tx + tw - 16, ty + 15), (tx + 10, ty + 15)], fill=(30, 32, 38))
    d.rectangle([tx + 8, ty - 7, tx + tw - 8, ty], fill=(120, 34, 34))
    d.rectangle([tx + tw * 0.62, ty - 20, tx + tw * 0.78, ty - 7], fill=(245, 244, 240))
    d.rectangle([tx + tw * 0.66, ty - 27, tx + tw * 0.74, ty - 20], fill=(178, 34, 44))
    for i in range(3):  # wake
        wx = tx - 10 - i * 9
        d.line([wx, ty + 12 + i * 2, wx - 8, ty + 12 + i * 2], fill=(210, 228, 242), width=2)
    # naval mine, right of the ship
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
    d.ellipse([x + w - 52, y + 10, x + w - 26, y + 36], fill=(238, 232, 205))  # moon
    base = y + h
    sil = (17, 26, 48)
    heights = [0.34, 0.5, 0.42, 0.58, 0.38, 0.47, 0.33, 0.52, 0.4, 0.45]
    bw = w / len(heights)
    for i, hf in enumerate(heights):
        bx = x + i * bw
        d.rectangle([bx + 1, base - h * hf, bx + bw - 1, base], fill=sil)
    # Taipei 101: stacked, tapering tiers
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
    for i in range(26):  # lit windows
        wx = tx + 5 + (i * 37) % int(tw - 10)
        wy = base - 8 - (i * 23) % int(h * 0.66)
        d.rectangle([wx, wy, wx + 3, wy + 4], fill=(240, 200, 90))
    for i, hf in enumerate(heights):  # a few lit windows in the skyline too
        bx = x + i * bw + bw * 0.3
        d.rectangle([bx, base - h * hf * 0.6, bx + 3, base - h * hf * 0.6 + 4], fill=(240, 200, 90))
    # results badge: red disc, white check
    cx, cy, r = x + 30, y + h - 28, 17
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(178, 34, 44))
    d.line([cx - 8, cy, cx - 2, cy + 7], fill=(255, 255, 255), width=4)
    d.line([cx - 2, cy + 7, cx + 9, cy - 8], fill=(255, 255, 255), width=4)


SCENES = {"ballot": scene_ballot, "strait": scene_strait, "taipei": scene_taipei}


# ---------------------------------------------------------------- the map
def draw_map(d, x, y, w, h, stories):
    d.rectangle([x, y, x + w, y + h], fill=(238, 240, 238))
    lon0, lon1, lat1, lat0 = -180.0, 180.0, 76.0, -58.0

    def px(lon, lat):
        return (x + (lon - lon0) / (lon1 - lon0) * w,
                y + (lat1 - lat) / (lat1 - lat0) * h)

    step = 6.2
    nx = int(w / step)
    ny = int(h / step)
    for i in range(nx + 1):
        for j in range(ny + 1):
            lon = lon0 + (i * step) / w * (lon1 - lon0)
            lat = lat1 - (j * step) / h * (lat1 - lat0)
            if in_land(lon, lat):
                cx, cy = x + i * step, y + j * step
                d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=DOT)
    seen = set()
    for s in stories:
        key = (round(s["lon"]), round(s["lat"]))
        mx, my = px(s["lon"], s["lat"])
        r = 4.6 if s.get("lead") else 3.1
        d.ellipse([mx - r - 1.6, my - r - 1.6, mx + r + 1.6, my + r + 1.6], fill=(253, 251, 244))
        d.ellipse([mx - r, my - r, mx + r, my + r], fill=MARK)
        seen.add(key)
    for s in stories:
        if not s.get("lead"):
            continue
        mx, my = px(s["lon"], s["lat"])
        fnt = font(SANS_B, 10)
        label = s["place"].upper()
        tw_ = text_w(d, label, fnt)
        lx = min(max(mx - tw_ / 2, x + 3), x + w - tw_ - 3)
        ly = my + 8 if my < y + h - 22 else my - 20
        d.rectangle([lx - 2, ly - 1, lx + tw_ + 2, ly + 12], fill=(238, 240, 238))
        d.text((lx, ly), label, font=fnt, fill=INK)


# ---------------------------------------------------------------- layout
REGION_ORDER = ["EUROPE", "MIDDLE EAST", "ASIA-PACIFIC", "SOUTH ASIA", "AFRICA",
                "NORTH AMERICA", "LATIN AMERICA", "OCEANIA", "BUSINESS & TECH", "SPORT"]


def build_blocks(d, stories, hs, ls, hlead, llead, gap, header_h):
    """Turn the briefs into measured blocks: (kind, region, story, height)."""
    blocks = []
    by_region = {}
    for s in stories:
        by_region.setdefault(s["region"], []).append(s)
    hf, lf = font(SERIF_B, hs), font(SANS, ls)
    for region in REGION_ORDER:
        items = by_region.get(region, [])
        if not items:
            continue
        blocks.append(("header", region, None, header_h))
        for s in items:
            hw = len(wrap(d, s["headline"], hf, COL_W))
            lw = len(wrap(d, s["label"], lf, COL_W))
            blocks.append(("item", region, s, hw * hlead + lw * llead + gap))
    return blocks


def pack(blocks, limit):
    """Greedy column fill under a height limit; returns columns or None."""
    cols, cur, y = [], [], 0.0
    for i, b in enumerate(blocks):
        need = b[3]
        if b[0] == "header" and i + 1 < len(blocks):
            need += blocks[i + 1][3]
        if cur and y + need > limit:
            cols.append(cur)
            cur, y = [], 0.0
        cur.append(b)
        y += b[3]
    if cur:
        cols.append(cur)
    return cols


def fit_columns(d, stories, max_h, ncols):
    scales = [(11.5, 9.6, 13.8, 11.8, 6, 20), (11, 9.2, 13.2, 11.2, 5.5, 19),
              (10.5, 8.8, 12.6, 10.8, 5, 18), (10, 8.5, 12, 10.4, 4.5, 17)]
    for hs, ls, hlead, llead, gap, header_h in scales:
        blocks = build_blocks(d, stories, hs, ls, hlead, llead, gap, header_h)
        total = sum(b[3] for b in blocks)
        if len(pack(blocks, float(max_h))) > ncols:
            continue
        lo, hi = total / ncols, float(max_h)
        for _ in range(24):  # binary search the tightest workable limit
            mid = (lo + hi) / 2
            if len(pack(blocks, mid)) <= ncols:
                hi = mid
            else:
                lo = mid
        return pack(blocks, hi), (hs, ls, hlead, llead, gap, header_h)
    return None, None


COL_W = 233


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    leads = DATA["leads"]
    briefs = DATA["stories"]
    all_stories = [dict(s, lead=True) for s in leads] + briefs

    # ---- kicker
    kf = font(SANS_B, 12)
    d.text((MARGIN, 16), "ONE DAY'S WORLD NEWS", font=kf, fill=INK)
    right = "41 STORIES · 10 REGIONS · ALL OF IT FROM ONE DAY"
    d.text((W - MARGIN - text_w(d, right, kf), 16), right, font=kf, fill=RED)
    d.line([MARGIN, 38, W - MARGIN, 38], fill=INK, width=2)

    # ---- masthead
    title = "THE WORLD ON SUNDAY"
    size = 62
    while text_w(d, title, font(SERIF_B, size)) > W - 2 * MARGIN and size > 30:
        size -= 2
    tf = font(SERIF_B, size)
    d.text(((W - text_w(d, title, tf)) / 2, 44), title, font=tf, fill=INK)
    date = "SUNDAY 29 NOVEMBER 2026"
    df = font(SANS_B, 23)
    dw = spaced(d, date, df, 6)
    draw_spaced(d, (W - dw) / 2, 116, date, df, RED, 6)
    d.line([MARGIN, 112, (W - dw) / 2 - 16, 112], fill=INK, width=1)
    d.line([(W + dw) / 2 + 16, 112, W - MARGIN, 112], fill=INK, width=1)
    d.line([MARGIN, 140, W - MARGIN, 140], fill=INK, width=2)

    # ---- leads
    ly, lh = 148, 182
    lw = (W - 2 * MARGIN - 2 * 14) / 3
    for i, s in enumerate(leads):
        x = MARGIN + i * (lw + 14)
        d.rectangle([x, ly, x + lw, ly + lh], fill=PANEL, outline=(198, 192, 176), width=1)
        SCENES[s["scene"]](d, x + 1, ly + 1, lw - 2, 80)
        ty = ly + 88
        tag = f"{s['region']} — {s['place'].upper()}"
        d.text((x + 10, ty), tag, font=font(SANS_B, 10), fill=RED)
        ty += 14
        hf = font(SERIF_B, 18)
        ty = draw_lines(d, x + 10, ty, wrap(d, s["headline"], hf, lw - 20), hf, INK, 21)
        ty += 2
        lf = font(SANS, 10.5)
        draw_lines(d, x + 10, ty, wrap(d, s["label"], lf, lw - 20), lf, (58, 56, 52), 12.5)

    # ---- map (left) and timeline (right) share one band
    my, mh = 340, 198
    map_w = 618
    d.rectangle([MARGIN, my, MARGIN + map_w, my + mh], fill=(238, 240, 238),
                outline=(198, 192, 176), width=1)
    draw_map(d, MARGIN + 6, my + 17, map_w - 12, mh - 21, all_stories)
    d.text((MARGIN + 10, my + 3), "WHERE IT HAPPENED — ONE MARKER PER STORY",
           font=font(SANS_B, 10.5), fill=INK)
    cnt = f"{len(all_stories)} STORIES"
    d.text((MARGIN + map_w - 10 - text_w(d, cnt, font(SANS_B, 10.5)), my + 3), cnt,
           font=font(SANS_B, 10.5), fill=RED)

    tx0 = MARGIN + map_w + 14
    d.rectangle([tx0, my, W - MARGIN, my + mh], fill=PANEL, outline=(198, 192, 176), width=1)
    d.text((tx0 + 12, my + 8), "THE DAY IN UTC", font=font(SANS_B, 12), fill=INK)
    d.line([tx0 + 12, my + 27, W - MARGIN - 12, my + 27], fill=INK, width=1)
    ey = my + 36
    for ev in DATA["timeline"]:
        d.text((tx0 + 12, ey), ev["utc"], font=font(MONO_B, 11.5), fill=RED)
        lines = wrap(d, ev["text"], font(SANS, 9.5), W - MARGIN - tx0 - 76)
        draw_lines(d, tx0 + 66, ey + 1, lines, font(SANS, 9.5), (58, 56, 52), 11.5)
        ey += max(1, len(lines)) * 11.5 + 6.5

    # ---- columns of briefs
    cy, ch = 550, 418
    ncols = 4
    gap = (W - 2 * MARGIN - ncols * COL_W) / (ncols - 1)
    cols, scale = fit_columns(d, briefs, ch, ncols)
    assert cols is not None, "briefs do not fit the columns band"
    hs, ls, hlead, llead, igap, header_h = scale
    hf, lf = font(SERIF_B, hs), font(SANS, ls)
    for ci, col in enumerate(cols):
        x = MARGIN + ci * (COL_W + gap)
        y = cy
        for kind, region, payload, bh in col:
            if kind == "header":
                d.line([x, y + 2, x + COL_W, y + 2], fill=INK, width=1)
                d.text((x, y + 5), region, font=font(SANS_B, 11.5), fill=RED)
                y += header_h
            else:
                story = payload
                y = draw_lines(d, x, y, wrap(d, story["headline"], hf, COL_W), hf, INK, hlead)
                y = draw_lines(d, x, y, wrap(d, story["label"], lf, COL_W), lf, (70, 67, 62), llead)
                y += igap

    # ---- footer: the date check
    fy = 976
    d.line([MARGIN, fy, W - MARGIN, fy], fill=INK, width=2)
    check = ("DATE CHECK — every story here happened, or was first reported, on Sunday "
             "29 November 2026. Claims are labelled as claims.")
    cf = font(SANS_B, 10.5)
    lines = wrap(d, check, cf, W - 2 * MARGIN - 40)
    ly2 = fy + 7
    for ln in lines:
        d.text(((W - text_w(d, ln, cf)) / 2, ly2), ln, font=cf, fill=INK)
        ly2 += 13
    src = "Compiled from the day's wire and newsroom reporting: Reuters · AP · SPA · BBC · Al Jazeera · Euronews · CNN · TechCrunch"
    d.text(((W - text_w(d, src, font(SANS, 9))) / 2, ly2 + 2), src, font=font(SANS, 9), fill=MUTED)

    out = os.path.join(ROOT, "entry.png")
    img.save(out, optimize=True)
    print(f"wrote {out}: {os.path.getsize(out)} bytes, column scale={scale}")


if __name__ == "__main__":
    main()
