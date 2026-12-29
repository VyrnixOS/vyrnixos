#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Write the Vyrnix look for the desktop environments (decision 2026-12-29).

    tools/vyrnix_de_style.py           write theme/vyrnix-de-style/root/
    tools/vyrnix_de_style.py check     compare only, exit 1 if a file differs
    tools/vyrnix_de_style.py upstream CINNAMON_CSS LXQT_THEME_DIR
        renew the two parts derived from the projects themselves: the colors
        of /usr/share/cinnamon/theme/cinnamon.css and the LXQt theme "dark"

Everything comes from the one palette (tools/palette.py): window frames for
Xfce (xfwm4) and MATE (metacity-1), the Cinnamon shell, the LXQt panel and
palette. Only colors and pictures are set; panels, menus, keys and behaviour
stay as the developers of each desktop made them. The files written by hand
(defaults, Plasma global theme) lie in the same tree.
"""
import colorsys
import re
import shutil
import sys
from pathlib import Path

from palette import P

ROOT = Path(__file__).resolve().parent.parent / "theme/vyrnix-de-style/root"
THEME = "usr/share/themes/vyrnix-gtk-theme"
# REUSE-IgnoreStart
LGPL = "SPDX-License-Identifier: LGPL-2.1-or-later"
# REUSE-IgnoreEnd
SPDX = ("SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>",
        "SPDX-License-Identifier: MIT")
OUT = {}


def put(path, text):
    OUT[path] = text


# ---- xfwm4: XPM pictures, drawn pixel by pixel ----------------------------
H, W = 28, 28      # title bar height, button width


def xpm(name, w, h, pixel):
    """pixel(x, y) -> color or None (transparent)"""
    chars = " .+@#$%&*=-;>,')!~{]^/(_:<[}|1234567890abcdefghijkl"
    colors, rows = {}, []
    for y in range(h):
        row = ""
        for x in range(w):
            c = pixel(x, y) or "None"
            colors.setdefault(c, chars[len(colors)])
            row += colors[c]
        rows.append(f'"{row}"')
    head = [f'"{w} {h} {len(colors)} 1"'] + [f'"{k} c {c}"' for c, k in colors.items()]
    ident = name.replace("-", "_")
    return (f"/* XPM */\n/* {SPDX[0]}\n * {SPDX[1]} */\n"
            f"static char * {ident}_xpm[] = {{\n" + ",\n".join(head + rows) + "};\n")


def mix(a, b, t):
    a, b = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def glyph(kind, x, y):
    """Coverage 0..1 of a 10 x 10 symbol in the middle of the button"""
    x, y = x - W // 2 + 5, y - H // 2 + 5
    if not (0 <= x < 10 and 0 <= y < 10):
        return 0
    if kind == "close":
        d = min(abs(x - y), abs(x + y - 9))
        return {0: 1, 1: 0.45}.get(d, 0)
    if kind == "maximize":
        return 1 if x in (0, 9) or y in (0, 9) or y == 1 else 0
    if kind == "maximize-toggled":
        big = 2 <= x and y <= 7 and (x in (2, 9) or y in (0, 7))
        small = x <= 7 and y >= 2 and (x in (0, 7) or y in (2, 9))
        return 1 if small or (big and (x > 7 or y < 2)) else 0
    if kind == "hide":
        return 1 if y in (8, 9) else 0
    if kind == "shade":
        return 1 if y in (0, 1) else 0
    if kind == "shade-toggled":
        return 1 if y in (0, 1) or (y in (4, 5) and 2 <= x <= 7) else 0
    if kind in ("stick", "stick-toggled"):
        r = ((x - 4.5) ** 2 + (y - 4.5) ** 2) ** 0.5
        if kind == "stick-toggled":
            return 1 if r < 3.6 else 0.4 if r < 4.3 else 0
        return 1 if 2.6 < r < 4 else 0.4 if 2 < r < 4.6 else 0
    if kind == "menu":
        return 1 if y in (1, 4, 7) else 0
    raise ValueError(kind)


def xfwm4():
    d = f"{THEME}/xfwm4"
    act, ina = P["red"], P["bg1"]
    for state, bg in (("active", act), ("inactive", ina)):
        for n in range(1, 6):
            put(f"{d}/title-{n}-{state}.xpm", xpm(f"title-{n}-{state}", 4, H, lambda x, y: bg))
        for side in ("left", "right"):
            put(f"{d}/{side}-{state}.xpm", xpm(f"{side}-{state}", 1, 8, lambda x, y: bg))
            put(f"{d}/top-{side}-{state}.xpm", xpm(f"top-{side}-{state}", 1, H, lambda x, y: bg))
            put(f"{d}/bottom-{side}-{state}.xpm", xpm(f"bottom-{side}-{state}", 8, 1, lambda x, y: bg))
        put(f"{d}/bottom-{state}.xpm", xpm(f"bottom-{state}", 8, 1, lambda x, y: bg))
    looks = {"active": (act, P["fg0"]), "inactive": (ina, P["fg4"]),
             "prelight": (P["red_l"], P["fg0"]), "pressed": (P["bg0_h"], P["fg0"])}
    for kind in ("menu", "close", "hide", "maximize", "maximize-toggled", "shade", "shade-toggled",
                 "stick", "stick-toggled"):
        for state, (bg, fg) in looks.items():
            put(f"{d}/{kind}-{state}.xpm", xpm(f"{kind}-{state}", W, H, lambda x, y: mix(bg, fg, glyph(kind, x, y))))
    put(f"{d}/themerc", f"""# {SPDX[0]}
# {SPDX[1]}
#
# Vyrnix window frames for Xfce (xfwm4), written by tools/vyrnix_de_style.py.
# Colors only: button order and behaviour stay as set in Xfce.
active_text_color={P['fg0']}
inactive_text_color={P['fg4']}
title_shadow_active=false
title_shadow_inactive=false
full_width_title=true
title_vertical_offset_active=0
title_vertical_offset_inactive=0
button_offset=0
button_spacing=0
show_app_icon=true
""")


# ---- metacity-1: MATE (marco) and GNOME Flashback -------------------------
def metacity():
    def button(fn, bg, fg):
        ops = [f'<rectangle color="{bg}" filled="true" x="0" y="0" width="width" height="height"/>'] if bg else []
        c = 'x1="width/2-4" x2="width/2+4"'
        ops += {
            "close": [f'<line color="{fg}" width="2" x1="width/2-4" y1="height/2-4" x2="width/2+4" y2="height/2+4"/>',
                      f'<line color="{fg}" width="2" x1="width/2+4" y1="height/2-4" x2="width/2-4" y2="height/2+4"/>'],
            "minimize": [f'<line color="{fg}" width="2" {c} y1="height/2+4" y2="height/2+4"/>'],
            "maximize": [f'<rectangle color="{fg}" x="width/2-5" y="height/2-5" width="9" height="9"/>',
                         f'<line color="{fg}" {c} y1="height/2-4" y2="height/2-4"/>'],
            "restore": [f'<rectangle color="{fg}" x="width/2-5" y="height/2-2" width="7" height="7"/>',
                        f'<line color="{fg}" x1="width/2-2" x2="width/2+5" y1="height/2-5" y2="height/2-5"/>',
                        f'<line color="{fg}" x1="width/2+5" x2="width/2+5" y1="height/2-5" y2="height/2+2"/>'],
            "menu": ['<icon x="(width-mini_icon_width)/2" y="(height-mini_icon_height)/2" '
                     'width="mini_icon_width" height="mini_icon_height"/>'],
        }[fn]
        return "\n    ".join(ops)

    looks = {"focus": (None, P["fg0"]), "unfocus": (None, P["fg4"]),
             "hover": (P["red_l"], P["fg0"]), "press": (P["bg0_h"], P["fg0"])}
    x = [f"""<?xml version="1.0"?>
<!--
{SPDX[0]}
{SPDX[1]}

Vyrnix window frames for MATE (marco), written by tools/vyrnix_de_style.py.
Colors only: which buttons are shown and where is set in MATE.
-->
<metacity_theme>
<info>
  <name>Vyrnix</name>
  <author>The VyrnixOS Authors</author>
  <copyright>2026 The VyrnixOS Authors</copyright>
  <date>2026-12-29</date>
  <description>VyrnixOS dark theme</description>
</info>
<frame_geometry name="normal" title_scale="medium">
  <distance name="left_width" value="1"/><distance name="right_width" value="1"/>
  <distance name="bottom_height" value="1"/>
  <distance name="left_titlebar_edge" value="1"/><distance name="right_titlebar_edge" value="1"/>
  <distance name="title_vertical_pad" value="4"/>
  <aspect_ratio name="button" value="1.0"/>
  <border name="title_border" left="6" right="6" top="2" bottom="2"/>
  <border name="button_border" left="0" right="0" top="0" bottom="0"/>
</frame_geometry>
<frame_geometry name="maximized" parent="normal">
  <distance name="left_width" value="0"/><distance name="right_width" value="0"/>
  <distance name="bottom_height" value="0"/>
  <distance name="left_titlebar_edge" value="0"/><distance name="right_titlebar_edge" value="0"/>
</frame_geometry>
<frame_geometry name="border" has_title="false" parent="normal">
  <distance name="title_vertical_pad" value="0"/>
  <distance name="left_titlebar_edge" value="0"/><distance name="right_titlebar_edge" value="0"/>
  <border name="title_border" left="0" right="0" top="0" bottom="1"/>
</frame_geometry>"""]
    for s, bg, fg in (("focus", P["red"], P["fg0"]), ("unfocus", P["bg1"], P["fg4"])):
        x.append(f"""<draw_ops name="back_{s}">
    <rectangle color="{bg}" filled="true" x="0" y="0" width="width" height="height"/>
</draw_ops>
<draw_ops name="title_{s}">
    <title color="{fg}" x="(0 `max` ((width-title_width)/2))" y="(0 `max` ((height-title_height)/2))"/>
</draw_ops>""")
    for fn in ("close", "minimize", "maximize", "restore", "menu"):
        for look, (bg, fg) in looks.items():
            x.append(f'<draw_ops name="{fn}_{look}">\n    {button(fn, bg, fg)}\n</draw_ops>')
    x.append('<draw_ops name="none">\n    <tint color="#000000" alpha="0.0" x="0" y="0" width="0" height="0"/>\n</draw_ops>')
    for s in ("focus", "unfocus"):
        for kind, geo, maxfn in (("normal", "normal", "maximize"), ("maximized", "maximized", "restore"),
                                 ("border", "border", None)):
            x.append(f'<frame_style name="{kind}_{s}" geometry="{geo}">\n'
                     f'  <piece position="entire_background" draw_ops="back_{s}"/>'
                     + (f'\n  <piece position="title" draw_ops="title_{s}"/>' if maxfn else ""))
            for fn in ("close", "minimize", "maximize", "menu"):
                for state, look in (("normal", s), ("prelight", "hover"), ("pressed", "press")):
                    op = f"{maxfn if fn == 'maximize' else fn}_{look}" if maxfn else "none"
                    x.append(f'  <button function="{fn}" state="{state}" draw_ops="{op}"/>')
            x.append("</frame_style>")
    for name, kind, full in (("normal", "normal", "maximized"), ("border", "border", "border")):
        x.append(f'<frame_style_set name="{name}">')
        for s, f in (("focus", "yes"), ("unfocus", "no")):
            x.append(f'  <frame focus="{f}" state="normal" resize="both" style="{kind}_{s}"/>')
            for st in ("maximized", "shaded", "maximized_and_shaded"):
                x.append(f'  <frame focus="{f}" state="{st}" style="{(kind if st == "shaded" else full)}_{s}"/>')
        x.append("</frame_style_set>")
    for t in ("normal", "dialog", "modal_dialog", "menu", "utility"):
        x.append(f'<window type="{t}" style_set="normal"/>')
    x.append('<window type="border" style_set="border"/>\n</metacity_theme>\n')
    put(f"{THEME}/metacity-1/metacity-theme-1.xml", "\n".join(x))


# ---- LXQt: palette for the programs, style sheets for panel and runner -----
def lxqt():
    put("usr/share/lxqt/palettes/Vyrnix", f"""# {SPDX[0]}
# {SPDX[1]}
[Palette]
base_color={P['bg0_h']}
highlight_color={P['red']}
highlighted_text_color={P['fg0']}
link_color={P['red_l']}
link_visited_color={P['purple_l']}
text_color={P['fg1']}
tooltip_base_color={P['bg0_s']}
tooltip_text_color={P['fg1']}
window_color={P['bg0']}
window_text_color={P['fg1']}
""")


# ---- derived from the projects: same shapes, Vyrnix colors ----------------
RAMP = [(0.0, P["bg0_h"]), (0.11, P["bg0_h"]), (0.15, P["bg0"]), (0.21, P["bg0_s"]), (0.24, P["bg1"]),
        (0.29, P["bg2"]), (0.42, P["bg3"]), (0.50, P["fg4"]), (0.71, P["fg4"]), (0.87, P["fg1"]), (1.0, P["fg0"])]


def recolor(r, g, b):
    """Greys go to the Vyrnix ramp, blue accents to the Vyrnix red, the rest stays"""
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if max(r, g, b) - min(r, g, b) <= 12:
        for (l0, c0), (l1, c1) in zip(RAMP, RAMP[1:]):
            if l <= l1:
                return mix(c0, c1, (l - l0) / (l1 - l0))
    if 0.52 < h < 0.68:
        return P["red"] if l < 0.6 else P["red_l"]
    if (h < 0.03 or h > 0.97) and s > 0.6 and l < 0.35:     # dark reds of LXQt "dark"
        return P["red"]
    return f"#{r:02x}{g:02x}{b:02x}"


def recolor_text(text):
    def hexa(m):
        c = m[1] if len(m[1]) == 6 else "".join(x * 2 for x in m[1])
        return recolor(*(int(c[i:i + 2], 16) for i in (0, 2, 4)))

    def rgba(m):
        r, g, b = (int(x) for x in m.group(1, 2, 3))
        if (r, g, b) in ((0, 0, 0), (255, 255, 255)):     # shades and highlights
            return m[0]
        c = recolor(r, g, b)
        return "rgba(" + ", ".join(str(int(c[i:i + 2], 16)) for i in (1, 3, 5)) + f", {m[4]})"

    def hsv(m):
        r, g, b = colorsys.hsv_to_rgb(int(m[1]) / 360, int(m[2]) / 255, int(m[3]) / 255)
        return recolor(*(round(x * 255) for x in (r, g, b)))

    text = re.sub(r"hsv\((\d+), *(\d+), *(\d+)\)", hsv, text)
    text = re.sub(r"rgba\((\d+), *(\d+), *(\d+), *([\d.]+%?)\)", rgba, text)
    return re.sub(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", hexa, text)


def cinnamon(css):
    """Only the declarations whose color changes; the rest is imported from Cinnamon"""
    out = [f"""/* SPDX-FileCopyrightText: The Cinnamon Project
 * {SPDX[0]}
 * SPDX-License-Identifier: GPL-2.0-or-later
 *
 * Vyrnix colors for the Cinnamon shell, written by tools/vyrnix_de_style.py.
 * Everything else comes from the theme of Cinnamon itself, so its panel,
 * menus and sizes stay as they are, also after an update. */
@import url("/usr/share/cinnamon/theme/cinnamon.css");
"""]
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        ds = [d.strip() for d in body.split(";") if d.strip()]
        ds = [n for d, n in ((d, recolor_text(d)) for d in ds) if n.lower() != d.lower()]
        if ds:
            out.append(" ".join(sel.split()) + " {\n  " + ";\n  ".join(ds) + ";\n}")
    f = ROOT / THEME / "cinnamon/cinnamon.css"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("\n".join(out) + "\n")


def lxqt_theme(src):
    dst = ROOT / "usr/share/lxqt/themes/Vyrnix"
    for f in sorted(Path(src).rglob("*")):
        if f.is_dir() or f.name in ("preview.png", "wallpaper.cfg"):
            continue
        t = dst / f.relative_to(src)
        t.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix == ".qss":
            t.write_text(f"/* SPDX-FileCopyrightText: The LXQt Project\n * {SPDX[0]}\n"
                         f" * {LGPL}\n *\n"
                         " * LXQt theme \"dark\" in the Vyrnix colors (tools/vyrnix_de_style.py). */\n"
                         # solid instead of see-through black: LXQt has no compositor by default
                         + re.sub(r"rgba\(0, *0, *0, *(?:40|50|80)%\)", P["bg0"], recolor_text(f.read_text())))
        else:
            shutil.copyfile(f, t)
    (dst / "wallpaper.cfg").write_text(f"# {SPDX[0]}\n# {SPDX[1]}\nwallpapers/size=1\n"
                                       "wallpapers/1/file=/usr/share/backgrounds/vyrnix.jpg\n")


if __name__ == "__main__":
    if sys.argv[1:2] == ["upstream"]:
        cinnamon(Path(sys.argv[2]).read_text())
        lxqt_theme(sys.argv[3])
        sys.exit()
    xfwm4()
    metacity()
    lxqt()
    bad = 0
    for rel, text in OUT.items():
        f = ROOT / rel
        if sys.argv[1:] == ["check"]:
            if not f.exists() or f.read_text() != text:
                print(f"differs: {rel}")
                bad += 1
        else:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
    print(f"{len(OUT)} files, {bad} differ" if sys.argv[1:] else f"{len(OUT)} files written")
    sys.exit(bool(bad))
