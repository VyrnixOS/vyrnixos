#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Färbt das GTK3-Adwaita-dark-CSS rollenbasiert auf die VyrnixOS-Palette um.

Ändert ausschließlich Farbwerte (Hex, rgb/rgba, white/black). Selektoren,
Eigenschaften, Größen, Gradienten-Stopps usw. bleiben unverändert.
Aufruf: recolor_gtk3.py <eingabe.css> <ausgabe.css> [<bericht.tsv>]
"""
import colorsys
import collections
import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from cssparse import COLOR_RE, declarations, parse_color  # noqa: E402
from palette import P  # noqa: E402

FG_PROPS = {"color", "caret-color", "-gtk-secondary-caret-color", "outline-color",
            "-GtkTextView-error-underline-color"}
SHADOW_PROPS = {"box-shadow", "text-shadow", "-gtk-icon-shadow"}

# libgtk-Named-Colors (@define-color) → Rolle
DEFINE_MAP = {
    "theme_fg_color": "fg1", "theme_text_color": "fg1", "theme_bg_color": "bg0",
    "theme_base_color": "bg0_h", "theme_selected_bg_color": "red",
    "theme_selected_fg_color": "fg0", "insensitive_bg_color": "bg0",
    "insensitive_fg_color": "gray", "insensitive_base_color": "bg0_h",
    "theme_unfocused_fg_color": "gray", "theme_unfocused_text_color": "fg1",
    "theme_unfocused_bg_color": "bg0", "theme_unfocused_base_color": "bg0_h",
    "theme_unfocused_selected_bg_color": "red", "theme_unfocused_selected_fg_color": "fg0",
    "unfocused_insensitive_color": "gray", "borders": "bg3", "unfocused_borders": "bg3",
    "warning_color": "yellow_l", "error_color": "red_l", "success_color": "green_l",
    "wm_title": "fg1", "wm_unfocused_title": "gray", "wm_highlight": "bg0_h",
    "wm_borders_edge": "fg1", "wm_bg_a": "bg0_s", "wm_bg_b": "bg0_s",
    "wm_shadow": "bg0_h", "wm_border": "bg0_h",
    "wm_button_hover_color_a": "bg0_s", "wm_button_hover_color_b": "bg0_s",
    "wm_button_active_color_a": "bg0_s", "wm_button_active_color_b": "bg0_s",
    "wm_button_active_color_c": "bg0_s",
    "content_view_bg": "bg0_h", "text_view_bg": "bg0_h",
}

ON_ACCENT = re.compile(r"selected|selection|suggested-action|destructive-action|:checked|"
                       r"needs-attention|\.osd|app-notification|switch|rubberband|"
                       r"progressbar|levelbar|check|radio|menuitem:hover", re.I)


def kind_of(prop):
    p = prop.split()[-1] if prop.startswith("from") or prop.startswith("to") else prop
    if p in FG_PROPS:
        return "fg"
    if p in SHADOW_PROPS:
        return "shadow"
    if p.startswith("border") or p.startswith("-gtk-outline"):
        return "border"
    return "bg"


def subject(sel):
    first = sel.split(",")[0].strip()
    first = re.sub(r":not\([^()]*\)", "", first)
    parts = re.split(r"\s*[ >+~]\s*", first)
    return first, parts[-1]


def state(subj):
    if re.search(r":active|:checked", subj):
        return "active"
    if ":hover" in subj:
        return "hover"
    if ":disabled" in subj:
        return "disabled"
    return "normal"


def button_role(subj):
    return {"active": "bg4", "hover": "bg2", "disabled": "bg0", "normal": "bg1"}[state(subj)]


def neutral_bg_role(sel, L):
    """Rolle einer neutralen Flächenfarbe aus dem Selektor-Kontext."""
    first, subj = subject(sel)
    s = first.lower()
    if re.match(r"(headerbar|\.titlebar)", subj) and not re.search(r"selection-mode|devel", s):
        return "bg0_s"
    if L < 0.11 and "overshoot" not in s:
        return "bg3"  # dunkle Kanten/Trenner werden als Fläche gezeichnet
    if "overshoot" in s:
        return "bg0_h"
    if "scrollbar" in s:
        if "slider" in subj:
            return {"hover": "gray", "active": "gray"}.get(state(subj), "bg4")
        if "button" in subj:
            return "bg4"
        return "bg0_s"
    if re.search(r"\bscale\b", s):
        if "slider" in subj:
            return "bg4"
        return "bg4" if "fill" in subj else "bg2"
    if s.startswith("switch") or " switch" in s:
        return "bg4" if "slider" in subj else "bg2"
    if re.search(r"progressbar|levelbar", s):
        return "bg2"
    if "gtkstyle-fallback" in s:
        return {"hover": "bg2", "active": "bg4", "disabled": "bg0"}.get(state(subj), "bg0")
    if "separator" in s:
        return "bg3"
    if "highlight" in subj:
        return "bg4"
    if re.search(r"(?:^|[.])(check|radio)\b", subj):
        return button_role(subj)
    if ".osd" in s or "app-notification" in s or "touch-selection" in s:
        return {"hover": "bg2", "disabled": "bg1"}.get(state(subj), "bg0_h")
    if "tooltip" in s:
        return "bg0_h"
    if "entry-tag" in s:
        return "bg4"
    if re.search(r"\b(button|toolbutton|colorswatch)\b|^arrow|\.titlebutton", subj) and "menu" not in subj:
        return button_role(subj)
    if "infobar" in s:
        return "bg2" if ":hover" in s else "bg1"
    if re.search(r"headerbar|\.titlebar", s):
        return "bg0_s"
    if re.search(r"notebook > header", s):
        if re.search(r"\btab\b", subj):
            return {"hover": "bg2", "active": "bg1"}.get(state(subj), "bg1")
        return "bg0_s"
    if re.search(r"\bsidebar\b", s) and "sidebar-button" not in s:
        return "bg0_s"
    if re.search(r"\b(menu|\.menu|\.context-menu|popover|modelbutton|menuitem|\.emoji)\b", s):
        return "bg2" if ":hover" in subj else "bg1"
    if re.match(r"(entry|spinbutton)\b", subj):
        return "bg0" if ":disabled" in subj else "bg1"
    if re.search(r"inline-toolbar|searchbar|location-bar|actionbar|toolbar", s):
        return "bg0_s"
    if re.search(r"\.view|iconview|treeview|textview|\blist\b|\brow\b|content-view|calendar", s):
        return "bg0_h"
    return "bg0"


def fg_ladder(L, sel):
    if L >= 0.99:
        return "fg0" if ON_ACCENT.search(subject(sel)[0]) else "fg1"
    if L >= 0.9:
        return "fg1"
    if L >= 0.82:
        return "fg2"
    if L >= 0.73:
        return "fg3"
    if L >= 0.6:
        return "fg4"
    if L >= 0.3:
        return "gray"
    return None


def family(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if s < 0.2 or max(r, g, b) - min(r, g, b) < 12:
        return "neutral", h, l, s
    if 0.5 < h < 0.72:
        return "blue", h, l, s
    if h < 0.03 or h > 0.95:
        return "red", h, l, s
    if 0.2 < h < 0.45:
        return "green", h, l, s
    if 0.04 < h < 0.15:
        return "orange", h, l, s
    return "other", h, l, s


def decide(tok, prop, sel):
    r, g, b, a = parse_color(tok)
    if prop.startswith("@define-color"):
        return DEFINE_MAP[prop.split()[1]], a
    k = kind_of(prop)
    fam, h, l, s = family(r, g, b)
    L = (r + g + b) / 765
    first = subject(sel)[0]
    focus = ":focus" in first
    if fam == "neutral":
        if max(r, g, b) <= 3:
            return "bg0_h", a
        if L > 0.85 and a < 1:
            return "fg1", a  # weiße Alpha-Überlagerung bleibt Überlagerung
        if k == "fg":
            role = fg_ladder(L, sel)
            if role:
                return role, a
            if "separator" in first:
                return "bg3", a
            return "bg0_h", a  # dunkler Text auf heller Fläche (z. B. entry-tag)
        if k == "border":
            return "bg3", a
        if min(r, g, b) >= 250:
            return ("fg0" if ON_ACCENT.search(first) else "fg1"), a
        if a < 1 and L > 0.85:
            return "fg1", a
        if k == "shadow" and L < 0.12:
            return "bg3", a
        if L > 0.5 and k == "bg" and min(r, g, b) >= 250:
            return "fg1", a
        return neutral_bg_role(sel, L), a
    # farbige Töne
    if k == "fg" and (l > 0.75 or s < 0.45):
        return fg_ladder(L, sel) or "gray", a
    if fam == "blue":
        if k == "fg":
            if ":visited" in subject(sel)[1] or (tok.lower() == "#1b6acb"):
                return "purple_l", a
            return "red_l", a
        if focus and k in ("border", "shadow"):
            return "red_l", a
        return "red", a
    if fam == "red":
        destructive = "destructive" in first
        if destructive:
            return ("orange_l" if k == "fg" else "orange"), a
        return ("orange" if k == "bg" else "red_l"), a
    if fam == "green":
        return ("green" if k == "bg" else "green_l"), a
    if fam == "orange":
        return ("yellow" if k == "bg" else "yellow_l"), a
    raise ValueError(f"unbekannte Farbfamilie: {tok} {prop} {sel}")


def fmt(orig, role, a):
    hexv = P[role]
    if orig.lower().startswith("rgb"):
        r, g, b = int(hexv[1:3], 16), int(hexv[3:5], 16), int(hexv[5:7], 16)
        astr = re.search(r",\s*([0-9.]+)\s*\)$", orig)
        return f"rgba({r}, {g}, {b}, {astr.group(1) if astr else '1'})"
    if a < 1:
        raise ValueError(orig)
    return hexv


def main(src, dst, report=None):
    css = open(src).read()
    edits = []
    stats = collections.defaultdict(lambda: collections.Counter())
    for sel, prop, vs, ve in declarations(css):
        val = css[vs:ve]
        for m in COLOR_RE.finditer(val):
            tok = m.group(0)
            role, a = decide(tok, prop, sel)
            new = fmt(tok, role, a)
            edits.append((vs + m.start(), vs + m.end(), new))
            stats[(tok.lower().replace(" ", ""), role)][subject(sel)[0][:60] + " | " + prop] += 1
    out = []
    last = 0
    for s, e, new in sorted(edits):
        out.append(css[last:s])
        out.append(new)
        last = e
    out.append(css[last:])
    open(dst, "w").write("".join(out))
    if report:
        with open(report, "w") as f:
            for (tok, role), c in sorted(stats.items(), key=lambda x: (x[0][0], x[0][1])):
                f.write(f"{tok}\t{role}\t{P[role]}\t{sum(c.values())}\t" +
                        " || ".join(list(c)[:3]) + "\n")
    print(f"{len(edits)} Farbwerte ersetzt")


if __name__ == "__main__":
    main(*sys.argv[1:])
