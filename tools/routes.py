"""Example routes in the reference flight model: checked against the rules and drawn.

Every route is replayed turn by turn by the rules of the board (docs/board.md,
"Reference model"): at the start of its turn a ship moves together with the ring on
which it stands (a docked ship returns to its planet instead), then changes its
velocity by at most 1 hex, moves by its velocity and changes it again by at most 1.
Ring 1 is closed, speed is at most 2, every hex of velocity change costs 1 fuel unit,
and a ship docks with velocity 0 on the target hex.

The script checks every route (the same as in docs/routes.md), prints it turn by turn and draws the figures in
docs/images/ (both languages, dark colour version of the board). The same printout
also compares each route with the alternatives: waiting for a window, paying more
fuel for a faster route, or staying in the belt.

    python routes.py            # check, print, draw (needs rsvg-convert)
    python routes.py --no-draw  # check and print only
"""
import argparse
import math
import os
import shutil
import subprocess

from board_svg import (EXO, RADIUS, SUN, belt_sectors, board_art, centre, fmt, ring,
                       svg_doc)

DIRS = {"E": (1, 0), "W": (-1, 0), "NE": (1, -1), "NW": (0, -1), "SE": (0, 1), "SW": (-1, 1)}
ZERO = (0, 0)
ORBIT = {2: 2, 3: 1}           # hexes per round along the ring (rings 4-6 stand still)
SECTORS = belt_sectors()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "images")


def add(a, b):
    return a[0] + b[0], a[1] + b[1]


def length(v):
    return max(abs(v[0]), abs(v[1]), abs(v[0] + v[1]))


def clock(h):
    """Direction of a hex as an hour on a clock face (12 at the top)."""
    x, y = centre(h)
    return (math.degrees(math.atan2(x, -y)) / 30) % 12


def ring_hexes(k):
    """Hexes of ring k in the direction of orbital motion (counterclockwise)."""
    hexes = [(q, r) for q in range(-k, k + 1) for r in range(-k, k + 1) if ring((q, r)) == k]
    return sorted(hexes, key=lambda h: -clock(h))


def along_ring(h, n):
    hexes = ring_hexes(ring(h))
    return hexes[(hexes.index(h) + n) % len(hexes)]


def belt_hex(sector, d8):
    return next(h for h, (s, label, _) in SECTORS.items() if s == sector and label == str(d8))


def earth_hex(hour):
    return next(h for h in ring_hexes(2) if round(clock(h)) % 12 == hour % 12)


def name(h):
    if h in SECTORS:
        s, label, _ = SECTORS[h]
        return f"belt {s}/{label}"
    return f"ring {ring(h)}, {clock(h) or 12:.1f} h"


def crossed(p, v):
    """Hexes a move passes: the end, and for speed 2 the hex or pair of hexes between."""
    out = [add(p, v)]
    if length(v) == 2:
        out += [add(p, d) for d in DIRS.values() if length(add(v, (-d[0], -d[1]))) == 1]
    return out


class Route:
    """A route replayed by the rules. turns: (change before, change after) per round,
    each a direction name or None. earth: Earth's hour in the first round (as the
    player sees it in his turn), when the route starts or ends at the Earth."""

    def __init__(self, start, turns, earth=None, docked=False, target=None):
        self.earth = [earth_hex(earth - 2 * i) for i in range(len(turns))] if earth is not None else None
        pos, v, fuel = start, ZERO, 0
        self.log = []
        for i, (before, after) in enumerate(turns):
            begin = self.earth[i] if docked and i == 0 else along_ring(pos, ORBIT.get(ring(pos), 0))
            dv1, dv2 = DIRS.get(before, ZERO), DIRS.get(after, ZERO)
            v = add(v, dv1)
            assert length(v) <= 2, "speed above 2"
            assert all(ring(h) >= 2 for h in crossed(begin, v)), "ring 1 is closed"
            pos = add(begin, v)
            v = add(v, dv2)
            assert length(v) <= 2, "speed above 2"
            fuel += (dv1 != ZERO) + (dv2 != ZERO)
            self.log.append((begin, before, pos, after, v, fuel))
        assert v == ZERO, "the route must end with velocity 0 (docked)"
        goal = self.earth[-1] if target is None else target
        assert pos == goal, f"ends at {name(pos)}, not at {name(goal)}"
        self.rounds, self.fuel, self.docked = len(turns), fuel, docked

    def print(self, title):
        print(f"\n{title}: {self.rounds} rounds, fuel {self.fuel}")
        for i, (begin, before, pos, after, v, fuel) in enumerate(self.log, 1):
            earth = f"   Earth {clock(self.earth[i - 1]) or 12:.0f} h" if self.earth else ""
            print(f"  round {i}: from {name(begin):18s} change {before or '-':3s} -> {name(pos):18s} "
                  f"change {after or '-':3s} fuel {fuel}{earth}")


# --- search: what else could the player do ----------------------------------
def cheapest(start, goal_at, rounds, max_fuel, docked_at=None):
    """Fewest rounds to dock (velocity 0) where goal_at(round) says, within max_fuel.
    Waiting in place counts as rounds. Returns (rounds, fuel) or None."""
    states = {(start, ZERO, docked_at is not None): 0}
    for rd in range(1, rounds + 1):
        nxt = {}
        for (pos, v, docked), fuel in states.items():
            begin = docked_at(rd) if docked else along_ring(pos, ORBIT.get(ring(pos), 0))
            for d1 in [ZERO, *DIRS.values()]:
                v1 = add(v, d1)
                if length(v1) > 2 or any(ring(h) < 2 for h in crossed(begin, v1)):
                    continue
                p = add(begin, v1)
                for d2 in [ZERO, *DIRS.values()]:
                    v2 = add(v1, d2)
                    f = fuel + (d1 != ZERO) + (d2 != ZERO)
                    if length(v2) > 2 or f > max_fuel or ring(p) > RADIUS:
                        continue
                    if ZERO in (v1, v2) and p == goal_at(rd):
                        return rd, f
                    key = (p, v2, False)
                    if nxt.get(key, 99) > f:
                        nxt[key] = f
        states = nxt
    return None


# --- the examples (the same in docs/routes.md) -------------------------------
def examples():
    belt = belt_hex(11, 5)
    ex = {}
    ex["earth-belt"] = Route(None, [("NW", None), (None, None), (None, "SE")],
                             earth=1, docked=True, target=belt)
    ex["earth-belt-fast"] = Route(None, [("NW", None), ("NW", None), ("SE", "SE")],
                                  earth=1, docked=True, target=belt_hex(11, 6))
    ex["belt-earth"] = Route(belt, [("SE", None), (None, None), (None, "NW")], earth=3)
    ex["belt-earth-fast"] = Route(belt, [("SW", None), ("E", None), (None, None), (None, "NW")], earth=1)
    ex["belt-earth-meet"] = Route(belt, [("E", None), (None, None), ("SW", None), (None, None), (None, "NW")],
                                  earth=9)
    ex["belt-near"] = Route(belt, [("SW", None), (None, None), (None, None), (None, None), (None, "NE")],
                            target=belt_hex(9, 2))
    ex["belt-far"] = Route(belt, [("SE", None), (None, None), (None, None), (None, None), (None, None),
                                  (None, "NW")], target=belt_hex(5, 2))
    ex["belt-near-fast"] = Route(belt, [("SW", None), ("SW", None), (None, None), ("NE", "NE")],
                                 target=belt_hex(8, 5))
    return ex


def report(ex):
    ex["earth-belt"].print("Earth (1 h) -> belt 11/5")
    ex["earth-belt-fast"].print("Earth (1 h) -> belt 11/6 at speed 2")
    ex["belt-earth"].print("Belt 11/5 -> Earth (3 h at the start)")
    ex["belt-earth-fast"].print("Belt 11/5 -> Earth (1 h at the start), chasing it")
    ex["belt-earth-meet"].print("Belt 11/5 -> Earth (9 h at the start), meeting it")
    ex["belt-near"].print("Belt 11/5 -> belt 9/2, within the belt")
    ex["belt-near-fast"].print("Belt 11/5 -> belt 8/5 at speed 2")
    ex["belt-far"].print("Belt 11/5 -> belt 5/2, across the inner Solar System")

    belt = belt_hex(11, 5)
    rows = [("Earth -> belt 11/5", lambda h, f: cheapest(None, lambda rd: belt, 10, f,
                                                          docked_at=lambda rd: earth_hex(h - 2 * (rd - 1)))),
            ("Belt 11/5 -> Earth", lambda h, f: cheapest(belt, lambda rd: earth_hex(h - 2 * (rd - 1)), 10, f))]
    for title, best in rows:
        print(f"\n{title}, by Earth's hour at the start (rounds incl. waiting):")
        for hour in (1, 3, 5, 7, 9, 11):
            cells = []
            for fuel in (2, 3, 4):
                b = best(hour, fuel)
                cells.append(f"fuel {fuel}: {b[0] if b else '-':>2} rounds")
            print(f"  Earth {hour:2d} h   " + "   ".join(cells))

    far, beside = belt_hex(5, 2), belt_hex(5, 5)
    print("\nBelt 11/5 -> belt 5/2 without leaving the belt (rings 4-6):")
    for fuel in (4, 6, 8):
        b = cheapest_in_belt(belt, far, 16, fuel)
        print(f"  fuel {fuel}: {b[0] if b else '-'} rounds")
    print("Belt 11/5 -> belt 5/5, next to 5/2:")
    for fuel in (2, 3, 4):
        b = cheapest(belt, lambda rd: beside, 10, fuel)
        print(f"  fuel {fuel}: {b[0] if b else '-'} rounds")


def cheapest_in_belt(start, goal, rounds, max_fuel):
    """As cheapest(), but the ship may not leave rings 4-6."""
    states = {(start, ZERO): 0}
    for rd in range(1, rounds + 1):
        nxt = {}
        for (pos, v), fuel in states.items():
            for d1 in [ZERO, *DIRS.values()]:
                v1 = add(v, d1)
                if length(v1) > 2 or any(not 4 <= ring(h) <= RADIUS for h in crossed(pos, v1)):
                    continue
                p = add(pos, v1)
                for d2 in [ZERO, *DIRS.values()]:
                    v2 = add(v1, d2)
                    f = fuel + (d1 != ZERO) + (d2 != ZERO)
                    if length(v2) > 2 or f > max_fuel:
                        continue
                    if ZERO in (v1, v2) and p == goal:
                        return rd, f
                    if nxt.get((p, v2), 99) > f:
                        nxt[(p, v2)] = f
        states = nxt
    return None


# --- figures -----------------------------------------------------------------
# On the dark board: the ship green (apart from the orange dice labels), the Earth light blue.
# The exhaust of the fusion drive is plasma of water (hydrogen and oxygen): in vacuum a
# thin, faint jet, drawn as a pale pink streak - hydrogen plasma glows pink.
ROUTE, SHIP_FILL, EARTH_MARK, EARTH_INK = "#40e080", "#000020", "#90c8ff", "#000040"
PLUME, PLUME_CORE = "#ff70d0", "#ffffff"


def xy(h):
    x, y = centre(h)
    return SUN[0] + x, SUN[1] + y


def flame(at, change):
    """Exhaust of a velocity change: a plasma jet from the ship, against the change."""
    dx, dy = centre(change)
    d = math.hypot(dx, dy)
    ux, uy = -dx / d, -dy / d            # exhaust direction
    nx, ny = -uy, ux
    x, y = at
    tip = (x + ux * 9.5, y + uy * 9.5)
    def shape(length, width):
        t = (x + ux * length, y + uy * length)
        return (f"M{fmt(x + nx * width)},{fmt(y + ny * width)} "
                f"Q{fmt(x + ux * length * 0.55 + nx * width * 1.1)},{fmt(y + uy * length * 0.55 + ny * width * 1.1)} "
                f"{fmt(t[0])},{fmt(t[1])} "
                f"Q{fmt(x + ux * length * 0.55 - nx * width * 1.1)},{fmt(y + uy * length * 0.55 - ny * width * 1.1)} "
                f"{fmt(x - nx * width)},{fmt(y - ny * width)} Z")
    return (f'<path d="{shape(11, 1.5)}" fill="{PLUME}" fill-opacity="0.6"/>'
            f'<path d="{shape(7, 0.6)}" fill="{PLUME_CORE}" fill-opacity="0.85"/>')


def figure(route, lang):
    """Route on the dark board: dashed - carried along by the ring, arrow - own move,
    streak - the exhaust of a velocity change (against it), numbered circle - the ship
    at the end of each round, blue - the Earth in each round."""
    pts, el = [], []
    marker = (f'<marker id="arrow" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="3.5" markerHeight="3.5" '
              f'orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="{ROUTE}"/></marker>')

    def label(x, y, n, fill, ink, r=2.8):
        return (f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{r}" fill="{fill}" stroke="{ROUTE if fill == SHIP_FILL else fill}" '
                f'stroke-width="0.6"/><text x="{fmt(x)}" y="{fmt(y + 1.3)}" font-family="{EXO}" font-size="3.6" '
                f'font-weight="bold" fill="{ink}" text-anchor="middle">{n}</text>')

    first = xy(route.log[0][0])
    el.append(f'<circle cx="{fmt(first[0])}" cy="{fmt(first[1])}" r="1.6" fill="{ROUTE}"/>')
    prev = None
    for begin, _, pos, _, _, _ in route.log:
        a, b = xy(begin), xy(pos)
        if prev is not None and prev != begin:          # carried along by the ring
            p = xy(prev)
            el.append(f'<path d="M{fmt(p[0])},{fmt(p[1])} L{fmt(a[0])},{fmt(a[1])}" stroke="{ROUTE}" '
                      f'stroke-width="0.9" stroke-dasharray="1.6 1.2" fill="none"/>')
        if begin != pos:                                # own move, stopping short of the circle
            d = math.dist(a, b)
            e = (b[0] - (b[0] - a[0]) * 3.4 / d, b[1] - (b[1] - a[1]) * 3.4 / d)
            el.append(f'<path d="M{fmt(a[0])},{fmt(a[1])} L{fmt(e[0])},{fmt(e[1])}" stroke="{ROUTE}" '
                      f'stroke-width="1.3" fill="none" marker-end="url(#arrow)"/>')
        pts += [a, b]
        prev = pos
    for begin, before, pos, after, _, _ in route.log:   # engine burns: the exhaust points away
        for at, change in ((begin, before), (pos, after)):
            if change:
                el.append(flame(xy(at), DIRS[change]))
    if route.earth:     # leaving the Earth only its position at the start matters
        for i, h in enumerate(route.earth[:1] if route.docked else route.earth, 1):
            e = xy(h)
            pts.append(e)
            el.append(label(e[0] - 4.2, e[1] + 4.6, i, EARTH_MARK, EARTH_INK, 2.4))
    for i, (_, _, pos, _, _, _) in enumerate(route.log, 1):
        el.append(label(*xy(pos), i, SHIP_FILL, ROUTE))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    pad = 16
    x0, y0, x1, y1 = min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad
    w, h = x1 - x0, y1 - y0
    body = f'<g transform="translate({fmt(-x0)},{fmt(-y0)})">{board_art(lang, "dark")}{"".join(el)}</g>'
    return svg_doc(w, h, body, marker), w


def draw(ex):
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        print("\nrsvg-convert not found - no figures")
        return
    os.makedirs(OUT, exist_ok=True)
    for key, route in ex.items():
        for lang in ("en", "pl"):
            svg, w = figure(route, lang)
            src = os.path.join(OUT, "_tmp.svg")
            with open(src, "w", encoding="utf-8") as f:
                f.write(svg)
            png = os.path.join(OUT, f"route-{key}{'_pl' if lang == 'pl' else ''}.png")
            subprocess.run([rsvg, "-w", str(round(w * 4)), "-o", png, src], check=True)
            os.remove(src)
            print(png)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-draw", action="store_true")
    args = ap.parse_args()
    ex = examples()
    report(ex)
    if not args.no_draw:
        draw(ex)
