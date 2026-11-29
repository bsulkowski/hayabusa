"""Board generator: draws the Hayabusa board as SVG and prepares print files.

For every language (EN, PL) and colour version (dark, light) it writes:
  board/board[-light][_pl].svg        - the whole board on one page (268 x 200 mm)
  board/board[-light][_pl]_a2.pdf     - A2 board from 4 A4 sheets (2 x 2, landscape)
  board/board[-light][_pl]_a3.pdf     - A3 board from 2 A4 sheets (side by side, portrait)
and also board/board[_pl].png (preview) and board/qrcode[_pl].svg.

On the multi-sheet PDFs the margin is trimmed on both sides of every join, along
the dashed lines, and the sheets are butted together (taped on the back, the join
works as a hinge). The joins run between hex centres, never through them.

Requires: Python 3, segno (QR codes); rsvg-convert for PDF and PNG
(on Windows e.g. in WSL: sudo apt install librsvg2-bin) and the Exo 2 and
Orbitron fonts installed (Google Fonts, OFL licence).

    pip install segno
    python board_svg.py            # everything into ../board
    python board_svg.py --svg-only # only SVG, without rsvg-convert
"""
import argparse
import base64
import math
import os
import shutil
import subprocess
import tempfile

import segno

VERSION = "1.0.1"

# --- geometry (millimetres, scale of the one-page board) ---------------------
S = 10.0                     # hex side; hexes are pointy-top
R3 = math.sqrt(3)
RADIUS = 6                   # rings 0..6
PAGE_W, PAGE_H = 290.0, 200.0
# Joins between printed sheets, relative to the Sun: halfway between hex centres,
# right of the Sun (clear of the labels on the left) and below it.
SEAM_X = 1.5 * R3 * S / 2    # vertical join, between the 1st and 2nd column of centres
SEAM_Y = 1.5 * S / 2         # horizontal join (A2), between the rows of centres
LEFT = PAGE_W / 2 - SEAM_X - (RADIUS + 0.5) * R3 * S   # left page edge to board corner:
                             # puts the vertical join in the middle of the page
SUN = (LEFT + (RADIUS + 0.5) * R3 * S, PAGE_H / 2)
IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "board", "images")
ROTATION = 0                 # sectors as on a clock face: 12 at the top

URL = {"en": "https://bsulkowski.pl/hayabusa", "pl": "https://bsulkowski.pl/pl/hayabusa"}

TEXT = {   # noqa: E501
    "en": dict(title="Hayabusa", subtitle=["a game board of the", "inner Solar System"],
               mars="Mars", earth="Earth", venus="Venus", mercury="Mercury", ceres="Ceres", vesta="Vesta",
               belt="asteroid belt", credits="images: NASA", hex_size="0.5 AU",
               version=f"board v{VERSION}", sheet="sheet"),
    "pl": dict(title="Hayabusa", subtitle=["plansza do gier", "w wewnętrznym", "Układzie Słonecznym"],
               mars="Mars", earth="Ziemia", venus="Wenus", mercury="Merkury", ceres="Ceres", vesta="Westa",
               belt="pas planetoid", credits="zdjęcia: NASA", hex_size="0,5 j.a.",
               version=f"plansza v{VERSION}", sheet="arkusz"),
}

NAVY, ORANGE, SUN_YELLOW = "#000040", "#ff8000", "#ffff60"
EXO, ORBITRON = "'Exo 2', sans-serif", "Orbitron, sans-serif"
THEMES = {
    # Both versions darken outwards, as sunlight weakens with distance from the Sun.
    # rings: fill per ring 0-3; belt: even and odd sectors; text colours per ring 1-3.
    # Text contrast (WCAG): the Earth and Mars alike, Venus and Mercury paler on purpose
    # (about 8.5 and 4.1 in both versions). Accent: dice labels and sector borders.
    # Lines between hexes: one ink, light on the dark board and dark on the light one,
    # laid semi-transparently over the fills, so every edge differs from its hexes by
    # the same step whatever their colour.
    "dark": dict(rings={0: "#6060ff", 1: "#3030ff", 2: "#0000ff", 3: "#000080"},
                 belt=("#000040", "#000000"), line=("#a0a0ff", 0.35),
                 ring_text={1: "#c0c0ff", 2: "#ffffff", 3: "#b8b8ff"}, belt_text="#8080ff",
                 accent=ORANGE, sun_stroke=None, planet_veil=0, page="#ffffff", ink=NAVY),
    "light": dict(rings={0: "#ffffff", 1: "#f0f0ff", 2: "#e0e0ff", 3: "#d0d0ff"},
                  belt=("#c0c0ff", "#b0b0ff"), line=(NAVY, 0.35),
                  ring_text={1: "#6868d0", 2: "#2828b0", 3: "#2020a0"}, belt_text="#4020a0",
                  accent="#a03800", sun_stroke=ORANGE, planet_veil=0.4, page="#ffffff", ink=NAVY),
}
# the dark board on a black page: everything around the board is space too
THEMES["black"] = dict(THEMES["dark"], page="#000000", ink="#e0e0ff")

# Dice labels in the asteroid belt. Sectors come in pairs spanning 60 degrees:
# an even sector of 8 hexes and an odd one of 7 without "4": that result in an odd
# sector means rolling both dice again, so all 90 hexes have the same chance
# (6 rerolls out of 12 x 8 = 96 results). The d8 result tells the ring in both:
# 1-2 ring 4, 3-5 ring 5, 6-8 ring 6. The pair below is sectors 12 and 1
# with sector 12 at the top; the others are the same pair turned by 60 degrees.
# Hex positions are axial coordinates (q, r); d8 result -> hex.
EVEN = {"1": (1, -4), "2": (2, -4), "3": (2, -5), "4": (3, -5),
        "5": (4, -5), "6": (4, -6), "7": (5, -6), "8": (6, -6)}
ODD = {"1": (3, -4), "2": (4, -4), "3": (5, -5), "5": (5, -4),
       "6": (6, -5), "7": (6, -4), "8": (6, -3)}
BIG = "2"   # the sector number stands in the hex of d8 result 2

SMALL, BIG_SIZE, SECTOR, PLANET, MINOR = 4.23, 11.29, 9.0, 7.06, 4.23   # font sizes (mm)


def turn(h, k):
    """Axial hex coordinates turned k times by 60 degrees clockwise."""
    q, r = h
    for _ in range(k % 6):
        q, r = -r, q + r
    return q, r


def ring(h):
    q, r = h
    return max(abs(q), abs(r), abs(q + r))


def centre(h):
    q, r = h
    return R3 * S * (q + r / 2), 1.5 * S * r


def belt_sectors():
    """hex -> (sector number, d8 label, sector parity) for all 90 belt hexes."""
    out = {}
    for k in range(6):
        even, odd = 2 * k or 12, 2 * k + 1
        for number, layout in ((even, EVEN), (odd, ODD)):
            for label, h in layout.items():
                out[turn(h, k)] = (number, label, number % 2)
    assert len(out) == 90
    return out


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def dimension(x0, x1, y, label, ink):
    """Dimension line from x0 to x1 with end ticks, its label below."""
    return (f'<path d="M{fmt(x0)},{fmt(y)} H{fmt(x1)} M{fmt(x0)},{fmt(y - 1.2)} v2.4 M{fmt(x1)},{fmt(y - 1.2)} v2.4" '
            f'fill="none" stroke="{ink}" stroke-width="0.3"/>' + text((x0 + x1) / 2, y + 4.4, label, 3.2, ink))


def shade(colour, k):
    """colour darkened (k < 1) or lightened towards white (k > 1)."""
    c = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    c = [v * k if k <= 1 else v + (255 - v) * (k - 1) for v in c]
    return "#" + "".join(f"{round(min(255, max(0, v))):02x}" for v in c)


def die(cx, cy, r, faces, number, colour, body):
    """A die seen face-on, the face with the number towards the viewer: edges and number in
    the colour of the dice labels, the body in the colour of the hex, so the number looks as
    on the board. faces 12: a dodecahedron (pentagon in a decagon outline),
    faces 8: an octahedron (triangle in a hexagon outline). r: outline radius."""
    def pt(radius, deg):
        a = math.radians(deg - 90)
        return cx + radius * math.cos(a), cy + radius * math.sin(a)

    def poly(points, fill):
        return (f'<polygon points="{" ".join(f"{fmt(x)},{fmt(y)}" for x, y in points)}" fill="{fill}" '
                f'stroke="{colour}" stroke-width="{fmt(r * 0.07)}" stroke-linejoin="round"/>')

    out = []
    if faces == 12:
        rf = r / ((1 + math.sqrt(5)) / 2)          # front face; the outline is golden-ratio larger
        front = [pt(rf, 72 * k) for k in range(5)]
        for k in range(5):                         # the five faces around the front one
            out.append(poly([front[k], pt(r, 72 * k), pt(r, 72 * k + 36), pt(r, 72 * k + 72), front[(k + 1) % 5]],
                            shade(body, 0.8 if k in (1, 2) else 0.9)))
        out.append(poly(front, body))
        size, dy = rf * 0.95, rf * 0.2
    else:
        front = [pt(r, 120 * k) for k in range(3)]
        for k in range(3):                         # the three faces around the front one
            out.append(poly([front[k], pt(r, 120 * k + 60), front[(k + 1) % 3]],
                            shade(body, 0.8 if k == 1 else 0.9)))
        out.append(poly(front, body))
        size, dy = r * 0.62, r * 0.12
    out.append(f'<text x="{fmt(cx)}" y="{fmt(cy + dy)}" font-family="{ORBITRON}" font-size="{fmt(size)}" '
               f'font-weight="bold" fill="{colour}" text-anchor="middle" dominant-baseline="central">{number}</text>')
    return "".join(out)


def hex_corner(cx, cy, i, s=S):
    a = math.radians(60 * i - 30)
    return (round(cx + s * math.cos(a), 3), round(cy + s * math.sin(a), 3))


def hex_points(cx, cy, s):
    pts = [(cx + s * math.cos(math.radians(60 * i - 30)), cy + s * math.sin(math.radians(60 * i - 30)))
           for i in range(6)]
    return " ".join(f"{fmt(x)},{fmt(y)}" for x, y in pts)


BOXES = []   # (x0, y0, x1, y1, text, size) of every horizontal text, for the seam check


def text(x, y, s, size, fill, font=EXO, rotate=0, anchor="middle"):
    if not rotate:
        w = len(s) * size * (0.72 if font == ORBITRON else 0.55)
        x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
        BOXES.append((x0, y - size * 0.4, x0 + w, y + size * 0.4, s, size))
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    rot = f' transform="rotate({fmt(rotate)} {fmt(x)} {fmt(y)})"' if rotate else ""
    return (f'<text x="{fmt(x)}" y="{fmt(y)}" font-family="{font}" font-size="{fmt(size)}" fill="{fill}" '
            f'text-anchor="{anchor}" dominant-baseline="central"{rot}>{s}</text>')


def arrows(x, y, n, fill):
    """n heavy arrows pointing right (direction of orbital motion), centred at (x, y)."""
    w, gap = 5.6, 1.0
    out, x0 = [], x - (n * w + (n - 1) * gap) / 2
    for i in range(n):
        a = x0 + i * (w + gap)
        d = (f"M{fmt(a)},{fmt(y - 0.75)} h2.8 v-1.6 l2.8,2.35 l-2.8,2.35 v-1.6 h-2.8 z")
        out.append(f'<path d="{d}" fill="{fill}"/>')
    return "".join(out)


def qr_path(url, x, y, size, rotate, fill):
    """QR code as one path, size x size mm, top left corner at (x, y), turned about its centre."""
    qr = segno.make(url, error="m", boost_error=False)
    m = qr.matrix
    n = len(m)
    u = size / n
    d = "".join(f"M{fmt(x + c * u)},{fmt(y + r * u)}h{fmt(u)}v{fmt(u)}h{fmt(-u)}z"
                for r, row in enumerate(m) for c, v in enumerate(row) if v)
    cx, cy = x + size / 2, y + size / 2
    return f'<path d="{d}" fill="{fill}" transform="rotate({fmt(rotate)} {fmt(cx)} {fmt(cy)})"/>'


# Scales of the printed board: the grid (0.5 AU per ring) and, separately, the
# planets with their orbits. The grid scale is a Human Scale Numbers value; the
# planet scale is chosen for easy reckoning (1 mm = 60 km on A2).
AU_KM = 149597870.7
GRID_SCALE = {"a2": 2.5e12, "a3": 3.2e12}     # 1 : n
PLANET_SCALE_A2 = 60e6                        # 1 : n on A2; other formats follow


def print_scale(fmt_name):
    """Scale factor from the one-page board (mm) to the printed format (mm)."""
    return 0.5 * AU_KM * 1e6 / GRID_SCALE[fmt_name] / (R3 * S)


# Station spaces: the Earth (top right, only a part fits) and Mars (bottom right),
# Ceres and Vesta (left). Planets and their orbits share one scale, KM_PER_MM. The
# dashed circle is a low orbit: 400 km up at the Earth (like the ISS) and Mars;
# at Ceres and Vesta the low-altitude mapping orbit of the Dawn probe, 385 and 210 km.
# Photos are read from board/images/<name>.jpg or .png (square, the planet filling
# the frame); without them the disc is drawn in a plain colour.
PLACEHOLDER = {"earth": ("#3a78c8", "#0b2a5a"), "mars": ("#c86a40", "#5a2410"), "ceres": ("#a0a0a0", "#3a3a3a"),
               "vesta": ("#b0a490", "#45403a")}
PLANET_KM = {"earth": 6371, "mars": 3390, "ceres": 470, "vesta": 263}       # mean radius (Ceres 939.4 km across)
ORBIT_KM = {"earth": 6771, "mars": 3790, "ceres": 855, "vesta": 473}        # radius of the station orbit
KM_PER_MM = PLANET_SCALE_A2 / 1e6 * print_scale("a2")         # km per mm of the one-page board


def station(key, cx, cy, veil=0, ink=NAVY):
    """Planet and its dashed station orbit, to the scale of KM_PER_MM."""
    orbit = ORBIT_KM[key] / KM_PER_MM
    return (f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(orbit)}" fill="none" stroke="{ink}" '
            f'stroke-width="0.4" stroke-dasharray="1.5 1.2"/>' + planet(key, cx, cy, PLANET_KM[key] / KM_PER_MM, veil, ink))


def planet(key, cx, cy, r, veil=0, ink=NAVY):
    """Photo or placeholder disc; veil > 0 lightens it with white of that opacity
    (the light version), the same way for photos and placeholders."""
    clip = f"clip-{key}"
    out = [f'<clipPath id="{clip}"><circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}"/></clipPath>']
    for ext, mime in ((".jpg", "image/jpeg"), (".png", "image/png")):
        path = os.path.join(IMAGES, key + ext)
        if os.path.exists(path):
            with open(path, "rb") as f:
                data = base64.b64encode(f.read()).decode("ascii")
            out.append(f'<image x="{fmt(cx - r)}" y="{fmt(cy - r)}" width="{fmt(2 * r)}" height="{fmt(2 * r)}" '
                       f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{clip})" '
                       f'href="data:{mime};base64,{data}"/>')
            break
    else:
        light, dark = PLACEHOLDER[key]
        out.append(f'<radialGradient id="grad-{key}" cx="0.4" cy="0.35" r="0.7"><stop offset="0" stop-color="{light}"/>'
                   f'<stop offset="1" stop-color="{dark}"/></radialGradient>'
                   f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="url(#grad-{key})"/>')
    if veil:
        out.append(f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="#ffffff" fill-opacity="{veil}"/>')
    return "".join(out)


def scale_lines(lang, fmt_name):
    """Lines of the scale block: (text, exponent or None). Scales are written as
    1 : m·10^e, since "billion" means 10^9 or 10^12 depending on the language."""
    def num(n):
        e = math.floor(math.log10(n))
        m = f"{n / 10 ** e:.2g}"
        return f"1 : {m.replace('.', ',') if lang == 'pl' else m}·10", e
    planets = KM_PER_MM * 1e6 / print_scale(fmt_name)
    grid, planet = num(GRID_SCALE[fmt_name]), num(planets)
    if lang == "pl":
        return [(f"Skala na {fmt_name.upper()}:", None), (f"siatka {grid[0]}", grid[1]),
                (f"planety i orbity {planet[0]}", planet[1])]
    return [(f"Scale on {fmt_name.upper()}:", None), (f"grid {grid[0]}", grid[1]),
            (f"planets and orbits {planet[0]}", planet[1])]


def board_art(lang, theme, fmt_name="a2"):
    """The whole board as SVG elements, in millimetres of the one-page board."""
    t, th = TEXT[lang], THEMES[theme]
    sx, sy = SUN
    sectors = belt_sectors()
    el = []
    BOXES.clear()

    # Board content. Sectors are turned by ROTATION; all texts stay horizontal.
    # Positions are chosen so that no label lands on a seam between printed
    # sheets (see check_seams): the vertical seam runs just right of the Sun,
    # the A2 horizontal one through it.
    a = math.radians(ROTATION)
    if th["page"] != "#ffffff":     # far beyond the page, so it fills every printed sheet
        el.append(f'<rect x="-1000" y="-1000" width="3000" height="3000" fill="{th["page"]}"/>')

    def at(dx, dy):
        return sx + dx, sy + dy

    def turned(x, y):
        return at(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))

    edges = set()   # each edge once, so shared edges are not drawn twice
    for q in range(-RADIUS, RADIUS + 1):
        for r in range(-RADIUS, RADIUS + 1):
            h = (q, r)
            k = ring(h)
            if k > RADIUS:
                continue
            x, y = turned(*centre(h))
            fill = th["rings"][k] if k <= 3 else th["belt"][sectors[h][2]]
            el.append(f'<polygon points="{hex_points(x, y, S)}" fill="{fill}"/>')
            for i in range(6):
                c0, c1 = hex_corner(x, y, i), hex_corner(x, y, i + 1)
                edges.add((min(c0, c1), max(c0, c1)))
    ink, opacity = th["line"]
    el.append(f'<path d="{"".join(f"M{fmt(p[0])},{fmt(p[1])}L{fmt(q[0])},{fmt(q[1])}" for p, q in sorted(edges))}" '
              f'fill="none" stroke="{ink}" stroke-opacity="{opacity}" stroke-width="0.3" stroke-linecap="round"/>')
    for h, (number, label, _) in sectors.items():
        x, y = turned(*centre(h))
        el.append(text(x, y + 5.4, label, SMALL, th["accent"], ORBITRON))
        if label == BIG:
            el.append(text(x, y + 0.2, str(number), SECTOR, th["accent"], ORBITRON))
    # sector borders: edges between belt hexes of different sectors
    corners = {}
    for h in sectors:
        x, y = turned(*centre(h))
        for i in range(6):
            a6 = math.radians(60 * i - 30)
            p = (round(x + S * math.cos(a6), 3), round(y + S * math.sin(a6), 3))
            corners.setdefault(p, set()).add(sectors[h][0])
    for h in sectors:
        x, y = turned(*centre(h))
        pts = [(round(x + S * math.cos(math.radians(60 * i - 30)), 3),
                round(y + S * math.sin(math.radians(60 * i - 30)), 3)) for i in range(6)]
        for i in range(6):
            p, q = pts[i], pts[(i + 1) % 6]
            if p < q and len(corners[p] | corners[q]) > 1 and len(corners[p] & corners[q]) > 1:
                el.append(f'<line x1="{fmt(p[0])}" y1="{fmt(p[1])}" x2="{fmt(q[0])}" y2="{fmt(q[1])}" '
                          f'stroke="{th["accent"]}" stroke-width="0.6" stroke-linecap="round"/>')
    sun_stroke = f' stroke="{th["sun_stroke"]}" stroke-width="0.4"' if th["sun_stroke"] else ""
    el.append(f'<circle cx="{fmt(sx)}" cy="{fmt(sy)}" r="3.76" fill="{SUN_YELLOW}"{sun_stroke}/>')
    rt = th["ring_text"]
    # planet names above the Sun, orbital movement below it, one ring at a time
    el.append(text(*at(0, -17.7), t["venus"], MINOR, rt[1]))
    el.append(text(*at(0, -12.3), t["mercury"], MINOR, rt[1]))
    el.append(text(*at(0, -30), t["earth"], PLANET, rt[2]))
    el.append(text(*at(0, -45), t["mars"], PLANET, rt[3]))
    for n in (1, 2, 3):
        el.append(arrows(*at(0, 15 * n), 4 - n, rt[n]))
    el.append(text(*at(-24, -75), t["belt"], 10.0, th["belt_text"]))   # ring 5, left of the seam

    # top left: title, subtitle, QR code, dice legend
    ink = th["ink"]
    el.append(text(*at(-100, -88), t["title"], 13.0, ink))
    for i, line in enumerate(t["subtitle"]):
        el.append(text(*at(-100, -79.5 + 5.4 * i), line, 4.4, ink))
    size = 19
    qx, qy = at(-117, -54)
    if th["page"] != "#ffffff":     # scanners want a dark code on a light ground; pale blue as the board
        el.append(f'<rect x="{fmt(qx - size / 2 - 1.5)}" y="{fmt(qy - size / 2 - 1.5)}" width="{fmt(size + 3)}" '
                  f'height="{fmt(size + 3)}" rx="1" fill="#c0c0ff"/>')
    el.append(qr_path(URL[lang], qx - size / 2, qy - size / 2, size, 0, NAVY))
    el.append(text(qx, qy + size / 2 + 4, t["version"], 2.8, ink, ORBITRON))
    lx, ly = at(-117, -27)
    el.append(f'<polygon points="{hex_points(lx, ly, 10)}" fill="{th["belt"][0]}" '
              f'stroke="{th["line"][0]}" stroke-opacity="{th["line"][1]}" stroke-width="0.5"/>')
    el.append(die(lx, ly - 2.4, 4.3, 12, "12", th["accent"], th["belt"][0]))    # where the sector number is
    el.append(die(lx, ly + 5.7, 2.7, 8, "8", th["accent"], th["belt"][0]))      # where the hex number is
    ax, hx = lx + R3 * 10 / 2 + 1.5, lx + R3 * 10 / 2 + 8.5      # arrow towards the board
    el.append(f'<path d="M{fmt(ax)},{fmt(ly)} H{fmt(hx)} M{fmt(hx - 2.6)},{fmt(ly - 2.4)} L{fmt(hx)},{fmt(ly)} '
              f'L{fmt(hx - 2.6)},{fmt(ly + 2.4)}" fill="none" stroke="{th["accent"]}" stroke-width="1.2" '
              f'stroke-linecap="round" stroke-linejoin="round"/>')

    # right: the Earth (only a part fits) and Mars to scale, names beside the photos
    el.append(station("earth", *at(147, -80), th["planet_veil"], ink))     # orbits may run off the page
    el.append(text(*at(135, -6), t["earth"], PLANET, ink))
    el.append(station("mars", *at(123.5, 65.5), th["planet_veil"], ink))
    el.append(text(*at(123.5, 23), t["mars"], PLANET, ink))

    # the hex is half an astronomical unit across: the distance between rings
    el.append(dimension(lx - R3 * S / 2, lx + R3 * S / 2, ly + S + 2.5, t["hex_size"], ink))

    # left: Vesta and Ceres
    for key, (dx, dy) in (("vesta", (-114, 30)), ("ceres", (-114, 58))):
        cx, cy = at(dx, dy)
        el.append(station(key, cx, cy, th["planet_veil"], ink))
        el.append(text(cx, cy - ORBIT_KM[key] / KM_PER_MM - 5, t[key], 5.0, ink))
    r = PLANET_KM["ceres"] / KM_PER_MM          # Ceres: diameter, under its orbit
    el.append(dimension(cx - r, cx + r, cy + ORBIT_KM["ceres"] / KM_PER_MM + 1.8, f'{2 * PLANET_KM["ceres"]} km', ink))
    # bottom left: the scales, with the photo credits under the planet scale
    for i, (line, exp) in enumerate(scale_lines(lang, fmt_name) + [(t["credits"], None)]):
        x, y = at(-129, 79.2 + 4.8 * i)
        el.append(text(x, y, line + (str(exp) if exp else ""), 3.6, ink, anchor="start"))   # for the seam check
        el[-1] = (f'<text x="{fmt(x)}" y="{fmt(y)}" font-family="{EXO}" font-size="3.6" fill="{ink}" '
                  f'dominant-baseline="central">{line}'
                  + (f'<tspan dy="-1.3" font-size="2.5">{exp}</tspan>' if exp else "") + '</text>')
    return "".join(el)


def svg_doc(w, h, body, extra_defs=""):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{fmt(w)}mm" height="{fmt(h)}mm" '
            f'viewBox="0 0 {fmt(w)} {fmt(h)}"><defs>{extra_defs}</defs>{body}</svg>\n')


# --- print on several A4 sheets ----------------------------------------------
A4 = (210.0, 297.0)
MARGIN = 7.0      # left unprinted at every edge of the sheet, trimmed at the joins
FORMATS = {       # columns, rows, sheet orientation
    "a3": (2, 1, "portrait"),
    "a2": (2, 2, "landscape"),
}


def sheets(lang, theme, fmt_name):
    cols, rows, orient = FORMATS[fmt_name]
    sw, sh = A4 if orient == "portrait" else A4[::-1]
    cols, rows, cw, ch, scale, ox, oy = layout(fmt_name)      # cw, ch: printed area of a sheet
    art = board_art(lang, theme, fmt_name)
    t = TEXT[lang]
    trim = 'stroke="#808080" stroke-width="0.3" stroke-dasharray="2 1.5"'
    pages = []
    for r in range(rows):
        for c in range(cols):
            n = r * cols + 1 + c
            x0, y0 = c * cw, r * ch                                   # this sheet in the assembled board
            body = [f'<clipPath id="area"><rect x="{MARGIN}" y="{MARGIN}" width="{fmt(cw)}" height="{fmt(ch)}"/></clipPath>',
                    f'<g clip-path="url(#area)"><g transform="translate({fmt(MARGIN - x0 + ox)} {fmt(MARGIN - y0 + oy)}) '
                    f'scale({fmt(scale)})">{art}</g></g>']
            # trim lines on every side that joins another sheet
            if c > 0:
                body.append(f'<line x1="{MARGIN}" y1="0" x2="{MARGIN}" y2="{fmt(sh)}" {trim}/>')
            if c < cols - 1:
                body.append(f'<line x1="{fmt(MARGIN + cw)}" y1="0" x2="{fmt(MARGIN + cw)}" y2="{fmt(sh)}" {trim}/>')
            if r > 0:
                body.append(f'<line x1="0" y1="{MARGIN}" x2="{fmt(sw)}" y2="{MARGIN}" {trim}/>')
            if r < rows - 1:
                body.append(f'<line x1="0" y1="{fmt(MARGIN + ch)}" x2="{fmt(sw)}" y2="{fmt(MARGIN + ch)}" {trim}/>')
            # sheet number in the outer corner, which stays white
            right, bottom = c == cols - 1, r == rows - 1
            lx = MARGIN + cw - 2 if right else MARGIN + 2
            ly = MARGIN + ch - 2 if bottom else MARGIN + 3
            label = f'Hayabusa {fmt_name.upper()} · {t["sheet"]} {n}/{rows * cols}'
            body.append(text(lx, ly, label, 2.8, "#808080", anchor="end" if right else "start"))
            pages.append(svg_doc(sw, sh, "".join(body)))
    return pages, scale


def layout(fmt_name):
    """Scale and offset of the one-page board on the assembled sheets: the scale
    from GRID_SCALE, the offset so that the joins fall on SEAM_X / SEAM_Y."""
    cols, rows, orient = FORMATS[fmt_name]
    sw, sh = A4 if orient == "portrait" else A4[::-1]
    cw, ch = sw - 2 * MARGIN, sh - 2 * MARGIN

    def fit(n, size, page, seam):
        # n sheets of `size` along one axis; the join (n == 2) must land on `seam`
        if n == 1:
            return size / page, None
        return min(size / seam, size / (page - seam)), seam

    sx, sy = SUN
    scale_x, jx = fit(cols, cw, PAGE_W, sx + SEAM_X)
    scale_y, jy = fit(rows, ch, PAGE_H, sy + SEAM_Y)
    scale = print_scale(fmt_name)
    assert scale <= min(scale_x, scale_y), f"{fmt_name}: grid scale too large for the sheets"
    ox = cw - jx * scale if jx is not None else (cols * cw - PAGE_W * scale) / 2
    oy = ch - jy * scale if jy is not None else (rows * ch - PAGE_H * scale) / 2
    return cols, rows, cw, ch, scale, ox, oy


def check_seams(label):
    """Warn about texts crossed by a join between sheets (one-page board millimetres)."""
    for fmt_name in FORMATS:
        cols, rows, cw, ch, scale, ox, oy = layout(fmt_name)
        lines = [("x", (c * cw - ox) / scale) for c in range(1, cols)]
        lines += [("y", (r * ch - oy) / scale) for r in range(1, rows)]
        for x0, y0, x1, y1, s, size in BOXES:
            for axis, at in lines:
                a0, a1 = (x0, x1) if axis == "x" else (y0, y1)
                if a0 < at < a1:
                    print(f"  warning: {label} {fmt_name}: '{s}' ({size} mm) on a join")


def name(lang, theme):
    return "board" + ("" if theme == "dark" else "-" + theme) + ("_pl" if lang == "pl" else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "board"))
    ap.add_argument("--svg-only", action="store_true", help="skip PDF and PNG (no rsvg-convert)")
    args = ap.parse_args()
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    rsvg = None if args.svg_only else shutil.which("rsvg-convert")
    if not args.svg_only and not rsvg:
        print("rsvg-convert not found - writing SVG only")

    for lang in ("en", "pl"):
        qr = qr_path(URL[lang], 0, 0, 40, 0, NAVY)
        with open(os.path.join(out, "qrcode" + ("_pl" if lang == "pl" else "") + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg_doc(40, 40, qr))
        for theme in ("dark", "light", "black"):
            base = name(lang, theme)
            path = os.path.join(out, base + ".svg")
            with open(path, "w", encoding="utf-8") as f:
                f.write(svg_doc(PAGE_W, PAGE_H, f'<rect width="{PAGE_W}" height="{PAGE_H}" fill="#ffffff"/>'
                                + board_art(lang, theme)))
            print(path)
            check_seams(base)
            if rsvg and theme in ("dark", "black"):     # previews; black for the web page
                png = os.path.join(out, base + ".png")
                subprocess.run([rsvg, "-w", "1200", "-o", png, path], check=True)
                print(png)
            for fmt_name in FORMATS:
                pages, scale = sheets(lang, theme, fmt_name)
                if not rsvg:
                    continue
                with tempfile.TemporaryDirectory() as tmp:
                    files = []
                    for i, page in enumerate(pages, 1):
                        p = os.path.join(tmp, f"{i}.svg")
                        with open(p, "w", encoding="utf-8") as f:
                            f.write(page)
                        files.append(p)
                    pdf = os.path.join(out, f"{base}_{fmt_name}.pdf")
                    subprocess.run([rsvg, "-f", "pdf", "-o", pdf] + files, check=True)
                print(f"{pdf} ({len(pages)} sheets, hex {S * R3 * scale:.1f} mm across the flats)")


if __name__ == "__main__":
    main()
