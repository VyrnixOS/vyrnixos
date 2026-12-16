#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Write data.js for the pages "Desktop" and "Software" of the installer.

make-data.py DESKTOPS.TSV SOFTWARE.TSV OUTPUT
make-data.py --software-json SOFTWARE.TSV OUTPUT   (for vyrnix-welcome)

The desktops come from the table of vyrnix-desktops, so a new meta package
appears in the installer without a change here. Window managers that tile are
named below; every other one is shown as floating.
"""
import csv
import json
import sys

# Sentences of the four customised sessions (shown with a screenshot)
VYRNIX = [
    ("sway", "sway", "wayland", "Kacheln, Wayland. Fenster ordnen sich von selbst, Bedienung mit der Tastatur.",
     "Tiling, Wayland. Windows arrange themselves, used with the keyboard."),
    ("labwc", "labwc", "wayland", "Schwebende Fenster, Wayland. Klassisch mit der Maus, klein und schnell.",
     "Floating windows, Wayland. Classic use with the mouse, small and fast."),
    ("i3", "i3-wm", "x11", "Kacheln, X11. Wie sway, für Programme und Treiber, die X11 brauchen.",
     "Tiling, X11. Like sway, for programs and drivers that need X11."),
    ("Openbox", "openbox", "x11", "Schwebende Fenster, X11. Klassisch mit Rechtsklick-Menü.",
     "Floating windows, X11. Classic, with a right-click menu."),
]
TILING = {"awesome", "bspwm", "herbstluftwm", "hyprland", "mango", "niri", "notion", "qtile",
          "river-classic", "stumpwm", "xmonad"}


def rows(path):
    with open(path, encoding="utf-8") as f:
        yield from csv.reader((x for x in f if x.strip() and not x.startswith("#")), delimiter="\t")


def software_list(path):
    return [{"id": i, "name": {"en": ne, "de": nd}, "text": {"en": te, "de": td}, "state": state,
             "minimal": mini == "yes", "unfree": "" if unfree == "-" else unfree, "size": int(size)}
            for i, state, mini, size, unfree, ne, nd, te, td in rows(path)]


def main():
    desktops, software, out = sys.argv[1:4]
    soft = software_list(software)
    if desktops == "--software-json":
        with open(out, "w", encoding="utf-8") as f:
            json.dump(soft, f, ensure_ascii=False, indent=1)
        return
    groups = {"de": [], "tiling": [], "floating": []}
    for package, name, kind, display, login, _sessions in rows(desktops):
        short = package.split("-", 2)[2]
        group = "de" if kind == "de" else "tiling" if short in TILING else "floating"
        groups[group].append({"id": package, "name": name, "display": display, "login": login})
    unknown = TILING - {g["id"].split("-", 2)[2] for g in groups["tiling"]}
    if unknown:
        sys.exit(f"make-data: not in {desktops}: {', '.join(sorted(unknown))}")
    data = {"vyrnix": [{"id": p, "name": n, "display": d, "image": f"{n.lower()}.jpg", "text": {"de": de, "en": en}}
                       for n, p, d, de, en in VYRNIX], "groups": groups, "software": soft}
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Written by make-data.py, do not edit\n.pragma library\nvar data = ")
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write(";\n")


main()
