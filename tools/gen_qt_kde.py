#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Erzeugt die Vyrnix-Farbschemata für qt5ct, qt6ct und KDE neu.

Schlüssel und Reihenfolge stammen aus der Qt-Dokumentation (QPalette::ColorRole)
bzw. dem dokumentierten KDE-Farbschema-Format (KColorScheme). Alle Farbwerte
stammen ausschließlich aus der VyrnixOS-Palette (palette.py).

Aufruf (im Repo-Root): python3 tools/gen_qt_kde.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palette import P  # noqa: E402

# REUSE-IgnoreStart  (Kopfzeilen für die erzeugten Dateien, nicht die Lizenz dieses Skripts)
HEADER = [
    "SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>",
    "SPDX-License-Identifier: MIT",
]
# REUSE-IgnoreEnd

# Text auf der Auswahlfläche (inkl. Statusfarben) = fg0 (Entscheidung 3)
SELECTION_TEXT_ALL_FG0 = True

# --- Qt: QPalette::ColorRole 0..21 -----------------------------------------
QT_ROLES = ["WindowText", "Button", "Light", "Midlight", "Dark", "Mid", "Text",
            "BrightText", "ButtonText", "Base", "Window", "Shadow", "Highlight",
            "HighlightedText", "Link", "LinkVisited", "AlternateBase", "NoRole",
            "ToolTipBase", "ToolTipText", "PlaceholderText", "Accent"]
# (Rolle, aktiv/inaktiv, deaktiviert, Alpha)
QT_MAP = {
    "WindowText": ("fg1", "gray"), "Button": ("bg1", "bg0"), "Light": ("bg3", "bg3"),
    "Midlight": ("bg2", "bg2"), "Dark": ("bg0_h", "bg0_h"), "Mid": ("bg0_s", "bg0_s"),
    "Text": ("fg1", "gray"), "BrightText": ("fg0", "fg0"), "ButtonText": ("fg1", "gray"),
    "Base": ("bg0_h", "bg0_h"), "Window": ("bg0", "bg0"), "Shadow": ("bg0_h", "bg0_h"),
    "Highlight": ("red", "red"), "HighlightedText": ("fg0", "fg0"), "Link": ("red_l", "red_l"),
    "LinkVisited": ("purple_l", "purple_l"), "AlternateBase": ("bg0_h", "bg0_h"),
    "NoRole": ("bg0_h", "bg0_h"), "ToolTipBase": ("bg0_h", "bg0_h"), "ToolTipText": ("fg1", "fg1"),
    "PlaceholderText": ("gray", "gray"), "Accent": ("red", "gray"),
}
QT_ALPHA = {"Shadow": "19", "ToolTipBase": "b2"}


def qt_conf(n_roles):
    def row(idx):
        return ", ".join("#" + QT_ALPHA.get(r, "ff") + P[QT_MAP[r][idx]][1:] for r in QT_ROLES[:n_roles])
    # QSettings: Kommentare mit ';' ('#' führt zu QSettings::FormatError)
    lines = ["; " + h for h in HEADER] + [
        "; Vyrnix (Dark) – Farbschema für qt%sct. Reihenfolge: QPalette::ColorRole 0..%d." % (
            "5" if n_roles == 21 else "6", n_roles - 1),
        "", "[ColorScheme]",
        "active_colors=" + row(0), "disabled_colors=" + row(1), "inactive_colors=" + row(0)]
    return "\n".join(lines) + "\n"


# --- KDE: KColorScheme ------------------------------------------------------
def rgb(role):
    h = P[role]
    return "%d,%d,%d" % (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


KDE_FG = [("ForegroundNormal", "fg1"), ("ForegroundInactive", "fg4"), ("ForegroundActive", "red_l"),
          ("ForegroundLink", "red_l"), ("ForegroundVisited", "purple_l"),
          ("ForegroundNegative", "red_l"), ("ForegroundNeutral", "yellow_l"),
          ("ForegroundPositive", "green_l"), ("DecorationFocus", "red_l"), ("DecorationHover", "red_l")]
KDE_BG = [("Window", "bg0", "bg0_h"), ("View", "bg0_h", "bg0"), ("Button", "bg1", "bg2"),
          ("Selection", "red", "red"), ("Tooltip", "bg0_h", "bg0"),
          ("Complementary", "bg0_s", "bg1"), ("Header", "bg0_s", "bg0")]


def kde_colors_body():
    out = []
    # Effekte: Funktionsparameter (keine Farbwerte); Farbe der Disabled-Wirkung aus der Palette
    out += ["[ColorEffects:Disabled]", "Color=" + rgb("bg1"), "ColorAmount=0", "ColorEffect=0",
            "ContrastAmount=0.65", "ContrastEffect=1", "IntensityAmount=0.1", "IntensityEffect=2", "",
            "[ColorEffects:Inactive]", "ChangeSelectionColor=false", "Enable=false", ""]
    for sect, bgn, bga in KDE_BG:
        out.append("[Colors:%s]" % sect)
        out.append("BackgroundNormal=" + rgb(bgn))
        out.append("BackgroundAlternate=" + rgb(bga))
        for key, role in KDE_FG:
            if sect == "Selection":
                if key.startswith("Decoration"):
                    pass
                elif SELECTION_TEXT_ALL_FG0 or key in ("ForegroundNormal", "ForegroundActive",
                                                       "ForegroundLink", "ForegroundVisited"):
                    role = "fg0"
                elif key == "ForegroundInactive":
                    role = "fg2"
            out.append("%s=%s" % (key, rgb(role)))
        out.append("")
    out += ["[WM]", "activeBackground=" + rgb("bg0_s"), "activeForeground=" + rgb("fg1"),
            "inactiveBackground=" + rgb("bg0"), "inactiveForeground=" + rgb("gray")]
    return out


def kde_scheme():
    lines = ["# " + h for h in HEADER] + ["# Vyrnix (Dark) – KDE-Farbschema.", "",
             "[General]", "ColorScheme=Vyrnix", "Name=Vyrnix", "shadeSortColumn=true", ""]
    return "\n".join(lines + kde_colors_body()) + "\n"


def kdeglobals():
    # Nicht-Farb-Einstellungen: eigene Werte aus der bisherigen kdeglobals
    lines = ["# " + h for h in HEADER] + ["# Vyrnix (Dark) – kdeglobals für die Sway-Sitzung.", "",
             "[General]",
             "font=Adwaita Sans,8.64,-1,5,400,0,0,0,0,0,0,0,0,0,0,1",
             "fixed=Adwaita Mono,9.6,-1,5,400,0,0,0,0,0,0,0,0,0,0,1",
             "TerminalApplication=foot", "ColorScheme=Vyrnix", "Name=Vyrnix", "shadeSortColumn=true", ""]
    lines += kde_colors_body()
    lines += ["", "[KDE]", "widgetStyle=Fusion", "", "[Icons]", "Theme=vyrnix-icon-theme", "",
              "[UiSettings]", "ColorScheme=Vyrnix"]
    return "\n".join(lines) + "\n"


FILES = {
    "theme/vyrnix-qt-theme/qt5ct/colors/vyrnix.conf": lambda: qt_conf(21),
    "theme/vyrnix-qt-theme/qt6ct/colors/vyrnix.conf": lambda: qt_conf(22),
    "theme/vyrnix-kde-theme/color-schemes/Vyrnix.colors": kde_scheme,
    "skel/common/.config/kdeglobals": kdeglobals,
}

if __name__ == "__main__":
    for path, fn in FILES.items():
        with open(path, "w") as f:
            f.write(fn())
        print("geschrieben:", path)
