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
import glob
import re
import shutil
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
                if (f == "LICENSE" or f.endswith((".md", ".jpg", ".png", ".license", ".edj", ".pal", "base.cfg"))
                        or os.path.islink(os.path.join(d, f))):
                    continue
                # computed from the palette (mixed shades): tools/vyrnix_de_style.py check
                if d.startswith("theme/vyrnix-de-style") and not f.endswith((".override", ".sh")):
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
    # colour words as values; as key names (alacritty.toml: "black = ..." names the ANSI slot) they are no colour
    toks += [m.group(1) for m in re.finditer(r"\b(white|black)\b(?!\s*=)", s)]
    for t in toks:
        (found if t in PAL else foreign)[(t, p) if t not in PAL else t] += 1
report("nur Palettenfarben", not foreign,
       f"{sum(found.values())} Farbangaben, {len(found)} Palettenfarben" if not foreign else str(dict(foreign)))
print("       " + " ".join(f"#{k}({PAL[k]}):{v}" for k, v in found.most_common()))

# 2b. Forgejo-Theme (nur im internen Repository vorhanden): nur Palettenfarben, auch mit Alpha
_fj = next(iter(subprocess.run(["git", "ls-files", "*/theme-vyrnix.css"], capture_output=True, text=True).stdout.splitlines()), "")
if os.path.exists(_fj):
    _bad = sorted({h for h in re.findall(r"#([0-9a-fA-F]{3,8})\b", strip_css_comments(open(_fj).read()))
                   if h[:6].lower() not in PAL})
    report("Forgejo-Theme: nur Palettenfarben", not _bad, ", ".join(_bad))

# 2c. Paketquellen: SKIP nur für Signaturdateien, die makepkg mit validpgpkeys prüft (Entscheidung 2026-12-25)
_skip = [p for p in sorted(glob.glob("packaging/*/PKGBUILD"))
         if "'SKIP'" in open(p).read() and "validpgpkeys=(" not in open(p).read()]
report("PKGBUILDs: jede Quelle hat eine Prüfsumme oder Signatur", not _skip, ", ".join(_skip))

# 3. gtk-4.0/gtk.css nur @define-color; im Theme genau eine @import-Zeile des eingebauten
#    GTK4-Themes als erste Anweisung (damit GTK_THEME=vyrnix-gtk-theme vollständig gestylt ist)
GTK4_IMPORT = '@import url("resource:///org/gtk/libgtk/theme/Default/Default-dark.css");'
for p, imp in (("theme/vyrnix-gtk-theme/gtk-4.0/gtk.css", True), ("skel/common/.config/gtk-4.0/gtk.css", False)):
    stmts = [l.strip() for l in strip_css_comments(open(p).read()).splitlines() if l.strip()]
    head_ok = (stmts[:1] == [GTK4_IMPORT]) if imp else True
    rest = stmts[1:] if imp else stmts
    bad = [l for l in rest if not re.match(r"@define-color [a-z_]+ [^;{}]+;$", l)]
    report(f"{p} nur @define-color" + (" (+ genau eine @import-Zeile am Anfang)" if imp else ""),
           head_ok and not bad, str(bad[:3]) if head_ok else "erste Anweisung ist nicht die @import-Zeile")
report("gtk-4.0/gtk.css in Theme (ohne @import-Zeile) und skel identisch",
       open("theme/vyrnix-gtk-theme/gtk-4.0/gtk.css").read().replace(GTK4_IMPORT + "\n", "", 1)
       == open("skel/common/.config/gtk-4.0/gtk.css").read())

# 4. Namen
names = [p for r in ("theme", "skel", "docs", "tools") for d, ds, fs in os.walk(r)
         for p in [os.path.join(d, x) for x in ds + fs]
         if re.search(r"adwaita|gnome", os.path.basename(p), re.I) and not p.startswith(ICONS + os.sep)
         # folders named after the desktop package they belong to
         # and posts about the desktops of these names
         and not p.startswith(("theme/vyrnix-de-style/gnome-flashback", "docs/beitraege/"))]
report("kein Adwaita/GNOME in Datei-/Ordnernamen", not names, str(names))
disp = [f"{p}: {l}" for p in files() for l in open(p).read().splitlines()
        if re.match(r"(Name|ColorScheme)=", l) and re.search(r"adwaita|gnome", l, re.I)]
report("kein Adwaita/GNOME in Anzeigenamen", not disp, str(disp))

# 5. SPDX und Lizenzen
tracked = [p for p in subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True).stdout.split("\0") if p]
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
    for p in ("theme/vyrnix-gtk-theme/index.theme", "skel/common/.config/gtk-3.0/settings.ini",
              "skel/common/.config/gtk-4.0/settings.ini", "theme/vyrnix-kde-theme/color-schemes/Vyrnix.colors",
              "skel/common/.config/kdeglobals", "skel/common/.config/kdenliverc",
              "skel/common/schemas/90_vyrnix-skel-common.gschema.override",
              *glob.glob("theme/vyrnix-de-style/**/*.gschema.override", recursive=True)):
        k = GLib.KeyFile()
        k.load_from_file(p, GLib.KeyFileFlags.NONE)
    report("GKeyFile liest index.theme, settings.ini, Vyrnix.colors, kdeglobals, kdenliverc, gschema.override", True)
except ImportError:
    print("[--] GKeyFile-Prüfung übersprungen (PyGObject fehlt)")
try:
    from PyQt5.QtCore import QSettings
    bad = []
    for p in ("theme/vyrnix-qt-theme/qt5ct/colors/vyrnix.conf", "theme/vyrnix-qt-theme/qt6ct/colors/vyrnix.conf",
              "skel/common/.config/qt5ct/qt5ct.conf", "skel/common/.config/qt6ct/qt6ct.conf",
              "skel/common/.config/falkTX/Carla2.conf"):
        s = QSettings(p, QSettings.IniFormat)
        if any("SPDX" in k for k in s.allKeys()) or s.status() != QSettings.NoError:
            bad.append(p)
    n5 = len(QSettings("theme/vyrnix-qt-theme/qt5ct/colors/vyrnix.conf", QSettings.IniFormat).value("ColorScheme/active_colors"))
    n6 = len(QSettings("theme/vyrnix-qt-theme/qt6ct/colors/vyrnix.conf", QSettings.IniFormat).value("ColorScheme/active_colors"))
    _carla = QSettings("skel/common/.config/falkTX/Carla2.conf", QSettings.IniFormat)
    if _carla.allKeys() != ["Main/UseProTheme"] or _carla.value("Main/UseProTheme") != "false":
        bad.append("skel/common/.config/falkTX/Carla2.conf")
    report("QSettings liest Qt-Paletten und qt5ct/qt6ct.conf, Carla2.conf", not bad and n5 == 21 and n6 == 22,
           f"Rollen qt5={n5}, qt6={n6}" + (f", Probleme: {bad}" if bad else ""))
except ImportError:
    print("[--] QSettings-Prüfung übersprungen (PyQt5 fehlt)")
for ver, css in (("3.0", ["theme/vyrnix-gtk-theme/gtk-3.0/gtk.css", "skel/common/.config/waybar/style.css"]),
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
print("-- Code-OSS-Theme:")
r = subprocess.run([sys.executable, "tools/vyrnix_code.py", "check"], capture_output=True, text=True)
for line in r.stdout.splitlines():
    print("   " + line)
report("Code-OSS-Theme aus palette.py erzeugt und aktuell", r.returncode == 0)
report("Code-OSS-Vorlage wählt Vyrnix",
       __import__("json").load(open("skel/common/.config/Code - OSS/User/settings.json")) == {"workbench.colorTheme": "Vyrnix"})
print("-- Vim-Farbschema:")
_vim = subprocess.run(["vim", "-N", "-u", "NONE", "-i", "NONE", "-es",
                       "--cmd", "set rtp^=theme/vyrnix-vim-theme",
                       "-c", "colorscheme vyrnix", "-c", "if g:colors_name !=# 'vyrnix' | cquit | endif",
                       "-c", "qa!"], capture_output=True, text=True) if __import__("shutil").which("vim") else None
report("Vim-Farbschema lädt ohne Fehler", _vim is None or (_vim.returncode == 0 and not _vim.stderr.strip()),
       "vim nicht installiert" if _vim is None else _vim.stderr.strip()[:200])
print("-- mpv-Farben:")
# option names from mpv's manual (mpv 0.42): osc, console, context_menu
MPV_KEYS = {
    "osc": {"background_color", "timecode_color", "title_color", "time_pos_color",
            "time_pos_outline_color", "buttons_color", "top_buttons_color",
            "small_buttonsL_color", "small_buttonsR_color", "held_element_color"},
    "console": {"menu_outline_color", "focused_color", "focused_back_color", "match_color"},
    "context_menu": {"menu_outline_color", "focused_color", "focused_back_color", "disabled_color"},
}
for _n, _keys in MPV_KEYS.items():
    _l = [l for l in open(f"theme/vyrnix-mpv-theme/script-opts/{_n}.conf").read().splitlines()
          if l and not l.startswith("#")]
    _kv = [re.fullmatch(r"([A-Za-z_]+)=(#[0-9a-f]{6})", l) for l in _l]
    report(f"mpv {_n}.conf: nur bekannte Farboptionen mit #rrggbb",
           all(_kv) and {m.group(1) for m in _kv} <= _keys, str(_l))
print("-- fastfetch:")
r = subprocess.run([sys.executable, "tools/vyrnix_fastfetch.py", "check"], capture_output=True, text=True)
for line in r.stdout.splitlines():
    print("   " + line)
report("fastfetch-Logo aus der Logo-Geometrie erzeugt und aktuell", r.returncode == 0)
_ff = __import__("json").loads(re.sub(r"^\s*//.*$", "", open("theme/vyrnix-fastfetch/config.jsonc").read(), flags=re.M))
_cols = list(_ff["logo"]["color"].values()) + list(_ff["display"]["color"].values())
_rgb = ["%02x%02x%02x" % tuple(map(int, m.groups())) for c in _cols
        for m in [re.search(r"38;2;(\d+);(\d+);(\d+)$", c)] if m]
report("fastfetch-Konfiguration: Logo-Datei, Palettenfarben, Modulliste",
       _ff["logo"]["source"] == "/usr/share/vyrnix-fastfetch/vyrnixos.txt"
       and len(_rgb) == len(_cols) and all(c in PAL for c in _rgb) and "os" in _ff.get("modules", []),
       str(_rgb))
print("-- Inkscape-Vorlage:")
try:
    import xml.etree.ElementTree as ET
    _r = ET.parse("skel/common/.config/inkscape/preferences.xml").getroot()
    _boot = _r.find("./group[@id='options']/group[@id='boot']")
    report("Inkscape-Vorlage: XML lesbar, Wurzel <inkscape>, theme=system, showsplash=0",
           _r.tag == "inkscape" and _boot is not None and _boot.get("theme") == "system"
           and _boot.get("showsplash") == "0")
except Exception as e:
    report("Inkscape-Vorlage", False, str(e))
print("-- btop-Theme:")
# colour keys of btop's built-in default theme (src/btop_theme.cpp, Default_theme, btop 1.4.8)
BTOP_KEYS = set("""main_bg main_fg title hi_fg selected_bg selected_fg inactive_fg graph_text meter_bg
proc_misc cpu_box mem_box net_box proc_box div_line temp_start temp_mid temp_end cpu_start cpu_mid
cpu_end free_start free_mid free_end cached_start cached_mid cached_end available_start available_mid
available_end used_start used_mid used_end download_start download_mid download_end upload_start
upload_mid upload_end process_start process_mid process_end proc_pause_bg proc_follow_bg
proc_banner_bg proc_banner_fg followed_bg followed_fg""".split())
_k = re.findall(r'^theme\[(\w+)\]="(#[0-9a-f]{6}|)"$', open("theme/vyrnix-btop-theme/vyrnix.theme").read(), re.M)
_bad = [l for l in open("theme/vyrnix-btop-theme/vyrnix.theme").read().splitlines()
        if l and not l.startswith("#") and not re.match(r'^theme\[\w+\]="(#[0-9a-f]{6}|)"$', l)]
report("btop-Theme: genau btops Farbschlüssel, Werte #rrggbb oder leer",
       {k for k, _ in _k} == BTOP_KEYS and len(_k) == len(BTOP_KEYS) and not _bad,
       f"fehlt {sorted(BTOP_KEYS - {k for k, _ in _k})}, fremd {sorted({k for k, _ in _k} - BTOP_KEYS)}, {_bad[:2]}"
       if not ({k for k, _ in _k} == BTOP_KEYS and not _bad) else "")
report("btop-Vorlage wählt vyrnix",
       re.search(r'^color_theme = "vyrnix"$', open("skel/common/.config/btop/btop.conf").read(), re.M) is not None)
print("-- darktable-Theme:")
_css = strip_css_comments(open("theme/vyrnix-darktable-theme/vyrnix.css").read())
_lines = [l.strip() for l in _css.splitlines() if l.strip()]
_ok = (_lines[:2] == ['@import url("darktable.css");', '@import url("chunk-fonts.css");']
       and all(re.fullmatch(r"@define-color [a-z_]+ #[0-9a-f]{6};", l) for l in _lines[2:]))
# the surround of photos stays darktable's neutral grey
_keep = re.search(r"@define-color (darkroom|lighttable|thumbnail|filmstrip|timeline|print|graph_(red|green|blue))", _css)
report("darktable-Theme: nur @import von darktable.css/chunk-fonts.css und @define-color #rrggbb", _ok)
report("darktable-Theme: Umgebung der Fotos und RGB-Farben unverändert", _keep is None,
       _keep.group(0) if _keep else "")
if os.path.exists("/usr/share/darktable/themes/darktable.css"):
    _base = open("/usr/share/darktable/themes/darktable.css").read()
    _unk = [n for n in re.findall(r"@define-color ([a-z_]+) ", _css) if f"@define-color {n} " not in _base]
    report("darktable-Theme: alle Farbnamen gibt es in darktable.css", not _unk, ", ".join(_unk))
report("darktable-Vorlage wählt vyrnix",
       open("skel/common/.config/darktable/darktablerc-common").read() == "ui_last/theme=vyrnix\n")
print("-- RawTherapee-Theme:")
_css = strip_css_comments(open("theme/vyrnix-rawtherapee-theme/Vyrnix.css").read())
_lines = [l.strip() for l in _css.splitlines() if l.strip()]
report("RawTherapee-Theme: nur @import von TooWaBlue.css und @define-color #rrggbb",
       _lines[:1] == ['@import "TooWaBlue.css";']
       and all(re.fullmatch(r"@define-color [A-Za-z0-9-]+ #[0-9a-f]{6};", l) for l in _lines[1:]))
report("RawTherapee-Theme: Bildhintergrund (bg-image) unverändert", "bg-image" not in _css)
if os.path.exists("/usr/share/rawtherapee/themes/TooWaBlue.css"):
    _base = open("/usr/share/rawtherapee/themes/TooWaBlue.css").read()
    _unk = [n for n in re.findall(r"@define-color ([A-Za-z0-9-]+) ", _css) if f"@define-color {n} " not in _base]
    report("RawTherapee-Theme: alle Farbnamen gibt es in TooWaBlue.css", not _unk, ", ".join(_unk))
_opt = [l for l in open("skel/common/.config/RawTherapee/options").read().splitlines() if l and not l.startswith("#")]
report("RawTherapee-Vorlage: Theme=Vyrnix, FrameColor=3 (mittleres Grau)",
       _opt == ["[General]", "Theme=Vyrnix", "[GUI]", "FrameColor=3"], str(_opt))
print("-- OBS-Theme:")
_ovt = strip_css_comments(open("theme/vyrnix-obs-theme/Yami_Vyrnix.ovt").read())
_vars = re.findall(r"^\s*(--[a-zA-Z0-9_]+):\s*(\S+);", _ovt, re.M)
_meta_ok = ("extends: 'com.obsproject.Yami';" in _ovt and "id: 'org.vyrnixos.Yami.Vyrnix';" in _ovt)
report("OBS-Theme: Variante von Yami, nur Variablen mit #rrggbb",
       _meta_ok and _vars and all(re.fullmatch(r"#[0-9a-f]{6}", v) for _, v in _vars)
       and not re.search(r"^[^@\s{}][^{}]*\{", _ovt, re.M))
report("OBS-Theme: Statusfarben (red, yellow, green) unverändert",
       not any(re.match(r"--(red|yellow|green)\d", k) for k, _ in _vars))
if os.path.exists("/usr/share/obs/obs-studio/themes/Yami.obt"):
    _base = open("/usr/share/obs/obs-studio/themes/Yami.obt").read()
    _unk = [k for k, _ in _vars if f"{k}:" not in _base]
    report("OBS-Theme: alle Variablen gibt es in Yami.obt", not _unk, ", ".join(_unk))
report("OBS-Vorlage wählt die Vyrnix-Variante",
       open("skel/common/.config/obs-studio/user.ini").read() == "[Appearance]\nTheme=org.vyrnixos.Yami.Vyrnix\n")

print("-- Fenstermanager-Vorlagen (labwc, i3, Openbox):")
import json as _json
import shutil as _shutil
import xml.etree.ElementTree as _ET
_bad = []
for _f in ("skel/labwc/.config/labwc/rc.xml", "skel/labwc/.config/labwc/menu.xml",
           "skel/openbox/.config/openbox/rc.xml", "skel/openbox/.config/openbox/menu.xml"):
    try:
        _t = _ET.parse(_f)
    except _ET.ParseError as e:
        _bad.append(f"{_f}: {e}")
        continue
    if _f.endswith("rc.xml"):
        _n = [e.text for e in _t.iter() if e.tag.split("}")[-1] == "name" and e.text == "vyrnix-openbox-theme"]
        if not _n:
            _bad.append(f"{_f}: Theme vyrnix-openbox-theme nicht gesetzt")
if not os.path.isfile("theme/vyrnix-openbox-theme/openbox-3/themerc"):
    _bad.append("themerc fehlt")
report("labwc/Openbox: rc.xml und menu.xml gültig, Theme vyrnix-openbox-theme", not _bad, str(_bad))

# labwc-Leiste: dieselben Moduleinstellungen wie die Sway-Leiste (ohne geräteabhängige Pfade)
_strip = lambda p: _json.loads(re.sub(r"^\s*//.*$", "", open(p).read(), flags=re.M))
_sw, _lw = _strip("skel/sway/.config/waybar/config.jsonc"), _strip("skel/labwc/.config/waybar/labwc.jsonc")
_hw = {"temperature": ("hwmon-path-abs", "input-filename"), "backlight": ("device",)}
_diff = []
for _m in _sw["modules-right"] + _sw["modules-center"]:
    _a = {k: v for k, v in _sw[_m].items() if k not in _hw.get(_m, ())}
    if _lw.get(_m) != _a:
        _diff.append(_m)
# keine Pfade oder Gerätenamen eines einzelnen Rechners, in keiner der beiden Leisten
_diff += [f"{_n}/{_m}: {_k}" for _n, _c in (("sway", _sw), ("labwc", _lw)) for _m, _v in _c.items()
          if isinstance(_v, dict) for _k in ("hwmon-path", "hwmon-path-abs", "device") if _k in _v]
report("Waybar (Sway, labwc): gleiche Module, keine geräteabhängigen Pfade",
       not _diff and _lw["modules-right"] == _sw["modules-right"], str(_diff))

# i3: keine Mod1-Reste, Syntax mit i3 -C, wenn i3 installiert ist
_i3 = open("skel/i3/.config/i3/config").read()
_ok = "Mod1" not in _i3 and "set $mod Mod4" in _i3 and "exec i3-config-wizard" not in _i3
_det = ""
if _shutil.which("i3"):
    _r = subprocess.run(["i3", "-C", "-c", "skel/i3/.config/i3/config"], capture_output=True, text=True)
    _ok = _ok and _r.returncode == 0
    _det = (_r.stdout + _r.stderr).strip()[:200]
else:
    _det = "i3 nicht installiert: nur Textprüfung"
report("i3-Konfiguration: Super als Modifier, kein Assistent, i3 -C", _ok, _det)

# Skripte der Sitzungen und Leisten: shellcheck ohne Warnungen
_sh = (glob.glob("desktop/bin/*") + glob.glob("desktop/session/autostart/*/*.sh")
       + glob.glob("skel/*/.config/*/autostart/*.sh") + glob.glob("skel/common/.config/waybar/scripts/*.sh")
       + ["skel/bin/vyrnix-skel-update",
          "skel/tests/test-skel-update.sh", "skel/tests/test-panel-scripts.sh", "desktop/tests/run-tests.sh"])
if _shutil.which("shellcheck"):
    _r = subprocess.run(["shellcheck", "-S", "warning", *sorted(_sh)], capture_output=True, text=True)
    # profile.d has no shebang: /etc/profile reads it with sh
    _r2 = subprocess.run(["shellcheck", "-S", "warning", "-s", "sh", "skel/common/profile.d/vyrnix-session.sh"],
                         capture_output=True, text=True)
    report("Sitzungs-, Leisten- und Skel-Skripte: shellcheck ohne Warnungen",
           _r.returncode == 0 and _r2.returncode == 0, (_r.stdout + _r2.stdout)[:300])
for _t, _n in (("skel/tests/test-panel-scripts.sh", "Leisten-Skripte: Tests mit nachgebauten /sys-Bäumen"),
               ("skel/tests/test-skel-update.sh", "vyrnix-skel-update: Sicherung, --dry-run, Rückweg")):
    _r = subprocess.run([_t], capture_output=True, text=True)
    report(_n, _r.returncode == 0, (_r.stdout.strip().splitlines() or [""])[-1])
# Tasten, Farben, environment/ und autostart/ passen zu desktop/keys.toml, palette.py, desktop/session/
_r = subprocess.run([sys.executable, "tools/vyrnix_desktop.py", "check"], capture_output=True, text=True)
report("Fenstermanager: erzeugte Tasten, Farben und Sitzungsdateien aktuell (tools/vyrnix_desktop.py check)",
       _r.returncode == 0, (_r.stdout + _r.stderr).strip()[:300])

# backup=() von vyrnix-skel deckt genau die Vorlagen ab
_pb = open("packaging/vyrnix-skel/PKGBUILD").read()
_bk = set(re.findall(r"'(etc/[^']+)'", re.search(r"^backup=\((.*?)\)", _pb, re.S | re.M).group(1)))
_fs = {"etc/skel/" + os.path.relpath(os.path.join(r, f), f"skel/{_d}")
       for _d in ("common", "sway", "labwc", "i3", "openbox")
       for r, _, fs in os.walk(f"skel/{_d}/.config") for f in fs}
_fs.add("etc/profile.d/vyrnix-session.sh")
report("vyrnix-skel: backup=() = alle Vorlagen", _bk == _fs,
       f"fehlt {sorted(_fs - _bk)}, zu viel {sorted(_bk - _fs)}" if _bk != _fs else "")
print("-- Meta-Pakete (vyrnix-meta, vyrnix-desktop-common):")
_sl = subprocess.run(["pacman", "-Sl"], capture_output=True, text=True, env={"LC_ALL": "C", "PATH": "/usr/bin"}).stdout
_known = {l.split()[1] for l in _sl.splitlines() if len(l.split()) > 1}
for _pb in sorted(__import__("pathlib").Path("packaging").glob("*/PKGBUILD")):
    _m = re.search(r"^pkgname=\(([^)]*)\)", _pb.read_text(), re.M) or re.search(r"^pkgname=(\S+)", _pb.read_text(), re.M)
    if _m:
        _known |= {_n.strip("'\"") for _n in _m.group(1).split()}
for _base in ("vyrnix-meta", "vyrnix-desktops"):
    _txt = open(f"packaging/{_base}/PKGBUILD").read()
    _funcs = re.findall(r"^package_([\w-]+)\(\) \{\n(.*?)^\}", _txt, re.S | re.M)
    _names = re.search(r"^pkgname=\(([^)]*)\)", _txt, re.M).group(1).split()
    _bad = []
    for _n, _body in _funcs:
        _d = re.search(r"depends=\((.*?)\)\n", re.sub(r"#.*", "", _body), re.S)
        _deps = re.findall(r"'([^']+)'", _d.group(1)) if _d else []
        _bad += [f"{_n}: {x}" for x in _deps if x not in _known]
        _bad += [f"{_n}: keine depends"] if not _deps else []
        _bad += [f"{_n}: ohne _license"] if "_license" not in _body else []
    _bad += [f"package_{x}() fehlt" for x in _names if x not in dict(_funcs)]
    report(f"{_base}: {len(_funcs)} Meta-Pakete, jede Abhängigkeit in den Repos oder bei uns, Lizenzdatei", not _bad, str(_bad))
# vyrnix-desktops: desktops.tsv (for the installer) names the same packages, and the packages follow the rules
# of work order 2026-12-16-desktop-meta-pakete (login manager, language packs, provider order)
_dt = re.sub(r"#.*", "", open("packaging/vyrnix-desktops/PKGBUILD").read())
_dd = {n: re.findall(r"'([^']+)'", re.search(r"depends=\((.*?)\)\n", b, re.S).group(1))
       for n, b in re.findall(r"^package_([\w-]+)\(\) \{\n(.*?)^\}", _dt, re.S | re.M)}
_rows = [l.split("\t") for l in open("packaging/vyrnix-desktops/desktops.tsv").read().splitlines() if l and l[0] != "#"]
_bad = [f"Spalten: {r}" for r in _rows if len(r) != 6]
_rows = [r for r in _rows if len(r) == 6]
_bad += [f"nur in einer Datei: {x}" for x in sorted((set(_dd) - {"vyrnix-de-style"}) ^ {r[0] for r in _rows})]
# every desktop environment comes in the Vyrnix look (decision 2026-12-29)
_bad += [f"{n}: ohne vyrnix-de-style" for n, d in _dd.items()
         if n.startswith("vyrnix-de-") and n != "vyrnix-de-style" and "vyrnix-de-style" not in d]
_dm = {"vyrnix-greeter": "vyrnix-greeter", "gdm": "gdm", "plasmalogin": "plasma-login-manager"}
for _n, _title, _kind, _disp, _login, _sess in _rows:
    _d = _dd.get(_n, [])
    _bad += [f"{_n}: {x} doppelt" for x in sorted({x for x in _d if _d.count(x) > 1})]
    _bad += [f"{_n}: Art {_kind}"] if not _n.startswith(f"vyrnix-{_kind}-") else []
    _dirs = {x.split("/")[0] for x in _sess.split(",")}
    _want = {"x11": {"xsessions"}, "wayland": {"wayland-sessions"}, "both": {"xsessions", "wayland-sessions"}}
    _bad += [f"{_n}: Anzeige {_disp} passt nicht zu {_sess}"] if _want.get(_disp) != _dirs else []
    # first, because pipewire-jack in it must win over jack2
    _bad += [f"{_n}: vyrnix-desktop-base steht nicht zuerst"] if _d[:1] != ["vyrnix-desktop-base"] else []
    if _kind == "wm":       # login screen and language packs come with the desktop base
        _bad += [f"{_n}: ohne vyrnix-desktop-common"] if "vyrnix-desktop-common" not in _d else []
    else:
        _have = [x for x in _dm.values() if x in _d]
        _bad += [f"{_n}: Login-Manager {_have} statt {_login}"] if _have != [_dm.get(_login)] else []
        _bad += [f"{_n}: X11 ohne xorg-server und xorg-xinit"] if _disp != "wayland" and not {"xorg-server", "xorg-xinit"} <= set(_d) else []
    _bad += [f"{_n}: {x} gehört nicht hinein" for x in ("power-profiles-daemon", "packagekit", "sddm", "lightdm", "lxdm", "ddm") if x in _d]
report(f"vyrnix-desktops: desktops.tsv und PKGBUILD stimmen überein ({len(_rows)} Pakete)", not _bad, str(_bad[:8]))
_r = subprocess.run([sys.executable, "tools/vyrnix_de_style.py", "check"], capture_output=True, text=True)
report("vyrnix-de-style: Fensterrahmen und Palette aktuell (tools/vyrnix_de_style.py check)", _r.returncode == 0, _r.stdout.strip())
# what vyrnix-base pulls is not repeated in vyrnix-system and vyrnix-cli (work order part D)
_bt = re.sub(r"#.*", "", open("packaging/vyrnix-base/PKGBUILD").read())
_bdeps = set(re.findall(r"'([^']+)'", re.search(r"^depends=\((.*?)\)\n", _bt, re.S | re.M).group(1)))
_mt = open("packaging/vyrnix-meta/PKGBUILD").read()
_dup = []
for _n, _body in re.findall(r"^package_([\w-]+)\(\) \{\n(.*?)^\}", _mt, re.S | re.M):
    _d = re.search(r"depends=\((.*?)\)\n", re.sub(r"#.*", "", _body), re.S)
    _deps = re.findall(r"'([^']+)'", _d.group(1)) if _d else []
    _dup += [f"{_n}: {x} doppelt" for x in sorted({x for x in _deps if _deps.count(x) > 1})]
    if _n in ("vyrnix-system", "vyrnix-cli"):
        _dup += [f"{_n}: {x} schon in vyrnix-base" for x in sorted(set(_deps) & _bdeps)]
report("vyrnix-meta: nichts doppelt, vyrnix-system/-cli ohne Pakete aus vyrnix-base", not _dup, str(_dup))
# ONNX Runtime builds conflict with each other: only vyrnix-hwdetect picks one (decision 2026-12-11)
_onnx = []
for _pb in ("vyrnix-meta", "vyrnix-desktops", "vyrnix-module-amd", "vyrnix-module-intel", "vyrnix-module-nvidia",
            "vyrnix-base", "vyrnix-desktop-common", "vyrnix-desktop-base"):
    _t = re.sub(r"#.*", "", open(f"packaging/{_pb}/PKGBUILD").read())
    _onnx += [f"{_pb}: {x}" for x in re.findall(r"'(onnxruntime[^']*)'", _t)]
report("ONNX Runtime in keinem Meta-Paket und keinem Modul (wählt vyrnix-hwdetect)", not _onnx, str(_onnx))
# vyrnix-desktop-common, vyrnix-desktop-base: jede Abhängigkeit in den Repos oder bei uns; Tests der eigenen Werkzeuge
for _pb in ("vyrnix-desktop-common", "vyrnix-desktop-base"):
    _txt = open(f"packaging/{_pb}/PKGBUILD").read()
    _txt = re.sub(r"#.*", "", _txt)   # comments first: they may hold ")" at a line end
    _deps = re.findall(r"'([^']+)'", re.search(r"^depends=\((.*?)\)\n", _txt, re.S | re.M).group(1))
    _bad = [x for x in _deps if x not in _known] + [x for x in _deps if _deps.count(x) > 1]
    _bad += ["pipewire-jack nicht an erster Stelle (sonst wählt pacman jack2)"] if _deps[0] != "pipewire-jack" else []
    report(f"{_pb}: {len(_deps)} Abhängigkeiten, jede in den Repos oder bei uns, keine doppelt, pipewire-jack zuerst",
           not _bad, str(sorted(set(_bad))))
for _n, _t in (("vyrnix-desktop-base: Tests (vyrnix-login)", "packaging/vyrnix-desktop-base/run-tests.sh"),
               ("vyrnix-greeter: Tests (Sitzungsliste, erste Konfiguration)", "greeter/tests/run-tests.sh")):
    _r = subprocess.run([_t], capture_output=True, text=True)
    report(_n, _r.returncode == 0, (_r.stdout.strip().splitlines() or [""])[-1])
# local source files next to the PKGBUILD: checksums up to date
_bad = []
for _pb in ("vyrnix-desktop-base", "vyrnix-desktops"):
    _txt = open(f"packaging/{_pb}/PKGBUILD").read()
    _f, _h = (re.findall(r"'([^']+)'", re.search(rf"^{k}=\((.*?)\)", _txt, re.S | re.M).group(1)) for k in ("source", "sha256sums"))
    # sources in double quotes (git tag) are checked by makepkg, their sum comes first
    _h = _h[len(_h) - len(_f):]
    _bad += [f"{_pb}/{x}" for x, y in zip(_f, _h, strict=True)
             if __import__("hashlib").sha256(open(f"packaging/{_pb}/{x}", "rb").read()).hexdigest() != y]
report("vyrnix-desktop-base, vyrnix-desktops: Prüfsummen der eigenen Dateien stimmen", not _bad, str(_bad))
# vyrnix-settings: the same kernel options for unified kernel images and GRUB; grub-mkconfig keeps Arch's options
_uki = [x for x in open("settings/50-vyrnix-settings.cmdline").read().splitlines() if x and not x.startswith("#")]
_g = subprocess.run(["sh", "-c", 'GRUB_CMDLINE_LINUX_DEFAULT="loglevel=3 quiet"; . ./settings/50-vyrnix-settings.grub; echo "$GRUB_CMDLINE_LINUX_DEFAULT"'],
                    capture_output=True, text=True).stdout.strip()
report("vyrnix-settings: Kernel-Optionen für GRUB wie für UKIs, Archs Optionen bleiben", _g == "loglevel=3 quiet " + " ".join(_uki), _g)
_r = subprocess.run(["settings/tests/run-tests.sh"], capture_output=True, text=True)
report("vyrnix-settings: Tests (Dienste für USB-Audio und Scarlett)", _r.returncode == 0,
       (_r.stdout.strip().splitlines() or [""])[-1])
_r = subprocess.run(["desktop/tests/run-tests.sh"], capture_output=True, text=True)
report("vyrnix-desktop-common: Tests (Tastatur, Sitzungsliste, Autostart)", _r.returncode == 0,
       (_r.stdout.strip().splitlines() or [""])[-1])
# package explanations: exactly the headings the web builder needs (tools/build-web.py, PKG_HEADINGS)
_ph = {"en": ["In one sentence", "What it does", "Who needs it", "What changes on your system", "Upstream and license"],
       "de": ["In einem Satz", "Was es macht", "Wer es braucht", "Was sich auf dem System ändert", "Herkunft und Lizenz"]}
_badh = []
for _f in sorted(glob.glob("docs/pakete/*.md")):
    _lang = _f.rsplit(".", 2)[-2]
    if _f.endswith((".de.md", ".en.md")) and not _f.split("/")[-1].startswith("index."):
        _h = re.findall(r"^## (.+)$", open(_f).read(), re.M)
        if _h != _ph[_lang]:
            _badh.append(f"{_f}: {_h}")
report("Paketerklärungen: Pflicht-Überschriften wie im Web-Builder", not _badh, str(_badh)[:300])
print("-- Firefox- und Thunderbird-Theme (tools/vyrnix_mozilla.py check):")
_r = subprocess.run([sys.executable, "tools/vyrnix_mozilla.py", "check"], capture_output=True, text=True)
report("Mozilla-Themes aus palette.py erzeugt und aktuell", _r.returncode == 0, _r.stdout.strip()[:300])
print("-- Hardware-Erkennung (hwdetect/):")
if os.path.isdir("hwdetect"):
    r = subprocess.run(["hwdetect/tests/run-tests.sh"], capture_output=True, text=True)
    report("vyrnix-hwdetect: Tests mit nachgebauten Rechnern", r.returncode == 0,
           (r.stdout.strip().splitlines() or [""])[-1])
    if shutil.which("shellcheck"):
        r = subprocess.run(["shellcheck", "-S", "warning", "hwdetect/vyrnix-hwdetect", "hwdetect/tests/run-tests.sh"],
                           capture_output=True, text=True)
        report("vyrnix-hwdetect: shellcheck ohne Warnungen", r.returncode == 0, r.stdout.strip()[:300])
print("-- Sprachpakete (langpacks/):")
if os.path.isdir("langpacks"):
    r = subprocess.run(["langpacks/tests/run-tests.sh"], capture_output=True, text=True)
    report("vyrnix-langpacks: Tests mit nachgebauten Systemen", r.returncode == 0,
           (r.stdout.strip().splitlines() or [""])[-1])
    if shutil.which("shellcheck"):
        r = subprocess.run(["shellcheck", "-S", "warning", "langpacks/vyrnix-langpacks", "langpacks/tests/run-tests.sh"],
                           capture_output=True, text=True)
        report("vyrnix-langpacks: shellcheck ohne Warnungen", r.returncode == 0, r.stdout.strip()[:300])
print("-- ISO, Installer, Start (iso/, installer/, boot/, welcome/):")
if os.path.isdir("installer"):
    _pal = {v.lower() for v in P.values()}
    _bad = {}
    for _f in subprocess.run(["git", "ls-files", "iso", "installer", "boot", "welcome", "packaging/vyrnix-boot"],
                             capture_output=True, text=True).stdout.split():
        if _f.endswith((".png", ".jpg", ".license")):
            continue
        _t = open(_f, encoding="utf-8").read()
        # syslinux writes #aarrggbb
        _c = {"#" + c[-6:].lower() for c in re.findall(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6})\b", _t) if not c.startswith("00")}
        if _c - _pal:
            _bad[_f] = sorted(_c - _pal)
    report("ISO und Installer: nur Palettenfarben", not _bad, str(_bad))
    _meta = re.search(r"^pkgname=\((.*?)\)", open("packaging/vyrnix-meta/PKGBUILD").read(), re.S | re.M)[1].split()
    for _f in ("installer/software.tsv.in", "installer/software.tsv"):
        _ids = [x.split("\t")[0] for x in open(_f, encoding="utf-8") if x.strip() and not x.startswith("#")]
        report(f"{_f}: genau die Zweck-Pakete aus vyrnix-meta", sorted(_ids) == sorted(_meta),
               str(set(_ids) ^ set(_meta)))
    _opt = re.search(r"\bthreadirqs[^\"]*", open("settings/50-vyrnix-settings.grub").read().split("GRUB_CMDLINE")[-1])[0].split()
    _entries = [f"iso/efiboot/loader/entries/{x}" for x in os.listdir("iso/efiboot/loader/entries") if "live" in x]
    _miss = [f for f in _entries if not set(_opt) <= set(open(f).read().split())]
    _miss += ["iso/syslinux/syslinux.cfg"] if any(not set(_opt) <= set(x.split()) for x in open("iso/syslinux/syslinux.cfg")
                                                  if x.startswith("APPEND")) else []
    report("ISO: Kernel-Optionen wie vyrnix-settings in jedem Eintrag", not _miss, str(_miss))
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "-q", "tests/test_installer.py"], cwd="installer",
                       capture_output=True, text=True)
    report("Installer: Tests der eigenen Schritte", r.returncode == 0, (r.stderr.strip().splitlines() or [""])[-1])
    if shutil.which("shellcheck"):
        _sh = [x for x in ("tools/build-iso.sh", "installer/update-sizes.sh", "boot/vyrnix-secureboot", "boot/vyrnix-rollback",
                           "boot/01_vyrnix_boot_check", "packaging/vyrnix-live/vyrnix-install",
                           "packaging/vyrnix-live/vyrnix-live-setup", "packaging/vyrnix-live/vyrnix-live-keyboard")
               if os.path.exists(x)]
        r = subprocess.run(["shellcheck", "-S", "warning", *_sh], capture_output=True, text=True)
        report("ISO und Installer: shellcheck ohne Warnungen", r.returncode == 0, r.stdout.strip()[:300])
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
