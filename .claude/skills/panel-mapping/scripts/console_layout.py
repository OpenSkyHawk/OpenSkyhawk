#!/usr/bin/env python3
"""Draw where the panels sit on each side console (one SVG per console) from a layout CSV.

    python console_layout.py docs/_source/controllers/scans/Console_Layout.csv

Writes <console>_Console_Layout.svg next to the CSV. x_mm and y_mm are a panel's front-left corner:
x to the right from the left edge of the rail panels, y toward the rear from the front edge of the
front panel. Needs only Python 3.
"""
import csv
import sys
from html import escape
from pathlib import Path

INK, DIM, THIN = "#1b1b1b", "#0b5cad", "#8a8a8a"
FILL = {"panel": "#f4f4f2", "raised": "#dfe8f3", "blank": "#d9d9d6"}
TOP, NOTE = 30, 170  # top margin, and room on the right for labels


def draw(name, rows):
    left, right = min(r["x"] for r in rows), max(r["x"] + r["w"] for r in rows)
    bottom = max(r["y"] + r["h"] for r in rows)
    ox, width, height = 22 - left, 22 + right - left + NOTE, TOP + bottom + 22
    out = []

    def text(x, y, s, size=5, color=INK, anchor="start", extra=""):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
                   f'text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')

    text(6, 9, f"{name} console layout", 8, extra='font-weight="bold"')
    text(6, 16, "Measured from the DCS model, in mm. Y is the distance from the front edge of the front panel.",
         4.2, THIN)
    text(ox + 73, TOP - 3, "FRONT (forward)", 4.2, THIN, "middle")
    for kind in ("blank", "panel", "raised"):
        for r in (r for r in rows if r["kind"] == kind):
            out.append(f'<rect x="{ox + r["x"]:.1f}" y="{TOP + r["y"]:.1f}" width="{r["w"]:.1f}" '
                       f'height="{r["h"]:.1f}" fill="{FILL[kind]}" stroke="{INK}" stroke-width="0.5"/>')
            text(ox + r["x"] + r["w"] / 2, TOP + r["y"] + r["h"] / 2 + 1.8, r["id"], 6, DIM, "middle",
                 'font-weight="bold"')
    x = 22 + right - left + 10
    for dx, head in ((0, "ID"), (10, "Panel"), (92, "Y"), (108, "Height"), (130, "Units")):
        text(x + dx, TOP, head, 4.6, extra='font-weight="bold"')
    y = TOP + 8
    for r in rows:
        for dx, v in ((0, r["id"]), (10, r["panel"]), (92, f'{r["y"]:.1f}'), (108, f'{r["h"]:.1f}'),
                      (130, r["units"] or "–")):
            text(x + dx, y, v, 4.6)
        y += 7
    y += 5
    for kind, label in (("panel", "Panel on the rails"), ("blank", "Blank plate"),
                        ("raised", "Plate that is not on the rails")):
        if any(r["kind"] == kind for r in rows):
            out.append(f'<rect x="{x}" y="{y - 4}" width="6" height="5" fill="{FILL[kind]}" '
                       f'stroke="{INK}" stroke-width="0.3"/>')
            text(x + 10, y, label, 4.6)
            y += 7
    text(x, y + 3, "Units are the build height in Dzus units (9.525 mm each).", 4.2, THIN)
    text(x, y + 9, "Plates that are not rectangular are drawn as their outer size.", 4.2, THIN)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" '
            f'width="{width * 2.4:.0f}" height="{height * 2.4:.0f}" font-family="Arial, Helvetica, sans-serif">\n'
            f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(out) + "\n</svg>\n")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = Path(sys.argv[1])
    consoles = {}
    with source.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            r.update(x=float(r["x_mm"]), y=float(r["y_mm"]), w=float(r["width_mm"]), h=float(r["height_mm"]))
            consoles.setdefault(r["console"], []).append(r)
    for name, rows in consoles.items():
        target = source.with_name(f"{name}_Console_Layout.svg")
        target.write_text(draw(name, rows), encoding="utf-8", newline="\n")
        print(f"Wrote {target}")


if __name__ == "__main__":
    main()
