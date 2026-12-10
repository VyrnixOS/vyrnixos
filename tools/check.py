#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Abnahmeprüfungen für theme/, skel/, greeter/ und die erzeugten Webseiten (Aufruf im Repo-Root: python3 tools/check.py).

Prüft: alte Adwaita-Hexwerte, nur Palettenfarben, gtk-4.0/gtk.css nur @define-color (Theme: plus eine @import-Zeile),
keine Adwaita/GNOME-Namen, SPDX-Abdeckung (Kopfzeile oder REUSE.toml), Lizenzzuordnung und ob
die Dateien parsbar sind. Das Icon-Theme prüft zusätzlich tools/vyrnix_icons.py check; seine SVGs
behalten Papirus-Farben für Symbole und Papirus-Dateinamen und sind von den Farb-/Namensprüfungen
ausgenommen.
Exit-Code 1, wenn eine Pflichtprüfung fehlschlägt.
"""
import collections
import fnmatch
import os
import re
import subprocess
import sys
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palette import P  # noqa: E402

PAL = {v[1:]: k for k, v in P.items()}
OLD = "242424|1e1e1e|303030|383838|3584e4|78aeed|c01c28|e01b24|26a269|cd9309"
COPYLEFT = {"theme/vyrnix-gtk-theme/gtk-3.0/gtk.css", "theme/vyrnix-gtk-theme/index.theme",
            "theme/vyrnix-icon-theme/index.theme"}
ICONS = "theme/vyrnix-icon-theme"
failed = []


def files(roots=("theme", "skel", "greeter")):
    for root in roots:
        for d, _, fs in os.walk(root):
            if "LICENSES" in d.split(os.sep) or d == ICONS or d.startswith(ICONS + os.sep):
                continue
            for f in fs:
                if (f == "LICENSE" or f.endswith((".md", ".jpg", ".png", ".license"))
                        or os.path.islink(os.path.join(d, f))):
                    continue
                yield os.path.join(d, f)


def report(name, ok, detail=""):
    print(f"[{'OK ' if ok else 'FEHLER'}] {name}" + (f": {detail}" if detail else ""))
    if not ok:
        failed.append(name)


def strip_css_comments(s):
    return re.sub(r"/\*.*?\*/", "", s, flags=re.S)


# 1. alte Adwaita-Hexwerte
hits = []
for p in files():
    for i, line in enumerate(strip_css_comments(open(p).read()).splitlines(), 1):
        if re.search(rf"#({OLD})\b|=({OLD})\b", line, re.I):
            hits.append(f"{p}:{i}")
report("keine alten Adwaita-Hexwerte", not hits, ", ".join(hits[:5]))

# 2. nur Palettenfarben
found, foreign = collections.Counter(), collections.Counter()
for p in files():
    s = strip_css_comments(open(p).read())
    s = "\n".join(l for l in s.splitlines() if not l.lstrip().startswith(("#!", "# ", "// ")))
    toks = []
    for m in re.finditer(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6})\b", s):
        h = m.group(1).lower()
        toks.append(h[2:] if (len(h) == 8 and p.endswith(".conf") and "qt" in p) else h[:6])
    toks += [m.group(1).lower() for m in re.finditer(r"(?<![#\w])=([0-9a-fA-F]{6})([0-9a-fA-F]{2})?\b", s)]
    for m in re.finditer(r"cursor=([0-9a-f]{6}) ([0-9a-f]{6})", s):
        toks += [m.group(1), m.group(2)]
    toks += ["%02x%02x%02x" % tuple(map(int, m.groups()))
             for m in re.finditer(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", s)]
    toks += ["%02x%02x%02x" % tuple(map(int, m.groups()))
             for m in re.finditer(r"^\w+=(\d{1,3}),(\d{1,3}),(\d{1,3})$", s, flags=re.M)]
    toks += [m.group(1) for m in re.finditer(r"\b(white|black)\b", s)]
    for t in toks:
        (found if t in PAL else foreign)[(t, p) if t not in PAL else t] += 1
report("nur Palettenfarben", not foreign,
       f"{sum(found.values())} Farbangaben, {len(found)} Palettenfarben" if not foreign else str(dict(foreign)))
print("       " + " ".join(f"#{k}({PAL[k]}):{v}" for k, v in found.most_common()))

# 3. gtk-4.0/gtk.css nur @define-color; im Theme genau eine @import-Zeile des eingebauten
#    GTK4-Themes als erste Anweisung (damit GTK_THEME=vyrnix-gtk-theme vollständig gestylt ist)
GTK4_IMPORT = '@import url("resource:///org/gtk/libgtk/theme/Default/Default-dark.css");'
for p, imp in (("theme/vyrnix-gtk-theme/gtk-4.0/gtk.css", True), ("skel/sway/.config/gtk-4.0/gtk.css", False)):
    stmts = [l.strip() for l in strip_css_comments(open(p).read()).splitlines() if l.strip()]
    head_ok = (stmts[:1] == [GTK4_IMPORT]) if imp else True
    rest = stmts[1:] if imp else stmts
    bad = [l for l in rest if not re.match(r"@define-color [a-z_]+ [^;{}]+;$", l)]
    report(f"{p} nur @define-color" + (" (+ genau eine @import-Zeile am Anfang)" if imp else ""),
           head_ok and not bad, str(bad[:3]) if head_ok else "erste Anweisung ist nicht die @import-Zeile")
report("gtk-4.0/gtk.css in Theme (ohne @import-Zeile) und skel identisch",
       open("theme/vyrnix-gtk-theme/gtk-4.0/gtk.css").read().replace(GTK4_IMPORT + "\n", "", 1)
       == open("skel/sway/.config/gtk-4.0/gtk.css").read())

# 4. Namen
names = [p for r in ("theme", "skel", "docs", "tools") for d, ds, fs in os.walk(r)
         for p in [os.path.join(d, x) for x in ds + fs]
         if re.search(r"adwaita|gnome", os.path.basename(p), re.I) and not p.startswith(ICONS + os.sep)]
report("kein Adwaita/GNOME in Datei-/Ordnernamen", not names, str(names))
disp = [f"{p}: {l}" for p in files() for l in open(p).read().splitlines()
        if re.match(r"(Name|ColorScheme)=", l) and re.search(r"adwaita|gnome", l, re.I)]
report("kein Adwaita/GNOME in Anzeigenamen", not disp, str(disp))

# 5. SPDX und Lizenzen
tracked = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split()
reuse = []                                      # (Ordner, Muster, Lizenz, Copyright vorhanden)
for p in tracked:
    if os.path.basename(p) == "REUSE.toml":
        for a in tomllib.load(open(p, "rb")).get("annotations", []):
            for pat in ([a["path"]] if isinstance(a["path"], str) else a["path"]):  # REUSE: string or list
                reuse.append((os.path.dirname(p), pat, a.get("SPDX-License-Identifier"),
                              bool(a.get("SPDX-FileCopyrightText"))))


def from_reuse(p):
    # REUSE 3.3: when several annotations match, the last one wins
    for d, pat, l, c in reversed(reuse):
        rel = os.path.relpath(p, d)
        if not rel.startswith("..") and (fnmatch.fnmatch(rel, pat) or
                                         (pat.startswith("**/") and fnmatch.fnmatch(rel, pat[3:]))):
            return (l, c)
    return None


lic, svg_lic = {}, collections.Counter()
for p in tracked:
    if re.search(r"(^|/)LICENSES/|(^|/)LICENSE$|\.gitignore$|\.license$", p) or os.path.islink(p):
        continue                                # Symlinks haben keinen eigenen Inhalt
    r = from_reuse(p)
    if r:
        lic[p] = r
        svg_lic[r[0]] += 1
        continue
    side = p + ".license"                       # REUSE-Begleitdatei (z. B. für erzeugte .SRCINFO)
    s = open(side if os.path.exists(side) else p, errors="replace").read()
    # REUSE-IgnoreStart
    m = re.search(r"SPDX-License-Identifier: (\S+)", s)
    # REUSE-IgnoreEnd
    lic[p] = (m.group(1) if m else None, "SPDX-FileCopyrightText" in s)
missing = [p for p, (l, c) in lic.items() if not l or not c]
report("SPDX-Header in jeder Datei", not missing, str(missing))
wrong = [p for p in COPYLEFT if lic.get(p, (None,))[0] == "MIT"] + \
        [p for p in lic if p.startswith(ICONS) and p.endswith(".svg") and lic[p][0] != "GPL-3.0-only"]
report("keine Copyleft-Datei als MIT", not wrong, str(wrong))
for l, n in collections.Counter(v[0] for v in lic.values()).items():
    print(f"       {l}: {n} Dateien" + (f" (davon {svg_lic[l]} über REUSE.toml)" if svg_lic[l] else ""))

# 6. Parser (optional, wenn Bibliotheken vorhanden)
try:
    from gi.repository import GLib
    for p in ("theme/vyrnix-gtk-theme/index.theme", "skel/sway/.config/gtk-3.0/settings.ini",
              "skel/sway/.config/gtk-4.0/settings.ini", "theme/vyrnix-kde-theme/color-schemes/Vyrnix.colors",
              "skel/sway/.config/kdeglobals", "skel/sway/.config/kdenliverc",
              "skel/sway/schemas/90_vyrnix-skel-sway.gschema.override"):
        k = GLib.KeyFile()
        k.load_from_file(p, GLib.KeyFileFlags.NONE)
    report("GKeyFile liest index.theme, settings.ini, Vyrnix.colors, kdeglobals, kdenliverc, gschema.override", True)
except ImportError:
    print("[--] GKeyFile-Prüfung übersprungen (PyGObject fehlt)")
try:
    from PyQt5.QtCore import QSettings
    bad = []
    for p in ("theme/vyrnix-qt-theme/qt5ct/colors/vyrnix.conf", "theme/vyrnix-qt-theme/qt6ct/colors/vyrnix.conf",
              "skel/sway/.config/qt5ct/qt5ct.conf", "skel/sway/.config/qt6ct/qt6ct.conf"):
        s = QSettings(p, QSettings.IniFormat)
        if any("SPDX" in k for k in s.allKeys()) or s.status() != QSettings.NoError:
            bad.append(p)
    n5 = len(QSettings("theme/vyrnix-qt-theme/qt5ct/colors/vyrnix.conf", QSettings.IniFormat).value("ColorScheme/active_colors"))
    n6 = len(QSettings("theme/vyrnix-qt-theme/qt6ct/colors/vyrnix.conf", QSettings.IniFormat).value("ColorScheme/active_colors"))
    report("QSettings liest Qt-Paletten und qt5ct/qt6ct.conf", not bad and n5 == 21 and n6 == 22,
           f"Rollen qt5={n5}, qt6={n6}" + (f", Probleme: {bad}" if bad else ""))
except ImportError:
    print("[--] QSettings-Prüfung übersprungen (PyQt5 fehlt)")
for ver, css in (("3.0", ["theme/vyrnix-gtk-theme/gtk-3.0/gtk.css", "skel/sway/.config/waybar/style.css",
                          "skel/sway/.config/wofi/style.css"]),
                 ("4.0", ["theme/vyrnix-gtk-theme/gtk-4.0/gtk.css", "greeter/vyrnix-regreet.css"])):
    code = ("import gi,sys; gi.require_version('Gtk','%s'); from gi.repository import Gtk\n"
            "n=0\nfor f in sys.argv[1:]:\n e=[]; p=Gtk.CssProvider(); "
            "p.connect('parsing-error', lambda a,b,c: e.append(c.message)); p.load_from_path(f); n+=len(e)\n"
            "print(n)" % ver)
    r = subprocess.run([sys.executable, "-c", code] + css, capture_output=True, text=True)
    out = r.stdout.strip().splitlines()
    if r.returncode == 0 and out:
        report(f"GTK {ver} parst CSS fehlerfrei", out[-1] == "0", f"{out[-1]} Fehler")
    else:
        print(f"[--] GTK {ver}-Prüfung übersprungen ({r.stderr.strip().splitlines()[-1:]})")

print("-- Icon-Theme (tools/vyrnix_icons.py check):")
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vyrnix_icons.py"), "check"],
                   capture_output=True, text=True)
for line in r.stdout.splitlines():
    if line.startswith("["):
        print("   " + line)
report("Icon-Theme-Prüfungen", r.returncode == 0)

print("-- LibreOffice-Theme (tools/vyrnix_libreoffice.py check):")
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vyrnix_libreoffice.py"), "check"],
                   capture_output=True, text=True)
for line in r.stdout.splitlines():
    print("   " + line)
report("LibreOffice-Theme-Prüfungen", r.returncode == 0)
print("-- GIMP-Theme (tools/vyrnix_gimp.py check):")
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vyrnix_gimp.py"), "check"],
                   capture_output=True, text=True)
for line in r.stdout.splitlines():
    print("   " + line)
report("GIMP-Theme-Prüfungen", r.returncode == 0)
print("-- Inkscape-Vorlage:")
try:
    import xml.etree.ElementTree as ET
    _r = ET.parse("theme/vyrnix-inkscape-theme/preferences.xml").getroot()
    _boot = _r.find("./group[@id='options']/group[@id='boot']")
    report("Inkscape-Vorlage: XML lesbar, Wurzel <inkscape>, theme=system, showsplash=0",
           _r.tag == "inkscape" and _boot is not None and _boot.get("theme") == "system"
           and _boot.get("showsplash") == "0")
except Exception as e:
    report("Inkscape-Vorlage", False, str(e))

print("-- Webseiten (tools/check_web.py):")
check_web = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_web.py")
if os.path.isfile(check_web):
    r = subprocess.run([sys.executable, check_web], capture_output=True, text=True)
    print(r.stdout.rstrip())
    report("Webseiten: kein Inline-CSS/JS, eine h1, alt-Texte, Links, kein alter Einzeiler", r.returncode == 0)
else:
    # the public repository has no web sites and no check_web.py
    print("   skipped: tools/check_web.py not present (public repository)")

print("\nErgebnis:","alle Pflichtprüfungen bestanden" if not failed else f"{len(failed)} fehlgeschlagen")
sys.exit(1 if failed else 0)
