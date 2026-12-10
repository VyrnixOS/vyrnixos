#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Make and check theme/vyrnix-fastfetch/vyrnixos.txt (fastfetch logo).

  make   rasterise the VyrnixOS logo into terminal block characters
  check  the logo file in the repository is what `make` writes

The geometry is the one of the logo /usr/share/pixmaps/vyrnixos.svg
(base/vyrnixos.svg in this repository, viewBox 96x96): ring r=40 with
stroke 7 (red), V from (30,32) via (48,64) to (66,32) with stroke 8 and round
ends (fg0), dot r=4 at (48,76) (red_l). Each terminal cell is 4 units wide and
8 units high (two half-block pixels of 4x4), so the logo is 24 columns by 12
rows. fastfetch colours: $1 ring, $2 V, $3 dot (set in config.jsonc).
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "theme/vyrnix-fastfetch/vyrnixos.txt"
SIZE, CW, PH = 96, 4, 4          # viewBox, cell width, half-block pixel height
SUB = 8                          # supersampling per pixel side


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def shape(x, y):
    """Colour index at a point: 0 none, 1 ring, 2 V, 3 dot (later wins, as in SVG)."""
    c = 0
    if abs(math.hypot(x - 48, y - 48) - 40) <= 3.5:
        c = 1
    if min(seg_dist(x, y, 30, 32, 48, 64), seg_dist(x, y, 48, 64, 66, 32)) <= 4:
        c = 2
    if math.hypot(x - 48, y - 76) <= 4:
        c = 3
    return c


def pixel(col, row):
    """Dominant colour of a 4x4 pixel, or 0 if less than 40 % is covered."""
    n = [0, 0, 0, 0]
    for i in range(SUB):
        for j in range(SUB):
            n[shape(col * CW + (i + .5) * CW / SUB, row * PH + (j + .5) * PH / SUB)] += 1
    best = max((1, 2, 3), key=lambda k: n[k])
    return best if n[best] >= 0.4 * SUB * SUB else 0


def render():
    cols, rows = SIZE // CW, SIZE // PH // 2
    lines = []
    for r in range(rows):
        out, cur = "", None
        for c in range(cols):
            top, bot = pixel(c, 2 * r), pixel(c, 2 * r + 1)
            if not top and not bot:
                ch, col = " ", cur
            elif top and bot:
                # one colour per cell: the smaller shape wins (V and dot over ring)
                col = max(top, bot)
                ch = "█" if top == bot else ("▀" if top == col else "▄")
            else:
                col = top or bot
                ch = "▀" if top else "▄"
            if col != cur and ch != " ":
                out += f"${col}"
                cur = col
            out += ch
        lines.append(out.rstrip())
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines) + "\n"


def main():
    cmd = sys.argv[1] if len(sys.argv) == 2 else ""
    if cmd == "make":
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(render())
        print(f"{OUT.relative_to(ROOT)}: written")
    elif cmd == "check":
        if not OUT.exists() or OUT.read_text() != render():
            print("not up to date (run tools/vyrnix_fastfetch.py make)")
            sys.exit(1)
        print("vyrnix-fastfetch: logo matches the logo geometry")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
