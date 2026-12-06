#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Minimal GTK-CSS-Zerleger: liefert (selector, property, value_start, value_end) je Deklaration."""
import re

COLOR_RE = re.compile(
    r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b"
    r"|rgba?\(\s*[0-9.]+\s*,\s*[0-9.]+\s*,\s*[0-9.]+\s*(?:,\s*[0-9.]+\s*)?\)"
    r"|\b(?:white|black)\b"
)


def strip_comments(css):
    # Kommentare durch Leerzeichen gleicher Länge ersetzen (Offsets bleiben gleich)
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css, flags=re.S)


def declarations(css):
    """Erzeugt (selector, prop, vstart, vend) für jede Deklaration; @define-color als prop='@define-color <name>'."""
    clean = strip_comments(css)
    i = 0
    n = len(clean)
    out = []
    while i < n:
        while i < n and clean[i].isspace():
            i += 1
        if i >= n:
            break
        if clean.startswith("@define-color", i):
            end = clean.index(";", i)
            m = re.match(r"@define-color\s+(\S+)\s+", clean[i:end])
            out.append(("@define-color", "@define-color " + m.group(1), i + m.end(), end))
            i = end + 1
            continue
        if clean.startswith("@import", i) or clean.startswith("@keyframes", i):
            if clean.startswith("@import", i):
                i = clean.index(";", i) + 1
                continue
            # keyframes: Block mit Unterblöcken
            b = clean.index("{", i)
            depth, j = 1, b + 1
            name = clean[i:b].strip()
            seg_start = b + 1
            while depth:
                if clean[j] == "{":
                    sel = clean[seg_start:j].strip()
                    k = clean.index("}", j)
                    for d in _decls(clean, j + 1, k):
                        out.append((name + " " + sel,) + d)
                    j = k + 1
                    seg_start = j
                    continue
                if clean[j] == "}":
                    depth -= 1
                j += 1
            i = j
            continue
        b = clean.find("{", i)
        if b < 0:
            break
        sel = " ".join(clean[i:b].split())
        e = clean.index("}", b)
        for d in _decls(clean, b + 1, e):
            out.append((sel,) + d)
        i = e + 1
    return out


def _decls(clean, s, e):
    res = []
    pos = s
    for part in re.finditer(r"[^;]+", clean[s:e]):
        txt = part.group(0)
        if ":" not in txt:
            continue
        ci = txt.index(":")
        prop = txt[:ci].strip()
        vstart = s + part.start() + ci + 1
        vend = s + part.end()
        res.append((prop, vstart, vend))
    return res


def parse_color(tok):
    t = tok.lower()
    if t == "white":
        return (255, 255, 255, 1.0)
    if t == "black":
        return (0, 0, 0, 1.0)
    if t.startswith("#"):
        h = t[1:]
        if len(h) == 3:
            return tuple(int(c * 2, 16) for c in h) + (1.0,)
        if len(h) == 6:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0)
        if len(h) == 8:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16) / 255)
    m = re.match(r"rgba?\(([^)]*)\)", t)
    p = [float(x) for x in m.group(1).split(",")]
    return (int(p[0]), int(p[1]), int(p[2]), p[3] if len(p) > 3 else 1.0)
