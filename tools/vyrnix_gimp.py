#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Make and check theme/vyrnix-gimp-theme.

  splash  render splash/vyrnix-splash.svg to the extension's splashes/vyrnix.png
  check   palette colours only, metainfo consistent, PNG matches the SVG
"""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import P  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DST = ROOT / "theme/vyrnix-gimp-theme"
EXT_ID = "org.vyrnixos.extension.vyrnix-theme"
EXT = DST / "extension" / EXT_ID
CSS = EXT / "themes/Vyrnix/gimp.css"
SVG = DST / "splash/vyrnix-splash.svg"
PNG = EXT / "splashes/vyrnix.png"
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def cmd_splash():
    # fixed font and no metadata time stamp, so the PNG is the same each time
    subprocess.run(["rsvg-convert", "--format=png", "-o", str(PNG), str(SVG)],
                   check=True)
    print(f"{PNG.relative_to(ROOT)}: written")


def cmd_check():
    errs = []
    pal = {v.lower() for v in P.values()}
    for f in (CSS, SVG):
        for i, line in enumerate(f.read_text().splitlines(), 1):
            for h in HEX.findall(line):
                if h.lower() not in pal:
                    errs.append(f"{f.relative_to(ROOT)}:{i}: {h} not in the palette")
        if re.search(r"rgba?\(", f.read_text()):
            errs.append(f"{f.relative_to(ROOT)}: use palette hex values, not rgb()")
    # the CSS must load Default's dark styles, which GIMP's Arch package ships
    if 'url("file:///usr/share/gimp/3.0/themes/Default/common-dark.css")' not in CSS.read_text():
        errs.append(f"{CSS.relative_to(ROOT)}: import of Default/common-dark.css missing")
    meta = EXT / f"{EXT_ID}.metainfo.xml"
    comp = ET.parse(meta).getroot()
    if comp.findtext("id") != EXT_ID or comp.findtext("extends") != "org.gimp.GIMP":
        errs.append(f"{meta.relative_to(ROOT)}: id or extends wrong")
    for v in comp.iter("value"):
        if not (EXT / v.text).is_dir():
            errs.append(f"{meta.relative_to(ROOT)}: {v.get('key')} -> {v.text} missing")
    # the splash PNG must be the rendering of the SVG source
    fresh = subprocess.run(["rsvg-convert", "--format=png", str(SVG)],
                           check=True, capture_output=True).stdout
    if not PNG.is_file() or PNG.read_bytes() != fresh:
        errs.append(f"{PNG.relative_to(ROOT)}: not the rendering of the SVG "
                    "(tools/vyrnix_gimp.py splash)")
    for e in errs:
        print(e)
    if errs:
        sys.exit(1)
    print("vyrnix-gimp-theme: OK")


if __name__ == "__main__":
    {"splash": cmd_splash, "check": cmd_check}[sys.argv[1]]()
