#!/usr/bin/env python3
"""Draw where the plates, gauges, lights and handles sit on the main panel (SVG) from a layout CSV.

    python main_panel_layout.py docs/_source/controllers/scans/Main_Panel_Layout.csv

Writes the SVG next to the CSV. x_mm is the distance of a part's centre from the panel's centreline,
negative to the left. y_mm is the height of its centre above the panel's bottom edge. front_mm is how far
its front stands in front of the panel face. outline holds the corner points "x y; x y; ..." in the same
x and y; without it the part is a rectangle turned clockwise by angle_deg. Rows of kind "hole" are cutouts in
the panel itself and are not listed in the table. Needs only Python 3.
"""
import csv
import sys
from html import escape
from pathlib import Path

INK, DIM, THIN = "#1b1b1b", "#0b5cad", "#8a8a8a"
KINDS = {"base": ("#ececea", None), "hole": ("#fff", None),
         "gauge": ("#fff", "Gauge"), "plate": ("#dfe8f3", "Plate with controls"),
         "light": ("#fbe9b0", "Light"), "handle": ("#e4e0d4", "Handle")}
SIDE, TOP, TABLE = 34, 34, 262  # margins, and room on the right for the table


def draw(rows):
    left, right = min(r["x"] - r["w"] / 2 for r in rows), max(r["x"] + r["w"] / 2 for r in rows)
    low, high = min(r["y"] - r["h"] / 2 for r in rows), max(r["y"] + r["h"] / 2 for r in rows)
    ox, oy = SIDE - left, TOP + high
    listed = [r for r in rows if r["kind"] not in ("base", "hole")]
    table_x = SIDE + right - left + 14
    width, height = table_x + TABLE, max(oy - low + 20, TOP + 9 * len(listed) + 70)
    out = []

    def text(x, y, s, size=6, color=INK, anchor="start", extra=""):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
                   f'text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')

    text(8, 12, "Main panel layout", 10, extra='font-weight="bold"')
    text(8, 21, "Measured from the DCS model, in mm, seen square to the panel. X is from the centreline, "
                "Y is up from the bottom edge of the panel.", 5.5, THIN)
    for r in sorted(rows, key=lambda r: list(KINDS).index(r["kind"]) if r["kind"] in ("base", "hole") else 9):
        style = f'fill="{KINDS[r["kind"]][0]}" stroke="{INK}" stroke-width="0.6"'
        if r["outline"]:
            points = " ".join(f"{ox + float(x):.1f},{oy - float(y):.1f}"
                              for x, y in (p.split() for p in r["outline"].split(";")))
            out.append(f'<polygon points="{points}" {style}/>')
        else:
            out.append(f'<rect x="{-r["w"] / 2:.1f}" y="{-r["h"] / 2:.1f}" width="{r["w"]:.1f}" '
                       f'height="{r["h"]:.1f}" transform="translate({ox + r["x"]:.1f} {oy - r["y"]:.1f}) '
                       f'rotate({float(r["angle_deg"] or 0):g})" {style}/>')
    for r in listed:
        text(ox + r["x"], oy - r["y"] + 2.8, r["id"], 8, DIM, "middle", 'font-weight="bold"')

    bottom = oy
    out.append(f'<line x1="{ox}" y1="{TOP - 4}" x2="{ox}" y2="{bottom + 8}" stroke="{DIM}" '
               f'stroke-width="0.4" stroke-dasharray="6 3 1.5 3"/>')
    for y in range(0, int(high) + 1, 100):
        out.append(f'<line x1="{SIDE - 6}" y1="{oy - y}" x2="{SIDE - 1}" y2="{oy - y}" stroke="{DIM}" '
                   f'stroke-width="0.4"/>')
        text(SIDE - 8, oy - y + 2, y, 5.5, DIM, "end")
    for x in range(int(left / 100) * 100, int(right) + 1, 100):
        out.append(f'<line x1="{ox + x}" y1="{oy - low + 2:.1f}" x2="{ox + x}" y2="{oy - low + 7:.1f}" '
                   f'stroke="{DIM}" stroke-width="0.4"/>')
        text(ox + x, oy - low + 13, x, 5.5, DIM, "middle")

    cols = ((0, "ID"), (16, "Part"), (138, "X"), (163, "Y"), (188, "Size"), (234, "In front"))
    for dx, head in cols:
        text(table_x + dx, TOP, head, extra='font-weight="bold"')
    y = TOP + 11
    for r in listed:
        size = f'{r["w"]:g} × {r["h"]:g}'
        for (dx, _), v in zip(cols, (r["id"], r["part"], f'{r["x"]:.1f}', f'{r["y"]:.1f}', size,
                                     f'{float(r["front_mm"]):.0f}')):
            text(table_x + dx, y, v)
        y += 9
    y += 8
    for color, label in KINDS.values():
        if label:
            out.append(f'<rect x="{table_x}" y="{y - 5}" width="8" height="6" fill="{color}" '
                       f'stroke="{INK}" stroke-width="0.4"/>')
            text(table_x + 14, y, label)
            y += 9
    text(table_x, y + 3, "In front: distance from the panel face to the front of the part.", 5.5, THIN)
    text(table_x, y + 11, "Size of a turned plate is its own width and height.", 5.5, THIN)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" '
            f'width="{width * 1.8:.0f}" height="{height * 1.8:.0f}" font-family="Arial, Helvetica, sans-serif">\n'
            f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(out) + "\n</svg>\n")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = Path(sys.argv[1])
    with source.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r.update(x=float(r["x_mm"]), y=float(r["y_mm"]), w=float(r["width_mm"]), h=float(r["height_mm"]))
        if r["kind"] not in KINDS:
            sys.exit(f"Row {r['id']}: unknown kind '{r['kind']}'.")
    target = source.with_suffix(".svg")
    target.write_text(draw(rows), encoding="utf-8", newline="\n")
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
