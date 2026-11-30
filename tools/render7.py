#!/usr/bin/env python3
"""Draw entry.png v7 — a typeset edition of the Sunday 29 November 2026
front page. Same verified stories as v6 plus five restored briefs (41
stories), laid out as real HTML/CSS and rendered with WeasyPrint, then
rasterised at 96 dpi to exactly 1024x1024. The dotted world map is drawn
by render.py's PIL map code and embedded as a data URI. Deterministic:
same inputs, same bytes out.
"""
import base64
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import render as R  # v6 PIL module: DATA, REGION_COLORS, REGION_ORDER, draw_map
from PIL import Image, ImageDraw

DATA = R.DATA


def hexcol(rgb):
    return "#%02X%02X%02X" % rgb


def map_data_uri():
    stories = ([dict(s, lead=True) for s in DATA["leads"]] + DATA["picture"]
               + DATA["stories"] + DATA.get("flashes", []))
    img = Image.new("RGB", (464, 76), (238, 240, 238))
    d = ImageDraw.Draw(img)
    R.draw_map(d, 0, 0, 464, 76, stories)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


# ---------------------------------------------------------------- scenes
def svg_strait():
    return """<svg viewBox="0 0 316 56" width="100%" height="56" xmlns="http://www.w3.org/2000/svg">
<rect width="316" height="34" fill="#DCE9EC"/><rect y="34" width="316" height="22" fill="#2E6E8E"/>
<circle cx="282" cy="10" r="6" fill="#E8B33C"/>
<path d="M0 40 Q 16 36 32 40 T 64 40 T 96 40 T 128 40 T 160 40 T 192 40 T 224 40 T 256 40 T 288 40 T 316 40" stroke="#BFD9E4" fill="none" stroke-width="1.6"/>
<path d="M0 48 Q 16 44 32 48 T 64 48 T 96 48 T 128 48 T 160 48 T 192 48 T 224 48 T 256 48 T 288 48 T 316 48" stroke="#9CC2D4" fill="none" stroke-width="1.4"/>
<polygon points="96,33 208,33 196,42 108,42" fill="#26303A"/>
<rect x="118" y="27" width="62" height="6" fill="#46525E"/>
<rect x="128" y="20" width="16" height="7" fill="#5A6874"/>
<rect x="168" y="19" width="7" height="9" fill="#B03030"/>
<circle cx="238" cy="42" r="6.5" fill="#14181C"/>
<path d="M238 33v-4M231 36l-3-3M245 36l3-3M230 42h-4M246 42h4" stroke="#14181C" stroke-width="1.8"/>
<path d="M214 30 Q 226 24 238 33" stroke="#C0392B" stroke-width="1.6" stroke-dasharray="3 2.4" fill="none"/>
</svg>"""


def svg_taipei():
    return """<svg viewBox="0 0 316 56" width="100%" height="56" xmlns="http://www.w3.org/2000/svg">
<rect width="316" height="56" fill="#E9E5D9"/>
<polygon points="30,6 52,14 8,14" fill="#B03030"/><polygon points="86,6 108,14 64,14" fill="#1D4ED8"/>
<polygon points="142,6 164,14 120,14" fill="#B03030"/><polygon points="198,6 220,14 176,14" fill="#1D4ED8"/>
<polygon points="254,6 276,14 232,14" fill="#B03030"/>
<g fill="#2C7873"><rect x="146" y="8" width="24" height="6"/><rect x="148" y="15" width="20" height="7"/><rect x="150" y="23" width="16" height="7"/><rect x="152" y="31" width="12" height="7"/><rect x="154" y="39" width="9" height="8"/></g>
<rect x="157" y="2" width="2.4" height="6" fill="#2C7873"/>
<rect x="52" y="34" width="52" height="18" rx="2" fill="#FDFBF4" stroke="#8A8474"/>
<rect x="60" y="30" width="36" height="5" fill="#5A5348"/>
<path d="M66 43 l6 6 l12 -12" stroke="#15803D" stroke-width="3.4" fill="none"/>
<rect x="216" y="34" width="52" height="18" rx="2" fill="#FDFBF4" stroke="#8A8474"/>
<rect x="224" y="30" width="36" height="5" fill="#5A5348"/>
<path d="M230 43 l6 6 l12 -12" stroke="#15803D" stroke-width="3.4" fill="none"/>
<rect y="52" width="316" height="4" fill="#CFC8B4"/>
</svg>"""


def svg_myanmar():
    return """<svg viewBox="0 0 316 40" width="100%" height="40" xmlns="http://www.w3.org/2000/svg">
<rect width="316" height="40" fill="#EFE6D8"/>
<g fill="#7A5A20" transform="translate(30,1) scale(1.3)"><polygon points="70,38 86,22 102,38"/><polygon points="76,24 86,12 96,24"/><polygon points="81,14 86,5 91,14"/><rect x="84.6" y="1" width="2.8" height="5"/></g>
<g fill="#8A8474" opacity="0.75"><circle cx="168" cy="11" r="6"/><circle cx="182" cy="8" r="8.4"/><circle cx="198" cy="10" r="6.4"/></g>
<g stroke="#8A8474" stroke-width="1.6" opacity="0.8"><path d="M112 26 q10 -8 20 -4" fill="none"/><path d="M238 30 q12 -9 24 -5" fill="none"/></g>
<rect y="37" width="316" height="3" fill="#C9BBA98"/>
</svg>"""


def svg_missiles():
    return """<svg viewBox="0 0 316 40" width="100%" height="40" xmlns="http://www.w3.org/2000/svg">
<rect width="316" height="40" fill="#3A4A63"/>
<path d="M20 38 Q 90 2 150 20" stroke="#E8B33C" stroke-width="1.8" fill="none" stroke-dasharray="4 2.6"/>
<path d="M60 38 Q 140 8 205 24" stroke="#E8B33C" stroke-width="1.8" fill="none" stroke-dasharray="4 2.6"/>
<path d="M120 38 Q 190 14 250 26" stroke="#E8B33C" stroke-width="1.8" fill="none" stroke-dasharray="4 2.6"/>
<g fill="#F2D38A"><path d="M150 14 l2.2 4.4 4.4 2.2 -4.4 2.2 -2.2 4.4 -2.2 -4.4 -4.4 -2.2 4.4 -2.2z"/><path d="M205 18 l1.8 3.6 3.6 1.8 -3.6 1.8 -1.8 3.6 -1.8 -3.6 -3.6 -1.8 3.6 -1.8z"/><path d="M250 20 l1.8 3.6 3.6 1.8 -3.6 1.8 -1.8 3.6 -1.8 -3.6 -3.6 -1.8 3.6 -1.8z"/></g>
<rect y="36" width="316" height="4" fill="#232D3F"/>
</svg>"""


def svg_drones():
    return """<svg viewBox="0 0 316 40" width="100%" height="40" xmlns="http://www.w3.org/2000/svg">
<rect width="316" height="40" fill="#232A35"/>
<circle cx="284" cy="9" r="5.4" fill="#E8E4DA"/>
<g stroke="#C8CDD4" stroke-width="2" fill="none"><path d="M60 10 l16 12 M76 10 l-16 12"/><path d="M140 6 l14 10 M154 6 l-14 10"/><path d="M216 12 l15 11 M231 12 l-15 11"/></g>
<circle cx="150" cy="24" r="13" stroke="#C0392B" stroke-width="1.6" stroke-dasharray="3.4 2.6" fill="none"/>
<rect y="36" width="316" height="4" fill="#151A21"/>
</svg>"""


SVG_SCENES = {"strait": svg_strait, "taipei": svg_taipei, "myanmar": svg_myanmar,
              "missiles": svg_missiles, "drones": svg_drones}


def spain_bars():
    rows = [("PP", 133, "#1D4ED8"), ("PSOE", 115, "#C0392B"), ("VOX", 52, "#3E7C3A")]
    out = ['<div class="bars">']
    for name, seats, color in rows:
        w = seats / 350 * 100
        out.append(
            f'<div class="brow"><span class="bp">{name}</span>'
            f'<span class="track"><span class="fill" style="width:{w:.1f}%;background:{color}"></span>'
            f'<span class="maj"></span></span><span class="bn">{seats}</span></div>')
    out.append('<div class="bcap">SEATS OF 350 · DASHED LINE = 176, A MAJORITY</div></div>')
    return "".join(out)


CSS = """
@page { size: 1024px 1024px; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; padding: 8px 26px 0 26px; font-family: 'Liberation Sans', sans-serif;
       color: #1A1816; background: #F7F3E8; }
.kick { display: flex; justify-content: space-between; font-weight: bold; font-size: 12.5px; }
.kick .r { color: #A31E26; }
.rule3 { border-top: 3px solid #1A1816; margin-top: 5px; }
.rule1 { border-top: 1px solid #1A1816; margin-top: 2px; }
h1 { font-family: 'Liberation Serif', serif; font-size: 54px; text-align: center;
     margin: 5px 0 5px 0; letter-spacing: 0.5px; }
.band { background: #A31E26; color: #FFFCF6; text-align: center; font-weight: bold;
        font-size: 23px; letter-spacing: 5px; padding: 4px 0 5px 0; }
.row { display: flex; gap: 12px; margin-top: 10px; }
.card { flex: 1; border: 1px solid #C6C0B0; background: #FDFBF4; padding: 6px 10px 5px 10px; }
.scene { position: relative; }
.chip { position: absolute; top: 5px; left: 5px; background: #1A1816; color: #FFFCF6;
        font-size: 8.5px; font-weight: bold; padding: 2px 5px; letter-spacing: 0.4px; }
.chipst { display: inline-block; background: #1A1816; color: #FFFCF6; font-size: 8.5px;
          font-weight: bold; padding: 2px 5px; letter-spacing: 0.4px; margin-bottom: 4px; }
.card h2 { font-family: 'Liberation Serif', serif; font-size: 17.5px; line-height: 1.13;
           margin: 4px 0 3px 0; }
.card p { font-size: 11px; line-height: 1.3; color: #38352F; margin: 0; }
.pic h2 { font-size: 15px; }
.pic p { font-size: 10.8px; }
.bars { padding-top: 2px; }
.brow { display: flex; align-items: center; margin-bottom: 3.5px; }
.bp { width: 36px; font-size: 10px; font-weight: bold; }
.track { position: relative; flex: 1; height: 12.5px; background: #E7E2D2; }
.fill { position: absolute; left: 0; top: 0; height: 12.5px; }
.maj { position: absolute; left: 50.29%; top: -1.5px; height: 15.5px; border-left: 2px dashed #55504A; }
.bn { width: 30px; text-align: right; font-size: 11.5px; font-weight: bold; }
.bcap { font-size: 7.8px; color: #5C584F; letter-spacing: 0.6px; margin-top: 1px; }
.strip { display: flex; gap: 12px; margin-top: 10px; }
.mapbox { width: 470px; background: #EEF0EE; border: 1px solid #C6C0B0; padding: 4px 8px 3px 8px; }
.maphead { display: flex; justify-content: space-between; font-size: 10px; font-weight: bold;
           margin-bottom: 3px; }
.maphead .n { color: #A31E26; }
.tlbox { flex: 1; background: #1A1816; color: #EDEBE4; padding: 4px 11px 4px 11px; }
.tlhead { font-size: 11px; font-weight: bold; color: #FFFCF6; margin-bottom: 2px; }
.tl { font-size: 10.1px; line-height: 1.35; }
.tl .t { font-family: 'Liberation Mono', monospace; font-weight: bold; color: #F0AA5A;
         margin-right: 8px; }
.briefs { margin-top: 9px; column-count: 3; column-gap: 24px; }
.rh { color: #FFFCF6; font-weight: bold; font-size: 11px; padding: 2.5px 7px;
      margin: 0 0 5px 0; break-after: avoid; }
.b { break-inside: avoid; margin-bottom: 5.5px; }
.b h3 { font-size: 12px; line-height: 1.15; margin: 0 0 1px 0; }
.b p { font-size: 10.5px; line-height: 1.26; color: #38352F; margin: 0; }
.wire { margin-top: 7px; }
.wirehead { background: #1A1816; color: #FFFCF6; font-size: 8.5px; font-weight: bold;
            letter-spacing: 1.2px; padding: 3.5px 6px; }
.wrow { display: flex; gap: 24px; margin-top: 3.5px; }
.w { flex: 1; font-size: 10px; font-weight: bold; white-space: nowrap; overflow: hidden; }
footer { border-top: 2px solid #1A1816; margin-top: 7px; padding-top: 4px; text-align: center; }
.fc { font-weight: bold; font-size: 11px; }
.fs { font-size: 9px; color: #5C584F; margin-top: 2px; }
"""


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def card(s, pic=False):
    chip = f'{esc(s["region"])} — {esc(s["place"].upper())}'
    if s["scene"] == "results":
        return (f'<div class="card"><span class="chipst">{chip}</span>{spain_bars()}'
                f'<h2>{esc(s["headline"])}</h2><p>{esc(s["label"])}</p></div>')
    scene = SVG_SCENES[s["scene"]]()
    return (f'<div class="card{" pic" if pic else ""}"><div class="scene">{scene}'
            f'<span class="chip">{chip}</span></div>'
            f'<h2>{esc(s["headline"])}</h2><p>{esc(s["label"])}</p></div>')


def build_html():
    total = len(DATA["leads"]) + len(DATA["picture"]) + len(DATA["stories"]) + len(DATA["flashes"])
    by_region = {}
    for s in DATA["stories"]:
        by_region.setdefault(s["region"], []).append(s)
    brief_html = []
    for region in R.REGION_ORDER:
        items = by_region.get(region, [])
        if not items:
            continue
        brief_html.append(f'<div class="rh" style="background:{hexcol(R.REGION_COLORS[region])}">{region}</div>')
        for s in items:
            brief_html.append(f'<div class="b"><h3>{esc(s["headline"])}</h3><p>{esc(s["label"])}</p></div>')
    wire_html = []
    fl = DATA["flashes"]
    for r in range(4):
        cells = []
        for s in fl[r * 3:(r + 1) * 3]:
            cells.append(f'<div class="w"><span style="color:{hexcol(R.REGION_COLORS[s["region"]])}">'
                         f'{esc(s["region"])} — </span>{esc(s["headline"])}</div>')
        wire_html.append(f'<div class="wrow">{"".join(cells)}</div>')
    tl = "".join(f'<div class="tl"><span class="t">{esc(e["utc"])}</span>{esc(e["text"])}</div>'
                 for e in DATA["timeline"])
    leads = "".join(card(s) for s in DATA["leads"])
    pics = "".join(card(s, pic=True) for s in DATA["picture"])
    return f"""<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="kick"><span>ONE DAY'S WORLD NEWS</span><span class="r">{total} STORIES · 10 REGIONS · 16 FIELDS — ALL OF IT FROM ONE DAY</span></div>
<div class="rule3"></div><div class="rule1"></div>
<h1>THE WORLD ON SUNDAY</h1>
<div class="band">SUNDAY 29 NOVEMBER 2026</div>
<div class="row">{leads}</div>
<div class="row">{pics}</div>
<div class="strip"><div class="mapbox"><div class="maphead"><span>WHERE IT HAPPENED — ONE MARKER PER STORY</span><span class="n">{total} STORIES</span></div><img src="{map_data_uri()}" width="452"/></div>
<div class="tlbox"><div class="tlhead">THE DAY IN UTC</div>{tl}</div></div>
<div class="briefs">{"".join(brief_html)}</div>
<div class="wire"><div class="wirehead">WIRE FLASHES — THE REST OF THE DAY, ONE LINE EACH</div>{"".join(wire_html)}</div>
<footer><div class="fc">DATE CHECK — every story here happened, or was first reported, on Sunday 29 November 2026. Claims are labelled as claims.</div>
<div class="fs">Compiled from the day's wire and newsroom reporting: Reuters · AP · SPA · BBC · Al Jazeera · Euronews · CNN · TechCrunch</div></footer>
</body></html>"""


def main():
    from weasyprint import HTML
    import pymupdf
    html = build_html()
    pdf = "/tmp/ni29v7.pdf"
    HTML(string=html, base_url=HERE).write_pdf(pdf)
    doc = pymupdf.open(pdf)
    assert len(doc) == 1, f"expected 1 page, got {len(doc)}"
    pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(96 / 72, 96 / 72))
    assert (pix.width, pix.height) == (1024, 1024), (pix.width, pix.height)
    out = os.path.join(ROOT, "entry.png")
    pix.save(out)
    total = len(DATA["leads"]) + len(DATA["picture"]) + len(DATA["stories"]) + len(DATA["flashes"])
    print(f"wrote {out}: {os.path.getsize(out)} bytes, {total} stories (typeset edition)")


if __name__ == "__main__":
    main()
