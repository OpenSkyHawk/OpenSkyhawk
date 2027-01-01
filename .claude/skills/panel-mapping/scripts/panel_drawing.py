#!/usr/bin/env python3
"""Draw a dimensioned panel (SVG) from a Model Viewer scan CSV.

    python panel_drawing.py docs/_source/controllers/scans/APN-153_Doppler.csv

Writes the SVG next to the CSV. Positions are mm from the panel's front-left corner:
x to the right, y toward the rear, along the panel face. Needs only Python 3.

recess_type uses the Cockpit Panels "Plate Stack" names: Clearance (drawn without a recess), Recess,
Slot, Slot (open ends). All but Clearance need recess_dia_mm.

A rect can bow out to a shallow point in the middle of each side, like gauge bezels do: width_mm and
height_mm are then the sizes at the middle, corner_mm is how much both shrink to at the corners
(before rounding), and radius_mm rounds the corners. radius_mm alone gives a plain rounded rect.
"""
import csv
import math
import sys
from html import escape
from pathlib import Path

LEFT, TOP, GAP = 26, 20, 4.2  # margins and label spacing, mm
INK, DIM, THIN = "#1b1b1b", "#0b5cad", "#8a8a8a"


def num(value):
    return float(value) if value.strip() else None


def spread(values, gap, low, high):
    """Label positions close to `values`, in order, at least `gap` apart."""
    pos = []
    for v in values:
        pos.append(max(v, pos[-1] + gap) if pos else max(v, low))
    over = pos[-1] - high if pos else 0
    for i in range(len(pos) - 1, -1, -1):
        if over <= 0:
            break
        pos[i] -= over
        over = pos[i - 1] + gap - pos[i] if i else 0
    return pos


def recess_path(r, pw, ph):
    """Outline of the faceplate cut around a fastener, in panel coordinates."""
    x, y, rad, kind = r["x_mm"], r["y_mm"], r["recess_dia_mm"] / 2, r["recess_type"]
    if kind == "Recess":
        return (f"M{x - rad} {y} a{rad} {rad} 0 1 0 {2 * rad} 0 a{rad} {rad} 0 1 0 {-2 * rad} 0 Z")
    left, front = x < pw / 2, y < ph / 2
    side, inner = (0, x + rad) if left else (pw, x - rad)
    if kind == "Slot":
        return (f"M{side} {y - rad} L{x} {y - rad} A{rad} {rad} 0 0 {int(left)} {x} {y + rad} "
                f"L{side} {y + rad} Z")
    if kind == "Slot (open ends)":
        end, far = (0, y + rad) if front else (ph, y - rad)
        return (f"M{side} {end} L{inner} {end} L{inner} {y} "
                f"A{rad} {rad} 0 0 {int(left == front)} {x} {far} L{side} {far} Z")
    sys.exit(f"Row {r['id']}: unknown recess_type '{kind}'.")


def rect_path(w, h, corner=None, radius=None):
    """Outline of a rect centred on 0,0, optionally bowed and with rounded corners."""
    half_w, half_h = w / 2, h / 2
    cx, cy = (corner / 2, corner / 2) if corner else (half_w, half_h)
    path = []
    for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1)):  # clockwise from the right front corner
        side_mid, end_mid = (sx * half_w, 0), (0, sy * half_h)
        before, after = (end_mid, side_mid) if sx * sy < 0 else (side_mid, end_mid)
        at = (sx * cx, sy * cy)
        if not path:
            path.append(f"M{before[0]:.3f} {before[1]:.3f}")
        if radius:
            to = [((p[0] - at[0]) / math.dist(p, at), (p[1] - at[1]) / math.dist(p, at))
                  for p in (before, after)]
            angle = math.acos(to[0][0] * to[1][0] + to[0][1] * to[1][1])
            cut = radius / math.tan(angle / 2)
            a, b = ((at[0] + t[0] * cut, at[1] + t[1] * cut) for t in to)
            path.append(f"L{a[0]:.3f} {a[1]:.3f} A{radius} {radius} 0 0 1 {b[0]:.3f} {b[1]:.3f}")
        else:
            path.append(f"L{at[0]:.3f} {at[1]:.3f}")
        path.append(f"L{after[0]:.3f} {after[1]:.3f}")
    return " ".join(path) + " Z"


def draw(rows, title):
    panel = next((r for r in rows if r["shape"] == "panel"), None)
    if panel is None:
        sys.exit("The CSV needs one row with shape 'panel'.")
    items = [r for r in rows if r is not panel]
    pw, ph = panel["width_mm"], panel["height_mm"]
    table_y = TOP + ph + 30
    width, height = LEFT + pw + 12, table_y + 5 * (len(items) + 1) + 6 + 5 * len({r["recess_type"] for r in items} - {""})
    out = []

    def line(x1, y1, x2, y2, color=INK, w=0.18, extra=""):
        out.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
                   f'stroke="{color}" stroke-width="{w}" {extra}/>')

    def text(x, y, s, size=2.6, color=INK, anchor="start", extra=""):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" '
                   f'text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')

    text(LEFT, 7, title, 4, extra='font-weight="bold"')
    text(LEFT, 12, f"Panel {pw:g} × {ph:g} mm. All sizes in mm from the front-left corner. "
                   "Measured from the DCS model, about ±0.3 mm.", 2.6, THIN)
    text(LEFT + pw / 2, TOP - 2, "FRONT (forward)", 2.4, THIN, "middle")
    out.append(f'<rect x="{LEFT}" y="{TOP}" width="{pw}" height="{ph}" fill="#f4f4f2" '
               f'stroke="{INK}" stroke-width="0.4"/>')

    for r in items:
        if r["recess_type"]:
            out.append(f'<path transform="translate({LEFT} {TOP})" d="{recess_path(r, pw, ph)}" '
                       f'fill="#d3d8de" stroke="{INK}" stroke-width="0.25"/>')
    for r in items:
        cx, cy, w = LEFT + r["x_mm"], TOP + r["y_mm"], r["width_mm"]
        h = r["height_mm"] or w
        style = f'fill="#fff" stroke="{INK}" stroke-width="0.25"'
        if r["shape"] == "circle":
            out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{w / 2:.2f}" {style}/>')
        elif r["shape"] == "rect":
            out.append(f'<path transform="translate({cx:.2f} {cy:.2f})" '
                       f'd="{rect_path(w, h, r["corner_mm"], r["radius_mm"])}" {style}/>')
        else:
            sys.exit(f"Row {r['id']}: unknown shape '{r['shape']}'.")
    for r in items:
        cx, cy = LEFT + r["x_mm"], TOP + r["y_mm"]
        line(cx - 1.5, cy, cx + 1.5, cy, DIM, 0.15)
        line(cx, cy - 1.5, cx, cy + 1.5, DIM, 0.15)
        inner = [o for o in items if (o["x_mm"], o["y_mm"]) == (r["x_mm"], r["y_mm"])
                 and o["width_mm"] < r["width_mm"]]
        lx, ly = cx + 0.7, cy - 0.7
        if inner:  # something sits on this centre: label this one just inside its front edge
            lx = cx - 1.2 if r["shape"] == "circle" else cx - r["width_mm"] / 2 + 1
            ly = cy - (r["height_mm"] or r["width_mm"]) / 2 + (2.2 if r["shape"] == "circle" else 3)
        text(lx, ly, r["id"], 2.0 if inner else 2.4, DIM, extra='font-weight="bold"')

    xs = sorted({r["x_mm"] for r in items} | {0, pw})
    for x, at in zip(xs, spread(xs, GAP, 0, pw + 8)):
        y = TOP + ph
        line(LEFT + x, y + 1, LEFT + x, y + 4, DIM, 0.15)
        line(LEFT + x, y + 4, LEFT + at, y + 8, DIM, 0.15)
        text(LEFT + at, y + 9, f"{x:g}", 2.6, DIM, "end",
             f'transform="rotate(-90 {LEFT + at:.2f} {y + 9:.2f})" dominant-baseline="middle"')
    ys = sorted({r["y_mm"] for r in items} | {0, ph})
    for y, at in zip(ys, spread(ys, GAP - 0.8, 0, ph + 4)):
        line(LEFT - 1, TOP + y, LEFT - 4, TOP + y, DIM, 0.15)
        line(LEFT - 4, TOP + y, LEFT - 8, TOP + at, DIM, 0.15)
        text(LEFT - 9, TOP + at + 0.9, f"{y:g}", 2.6, DIM, "end")

    cols = [(0, "ID"), (9, "Feature"), (66, "X"), (79, "Y"), (92, "Size"), (116, "Stands off")]
    for dx, name in cols:
        text(LEFT + dx, table_y, name, 2.8, extra='font-weight="bold"')
    line(LEFT, table_y + 1.4, LEFT + pw, table_y + 1.4)
    for i, r in enumerate(items, 1):
        y = table_y + 5 * i
        size = (f"{r['width_mm']:g} × {r['height_mm']:g}" if r["shape"] == "rect" and r["height_mm"]
                else f"Ø{r['width_mm']:g}")
        stand = f"{r['standoff_mm']:g}" if r["standoff_mm"] is not None else "–"
        for (dx, _), v in zip(cols, (r["id"], r["label"], f"{r['x_mm']:g}", f"{r['y_mm']:g}", size, stand)):
            text(LEFT + dx, y, v)

    recesses = {}
    for r in items:
        if r["recess_type"]:
            key = (r["recess_type"], r["recess_dia_mm"], r["recess_depth_mm"])
            recesses.setdefault(key, []).append(r["id"])
    y = table_y + 5 * (len(items) + 1) + 1
    for (kind, dia, depth), ids in recesses.items():
        deep = f", {depth:g} deep" if depth is not None else ""
        text(LEFT, y, f"Fastener recess (shaded) {', '.join(ids)}: {kind}, Ø{dia:g}{deep}")
        y += 5
    text(LEFT, y, "For rail panels, place fasteners at the standard "
         "positions in Mechanical Standards, not the measured ones.", 2.4, THIN)

    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" '
            f'width="{width * 6:.0f}" height="{height * 6:.0f}" font-family="Arial, Helvetica, sans-serif">\n'
            f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(out) + "\n</svg>\n")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = Path(sys.argv[1])
    with source.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for key in ("x_mm", "y_mm", "width_mm", "height_mm", "corner_mm", "radius_mm", "standoff_mm",
                    "recess_dia_mm", "recess_depth_mm"):
            r[key] = num(r.get(key) or "")
        r["recess_type"] = (r.get("recess_type") or "").strip()
        if r["recess_type"] == "Clearance":
            r["recess_type"] = ""
        if r["recess_type"] and r["recess_dia_mm"] is None:
            sys.exit(f"Row {r['id']}: recess_dia_mm is missing.")
    target = source.with_suffix(".svg")
    target.write_text(draw(rows, source.stem.replace("_", " ")), encoding="utf-8", newline="\n")
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
