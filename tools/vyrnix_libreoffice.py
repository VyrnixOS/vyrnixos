#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Build theme/vyrnix-libreoffice-theme from the palette and LibreOffice's own icons.

Run in the repository root:
  python3 tools/vyrnix_libreoffice.py icons   # icons/ from Breeze Dark (+ Colibre Dark for gaps)
  python3 tools/vyrnix_libreoffice.py xcd     # registry/vyrnix.xcd (colour scheme, defaults)
  python3 tools/vyrnix_libreoffice.py check   # acceptance: only palette colours, complete links

Sources are the SVG icon sets as installed by Arch's libreoffice-fresh (read only),
which are upstream's files unchanged (icon-themes/ in LibreOffice core, release
libreoffice-<version>):
  images_breeze_dark_svg.zip   Breeze Dark, GPL-2.0-or-later
  images_colibre_dark_svg.zip  Colibre Dark, CC0-1.0; only for icons Breeze Dark lacks,
                               which LibreOffice would otherwise take from the light
                               Colibre (its fallback theme)
Only colour values change, never paths, shapes, file names or links
(the same rule as for vyrnix-icon-theme, docs/projekt/vyrnix-farben.md).

Colours are mapped by role, see ROLE below; every other colour is classified
(classify()): greys by lightness onto the background/foreground scale, coloured
values onto the accent of the nearest hue, "normal" (surfaces) or "light"
(lines and symbols) by lightness. Breeze's highlight blue is the accent
colour of the set and becomes the Vyrnix primary red, as in the GTK theme.
"""
import colorsys
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import P  # noqa: E402

LO = Path(os.environ.get("VYRNIX_LO", "/usr/lib/libreoffice"))
SRC_MAIN = LO / "share/config/images_breeze_dark_svg.zip"
SRC_FILL = LO / "share/config/images_colibre_dark_svg.zip"
DST = Path("theme/vyrnix-libreoffice-theme")
ICONS = DST / "icons"
XCD = DST / "registry/vyrnix.xcd"
INI = DST / "program/fundamental.override.ini"
THEME_ID = "vyrnix_svg"          # file images_vyrnix_svg.zip, shown as "Vyrnix (SVG)"
SCHEME = "VyrnixOS"              # name of the colour scheme in Tools > Options

# Breeze Dark's colours with a clear role (counts from 26.8.3: #eff0f1 3777x, #3daee9 1113x ...)
ROLE = {
    "#eff0f1": "fg1",       # the symbol itself (lines, glyphs)
    "#ffffff": "fg0",       # white highlights, text on accent
    "#3daee9": "red_l",     # Breeze highlight = accent -> Vyrnix primary (red light for icons)
    "#da4453": "orange_l",  # Breeze red = delete/error -> destructive is orange (rule 2)
    "#f47750": "orange",    # orange surfaces
    "#fdbc4b": "yellow_l",
    "#ffc35a": "yellow_l",
    "#27ae60": "green",
    "#2ecc71": "green_l",
    "#9b59b6": "purple_l",
    "#8e44ad": "purple",
    "#b3b3b3": "fg4",       # secondary grey
}
NEUTRAL = ["bg0_h", "bg0", "bg0_s", "bg1", "bg2", "bg3", "bg4", "gray", "fg4", "fg3", "fg2", "fg1", "fg0"]
# hue ranges (degrees) -> accent family; pink/magenta goes to purple, so it stays
# apart from the primary red
HUES = [(15, "red"), (42, "orange"), (70, "yellow"), (150, "green"), (185, "aqua"),
        (255, "blue"), (340, "purple"), (360, "red")]
HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F])")


def rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def norm(h):
    return "#" + "".join("%02x" % round(c * 255) for c in rgb(h))


def classify(h):
    """Palette name for a colour without an explicit role."""
    r, g, b = rgb(h)
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    if sat < 0.18 or max(r, g, b) - min(r, g, b) < 0.08:
        return min(NEUTRAL, key=lambda n: abs(colorsys.rgb_to_hls(*rgb(P[n]))[1] - light))
    deg = hue * 360
    fam = next(name for top, name in HUES if deg < top)
    ln = colorsys.rgb_to_hls(*rgb(P[fam]))[1]
    ll = colorsys.rgb_to_hls(*rgb(P[fam + "_l"]))[1]
    return fam + "_l" if abs(light - ll) <= abs(light - ln) else fam


def mapped(h):
    h = norm(h)
    return P[ROLE.get(h) or classify(h)]


def recolor(svg: str, stats: dict) -> str:
    def sub(m):
        new = mapped(m.group(0))
        stats[(norm(m.group(0)), new)] = stats.get((norm(m.group(0)), new), 0) + 1
        return new
    return HEX.sub(sub, svg)


def read_set(zpath):
    """{path: bytes} of the SVG files and {alias: target} from links.txt."""
    files, links = {}, {}
    with zipfile.ZipFile(zpath) as z:
        for n in z.namelist():
            if n.endswith(".svg"):
                files[n] = z.read(n)
            elif n == "links.txt":
                for line in z.read(n).decode().splitlines():
                    parts = line.split()
                    if len(parts) == 2:
                        links[parts[0]] = parts[1]
    return files, links


def reuse_toml(colibre):
    """REUSE.toml: Breeze Dark for all icons, Colibre Dark (CC0) for the files listed.
    In REUSE.toml the last matching annotation wins."""
    paths = ",\n".join(f'  "icons/{n}"' for n in colibre)
    return f'''# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
# Written by tools/vyrnix_libreoffice.py icons, do not edit by hand.
version = 1

[[annotations]]
path = ["icons/**/*.svg", "icons/links.txt"]
SPDX-FileCopyrightText = [
  "2014 Uri Herrera <kaisergreymon99@gmail.com>",
  "2015 Andreas Kainz <kainz.a@gmail.com> and other contributors (Breeze, LibreOffice)",
  "2026 The VyrnixOS Authors <https://vyrnixos.org>",
]
SPDX-License-Identifier = "GPL-2.0-or-later"

[[annotations]]
path = [
{paths}
]
SPDX-FileCopyrightText = [
  "2018 Andreas Kainz <kainz.a@gmail.com>",
  "2020-2022 Rizal Muttaqin <riz_17_oke@yahoo.co.id>",
  "2026 The VyrnixOS Authors <https://vyrnixos.org>",
]
SPDX-License-Identifier = "CC0-1.0"
'''


def broken(files, links):
    """(alias, final target) for links whose chain ends at no file."""
    out = []
    for a, t in links.items():
        seen = {a}
        while t in links and t not in seen:
            seen.add(t)
            t = links[t]
        if t not in files:
            out.append((a, t))
    return out


def cmd_icons():
    main_f, main_l = read_set(SRC_MAIN)
    fill_f, fill_l = read_set(SRC_FILL)
    have = set(main_f) | set(main_l)
    out_f = {n: ("breeze", d) for n, d in main_f.items()}
    out_l = dict(main_l)

    def take_from_fill(name):
        """Add an icon Breeze lacks: Colibre's file, or its link plus the target."""
        if name in out_f or name in out_l:
            return
        if name in fill_f:
            out_f[name] = ("colibre", fill_f[name])
        elif name in fill_l:
            tgt = fill_l[name]
            out_l[name] = tgt
            if tgt not in out_f and tgt not in out_l:
                take_from_fill(tgt)

    gaps = sorted((set(fill_f) | set(fill_l)) - have)
    for n in gaps:
        take_from_fill(n)
    if ICONS.exists():
        shutil.rmtree(ICONS)
    stats, origin = {}, {"breeze": 0, "colibre": 0}
    for n, (src, data) in sorted(out_f.items()):
        p = ICONS / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(recolor(data.decode("utf-8"), stats), encoding="utf-8")
        origin[src] += 1
    (ICONS / "links.txt").write_text("".join(f"{a} {t}\n" for a, t in sorted(out_l.items())))
    colibre = [n for n, (s, _) in sorted(out_f.items()) if s == "colibre"]
    (DST / "REUSE.toml").write_text(reuse_toml(colibre))
    print(f"icons: {origin['breeze']} from Breeze Dark, {origin['colibre']} from Colibre Dark, "
          f"{len(out_l)} links, {len(gaps)} gaps filled")
    rev = {}
    for (old, new), c in stats.items():
        rev.setdefault(new, []).append((c, old))
    name = {v: k for k, v in P.items()}
    for new in sorted(rev, key=lambda n: -sum(c for c, _ in rev[n])):
        olds = sorted(rev[new], reverse=True)
        print(f"  {name[new]:9} {new}  <- {sum(c for c, _ in olds):5}x  "
              + " ".join(o for _, o in olds[:8]) + (" ..." if len(olds) > 8 else ""))


# --- colour scheme -----------------------------------------------------------------
# Tools > Options > LibreOffice > Application Colors. Dark page (decision 2026-12-10).
# Roles: docs/projekt/vyrnix-farben.md; values are palette names.
DOC = {
    "DocColor": "bg0_h",            # the page: darkest background, like every view
    "DocBoundaries": "bg3",         # text boundaries
    "AppBackground": "bg1",         # around the page, lighter so the page stands out
    "TableBoundaries": "bg3",
    "FontColor": "fg1",             # automatic font colour
    "Links": "red_l",               # links are red light (rule 1)
    "LinksVisited": "purple_l",     # rule 6
    "Spell": "red_l",
    "Grammar": "blue_l",
    "SmartTags": "purple_l",
    "Shadow": "bg0_h",              # shadows are bg0_h (rule 7)
    "WriterTextGrid": "gray",
    "WriterBaselineGrid": "gray",
    "WriterFieldShadings": "bg2",
    "WriterIdxShadings": "bg2",
    "WriterDirectCursor": "fg1",
    "WriterSectionBoundaries": "bg3",
    "WriterHeaderFooterMark": "blue",
    "WriterPageBreaks": "blue",
    "WriterNonPrintChars": "blue_l",
    "HTMLSGML": "blue_l",
    "HTMLComment": "green_l",
    "HTMLKeyword": "red_l",
    "HTMLUnknown": "gray",
    "CalcGrid": "bg3",
    "CalcCellFocus": "red_l",
    "CalcDBFocus": "yellow_l",
    "CalcPageBreak": "blue",
    "CalcPageBreakManual": "blue_l",
    "CalcPageBreakAutomatic": "gray",
    "CalcHiddenColRow": "gray",
    "CalcTextOverflow": "red_l",
    "CalcComments": "purple_l",
    "CalcDetective": "blue_l",
    "CalcDetectiveError": "red_l",
    "CalcReference": "red_l",
    "CalcNotesBackground": "bg2",
    "CalcValue": "blue_l",
    "CalcFormula": "green_l",
    "CalcText": "fg1",
    "CalcProtectedBackground": "bg2",
    "DrawGrid": "gray",
    # change tracking: one accent per author
    "Author1": "red_l", "Author2": "orange_l", "Author3": "yellow_l", "Author4": "green_l",
    "Author5": "aqua_l", "Author6": "blue_l", "Author7": "purple_l", "Author8": "fg3",
    "Author9": "yellow",
    # Basic IDE and SQL view: the colours of the VyrnixOS terminal and editors
    "BASICEditor": "bg0_h", "BASICIdentifier": "fg1", "BASICComment": "gray",
    "BASICNumber": "purple_l", "BASICString": "green_l", "BASICOperator": "orange_l",
    "BASICKeyword": "red_l", "BASICError": "orange_l",
    "SQLIdentifier": "fg1", "SQLNumber": "purple_l", "SQLString": "green_l",
    "SQLOperator": "orange_l", "SQLKeyword": "red_l", "SQLParameter": "yellow_l",
    "SQLComment": "gray",
}
# entries that are hidden by default in LibreOffice's own schemes stay hidden
HIDDEN = {"CalcHiddenColRow"}
# links: LibreOffice applies the scheme colour only with IsVisible = true; otherwise
# the dark blue of the "Internet Link" character style stays, unreadable on the dark
# page. It changes the display only, never the document or the print.
SHOWN = {"Links", "LinksVisited"}


def xcd_text():
    def val(n):
        return int(P[n].lstrip("#"), 16)
    nodes = []
    for k, n in DOC.items():
        vis = ('<prop oor:name="IsVisible"><value>false</value></prop>' if k in HIDDEN else
               '<prop oor:name="IsVisible"><value>true</value></prop>' if k in SHOWN else "")
        nodes.append(f'     <node oor:name="{k}"><prop oor:name="Color"><value>{val(n)}</value></prop>{vis}</node>'
                     f'<!-- {n} {P[n]} -->')
    body = "\n".join(nodes)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT

VyrnixOS defaults for LibreOffice (package vyrnix-libreoffice-theme).
Written by tools/vyrnix_libreoffice.py xcd from tools/palette.py, do not edit by hand.

LibreOffice reads every .xcd file in share/registry/ as a default layer below
the user profile. These are defaults only: whatever is changed in
Tools > Options is stored in the user profile and wins.
- colour scheme "{SCHEME}" with the Vyrnix palette, dark page, and selected
- Appearance: UseOnlyWhiteDocBackground false, otherwise LibreOffice keeps the
  page in paper colour whatever the scheme says
- icon theme "{THEME_ID}" (images_{THEME_ID}.zip next to Arch's icon sets)
Widgets (buttons, menus, dialogs) keep coming from the GTK theme
vyrnix-gtk-theme, so the "LibreOffice Theme" switch stays off.
-->
<oor:data xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:oor="http://openoffice.org/2001/registry">
 <dependency file="main"/>
 <oor:component-data oor:package="org.openoffice.Office" oor:name="UI">
  <node oor:name="ColorScheme">
   <prop oor:name="CurrentColorScheme"><value>{SCHEME}</value></prop>
   <node oor:name="ColorSchemes">
    <node oor:name="{SCHEME}" oor:op="replace">
{body}
    </node>
   </node>
  </node>
 </oor:component-data>
 <oor:component-data oor:package="org.openoffice.Office" oor:name="Common">
  <node oor:name="Appearance">
   <prop oor:name="UseOnlyWhiteDocBackground"><value>false</value></prop>
  </node>
  <node oor:name="Misc">
   <prop oor:name="SymbolStyle"><value>{THEME_ID}</value></prop>
  </node>
 </oor:component-data>
</oor:data>
'''


def cmd_xcd():
    XCD.parent.mkdir(parents=True, exist_ok=True)
    XCD.write_text(xcd_text(), encoding="utf-8")
    print(f"written {XCD} ({len(DOC)} colour entries)")


def cmd_check():
    errs = []
    allowed = {v.lower() for v in P.values()}
    n = 0
    for p in sorted(ICONS.rglob("*.svg")):
        n += 1
        for m in HEX.finditer(p.read_text(encoding="utf-8")):
            if norm(m.group(0)) not in allowed:
                errs.append(f"{p}: colour {m.group(0)} not in the palette")
    links = {}
    for line in (ICONS / "links.txt").read_text().splitlines():
        a, t = line.split()
        links[a] = t
    # links that are already broken in LibreOffice's own sets (typos such as
    # ".pn", targets that no set has) are upstream's; only new breakage fails
    have_src = SRC_MAIN.is_file() and SRC_FILL.is_file()
    if have_src:
        main_f, main_l = read_set(SRC_MAIN)
        fill_f, fill_l = read_set(SRC_FILL)
        upstream = {a for f, l in ((main_f, main_l), (fill_f, fill_l)) for a, _ in broken(f, l)}
    else:
        # without LibreOffice installed only the own checks run
        print(f"note: {SRC_MAIN.parent} has no source sets, comparison with upstream skipped")
        upstream, fill_f, fill_l = {a for a, _ in broken(set(), {})}, {}, {}
    ours = {str(p.relative_to(ICONS)) for p in ICONS.rglob("*.svg")}
    known = 0
    for a, t in broken(ours, links):
        if a in upstream or not have_src:
            known += 1
        else:
            errs.append(f"links.txt: {a} -> {t} missing")
    # every icon of the fill set is present (no fallback to the light Colibre)
    have = {str(p.relative_to(ICONS)) for p in ICONS.rglob("*.svg")} | set(links)
    miss = (set(fill_f) | set(fill_l)) - have
    if miss:
        errs.append(f"{len(miss)} icons of Colibre Dark missing, e.g. {sorted(miss)[:3]}")
    # LibreOffice reads every line with "=" as a key, comments included
    for i, line in enumerate(INI.read_text().splitlines(), 1):
        if "=" in line and (line.lstrip().startswith(("#", ";")) or line.strip() != "Logo=0"):
            errs.append(f"{INI}:{i}: only Logo=0 may contain '=': {line!r}")
    if XCD.read_text(encoding="utf-8") != xcd_text():
        errs.append(f"{XCD} differs from the generator (run: xcd)")
    for e in errs[:30]:
        print("FAIL", e)
    print(f"{known} links broken already upstream (left as they are)")
    print(f"checked {n} icons, {len(links)} links: " + ("OK" if not errs else f"{len(errs)} problems"))
    return 1 if errs else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "icons":
        cmd_icons()
    elif cmd == "xcd":
        cmd_xcd()
    elif cmd == "check":
        sys.exit(cmd_check())
    else:
        print(__doc__)
        sys.exit(2)
