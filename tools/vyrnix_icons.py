#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Baut theme/vyrnix-icon-theme aus dem installierten Papirus (nur lesend).

Aufruf im Repo-Root:
  python3 tools/vyrnix_icons.py inventory   # Plan als TSV auf stdout
  python3 tools/vyrnix_icons.py copy        # Dateien + Symlinks übernehmen (Farben unverändert)
  python3 tools/vyrnix_icons.py recolor     # nur die Ordnerfarben ersetzen
  python3 tools/vyrnix_icons.py index       # index.theme erzeugen
  python3 tools/vyrnix_icons.py check       # Abnahme für das Icon-Theme

Vorlage ist der rote Papirus-Ordnersatz (folder-red-*, user-red-*). Die generischen
Namen (folder.svg, user-home.svg …), die in Papirus auf folder-blue-* zeigen, zeigen hier
auf das rote Gegenstück (wie `papirus-folders -C red`). Übrige interne Symlinks bleiben 1:1.
"""
import os
import re
import shutil
import sys

# VYRNIX_PAPIRUS only for tests (e.g. an empty directory = "Papirus missing")
SRC = os.environ.get("VYRNIX_PAPIRUS", "/usr/share/icons/Papirus")
DST = "theme/vyrnix-icon-theme"
SIZES = ["22x22", "24x24", "32x32", "48x48", "64x64"]
DIRLINKS = {"96x96/places": "../64x64/places", "128x128/places": "../48x48/places"}
SCALED = [f"{s}@2x" for s in SIZES]                       # in Papirus: 22x22@2x -> 22x22 usw.
# Ordnerfarben der Vorlage "red" -> VyrnixOS (Rollen der Farbtöne siehe docs/projekt/vyrnix-farben.md)
MAP = {"#e25252": "#e0524d",   # Hauptfläche (Vorderseite)  -> red hell
       "#bf4b4b": "#ab2b28"}   # Rückseite / Lasche         -> red normal (BSD-Rot)
KEEP = {"#e4e4e4", "#ffffff", "#4f1d1d"}                    # Papier, Glanz, Symbol
EXCLUDE = {"user-trash.svg", "user-trash-full.svg", "user-bookmarks.svg"}  # keine Ordnerform
RED = re.compile(r"^(folder|user)-red(-|\.svg$)")
COLORS = "black|blue|bluegrey|breeze|brown|carmine|cyan|darkcyan|deeporange|green|grey|indigo|" \
         "magenta|nordic|orange|palebrown|paleorange|pink|red|teal|violet|white|yaru|yellow|adwaita"
COLORED = re.compile(rf"^(folder|user)-({COLORS})(-|\.svg$)")
CAND = re.compile(r"^(folder|user|inode)")


def plan():
    """Liefert (size, name, kind, target) mit kind in file|link|link-retarget."""
    out = []
    for s in SIZES:
        d = f"{SRC}/{s}/places"
        for n in sorted(os.listdir(d)):
            p = f"{d}/{n}"
            if not CAND.match(n) or n in EXCLUDE:
                continue
            if RED.match(n):
                out.append((s, n, "link" if os.path.islink(p) else "file", os.readlink(p) if os.path.islink(p) else ""))
            elif COLORED.match(n):
                continue                                   # andere Farbvarianten: per Vererbung
            elif os.path.islink(p):
                t = os.readlink(p)
                if re.search(r"^(folder|user)-blue(-|\.svg$)", t):
                    out.append((s, n, "link-retarget", re.sub(r"-blue(-|\.svg$)", r"-red\1", t, count=1)))
                elif t not in EXCLUDE:                     # folder-bookmark(s) -> user-bookmarks: weglassen
                    out.append((s, n, "link", t))
            else:
                sys.exit(f"unerwartete generische Datei: {s}/{n}")
        # weitere Verzeichnis-Namen ohne folder/user/inode-Präfix (gtk-directory, stock_open …),
        # die in Papirus als Symlink auf einen der übernommenen Namen zeigen
        have = {n for (sz, n, _, _) in out if sz == s}
        for n in sorted(os.listdir(d)):
            p = f"{d}/{n}"
            if not CAND.match(n) and os.path.islink(p) and os.readlink(p) in have:
                out.append((s, n, "link", os.readlink(p)))
    return out


def copy():
    """Legt fehlende Einträge an; vorhandene Dateien bleiben, vorhandene Symlinks müssen passen."""
    for s, n, kind, t in plan():
        os.makedirs(f"{DST}/{s}/places", exist_ok=True)
        dst = f"{DST}/{s}/places/{n}"
        if os.path.lexists(dst):
            if kind != "file" and os.readlink(dst) != t:
                sys.exit(f"Symlink weicht ab: {dst}")
            continue
        if kind == "file":
            shutil.copyfile(f"{SRC}/{s}/places/{n}", dst)   # Inhalt 1:1, ohne Rechte/Zeiten
        else:
            os.symlink(t, dst)
    for rel, t in list(DIRLINKS.items()) + [(sc, sc.split("@")[0]) for sc in SCALED]:
        os.makedirs(os.path.dirname(f"{DST}/{rel}") or ".", exist_ok=True)
        if not os.path.lexists(f"{DST}/{rel}"):
            os.symlink(t, f"{DST}/{rel}")


def index():
    """index.theme: Kopfwerte und Ordnerabschnitte 1:1 aus Papirus-Dark, nur vorhandene Ordner."""
    src = open(f"{SRC}-Dark/index.theme", encoding="utf-8").read()
    head = src.split("\n\n[", 1)[0]
    keep = [l for l in head.splitlines()[1:]
            if l and not l.startswith(("#", "Name=", "Comment=", "Inherits=", "Directories=", "ScaledDirectories="))]
    order = SIZES + ["96x96", "128x128"]
    dirs = [f"{s}/places" for s in order]
    scaled = [f"{s}/places" for s in SCALED]
    secs = {}
    for block in src.split("\n\n"):
        m = re.match(r"\[([^\]]+)\]\n", block.strip("\n") + "\n")
        if m:
            secs[m.group(1)] = block.strip("\n")
    # REUSE-IgnoreStart  (Kopfzeilen für index.theme, nicht die Lizenz dieses Skripts)
    out = ["# SPDX-FileCopyrightText: 2016-2026 Papirus Development Team",
           "# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>",
           "# SPDX-License-Identifier: GPL-3.0-only",
           "# Abgeleitet von Papirus-Dark/index.theme (Kopfwerte und Ordnerabschnitte unverändert).",
           "", "[Icon Theme]", "Name=Vyrnix", "Comment=VyrnixOS icon theme (based on Papirus)",
           "Inherits=Papirus-Dark,breeze-dark,hicolor", ""]
    # REUSE-IgnoreEnd
    for l in keep:
        out.append(l)
        if l.startswith(("Example=", "FollowsColorScheme=")):
            out.append("")
    out += ["", "# Directory list", "Directories=" + ",".join(dirs), "", "ScaledDirectories=" + ",".join(scaled)]
    for d in dirs + scaled:
        out += ["", secs[d]]
    open(f"{DST}/index.theme", "w", encoding="utf-8").write("\n".join(out) + "\n")


def svgs():
    for s in SIZES:
        for n in sorted(os.listdir(f"{DST}/{s}/places")):
            p = f"{DST}/{s}/places/{n}"
            if not os.path.islink(p):
                yield s, n, p


def recolor():
    pat = re.compile("|".join(map(re.escape, MAP)), re.I)
    total = 0
    for _, _, p in svgs():
        t = open(p, encoding="utf-8").read()
        new, k = pat.subn(lambda m: MAP[m.group(0).lower()], t)
        total += k
        if k:
            open(p, "w", encoding="utf-8").write(new)
    print(f"{total} Farbwerte ersetzt")


def check():
    fails = []

    def rep(name, ok, detail=""):
        if ok and detail in ("[]", "set()", "([], [])"):
            detail = ""
        print(f"[{'OK ' if ok else 'FEHLER'}] {name}" + (f": {detail}" if detail and not ok else (f" ({detail})" if detail else "")))
        if not ok:
            fails.append(name)

    root = os.path.realpath(DST)
    bad, broken = [], []
    for d, ds, fs in os.walk(DST):
        for n in ds + fs:
            p = os.path.join(d, n)
            if os.path.islink(p):
                if not os.path.exists(p):
                    broken.append(p)
                elif not os.path.realpath(p).startswith(root + os.sep) or os.readlink(p).startswith("/"):
                    bad.append(p)
    rep("keine kaputten Symlinks", not broken, str(broken[:5]))
    rep("kein Symlink zeigt aus dem Theme heraus", not bad, str(bad[:5]))

    # Nur Farbwerte geändert: neue Farben zurückübersetzen -> muss byteweise dem Original gleichen
    inv = {v: k for k, v in MAP.items()}
    pat = re.compile("|".join(map(re.escape, inv)), re.I)
    diff, olds, foreign, noorig = [], [], set(), []
    n = 0
    for s, name, p in svgs():
        n += 1
        t = open(p, encoding="utf-8").read()
        orig = f"{SRC}/{s}/places/{name}"
        # the comparison needs the installed Papirus; without it (e.g. a fresh
        # clone on a system without papirus-icon-theme) only this check is skipped
        if not os.path.isfile(orig):
            noorig.append(orig)
        elif pat.sub(lambda m: inv[m.group(0).lower()], t) != open(orig, encoding="utf-8").read():
            diff.append(p)
        cs = {c.lower() for c in re.findall(r"#[0-9a-fA-F]{3,8}\b", t)}
        if cs & set(MAP):
            olds.append(p)
        foreign |= cs - set(MAP.values()) - KEEP
    if not os.path.isdir(SRC):
        print(f"[--] Diff zum Original übersprungen (Papirus fehlt: {SRC})")
    elif noorig and len(noorig) == n:
        print(f"[--] Diff zum Original übersprungen (keine der {n} Vorlagen in {SRC})")
    else:
        if noorig:
            print(f"[--] {len(noorig)} von {n} Vorlagen fehlen in {SRC} (andere Papirus-Version?), nicht verglichen")
        rep("Diff zum Original nur Farbwerte", not diff, f"{n - len(noorig)} SVGs" if not diff else str(diff[:5]))
    rep("keine alten Ordnerfarben (#e25252, #bf4b4b)", not olds, str(olds[:5]))
    rep("nur #e0524d/#ab2b28 neu, sonst unveränderte Symbolfarben", not foreign, str(sorted(foreign)))

    allnames = [n for d, _, fs in os.walk(DST) for n in fs]
    sym = [n for n in allnames if "symbolic" in n]
    apps = [d for d, _, _ in os.walk(DST) if os.path.basename(d) in ("apps", "symbolic", "actions", "devices", "mimetypes")]
    rep("keine symbolischen Icons, keine App-Ordner", not sym and not apps, str((sym[:3], apps[:3])))

    try:
        from gi.repository import GLib
        k = GLib.KeyFile()
        k.load_from_file(f"{DST}/index.theme", GLib.KeyFileFlags.NONE)
        dirs = k.get_string("Icon Theme", "Directories").split(",") + \
            k.get_string("Icon Theme", "ScaledDirectories").split(",")
        missing = [x for x in dirs if not os.path.isdir(f"{DST}/{x}") or not k.has_group(x)]
        present = sorted({os.path.relpath(d, DST) for d, _, fs in os.walk(DST, followlinks=True)
                          if os.path.basename(d) == "places"})
        rep("index.theme: Inherits gesetzt", k.get_string("Icon Theme", "Inherits") == "Papirus-Dark,breeze-dark,hicolor")
        rep("index.theme: Directories nur vorhandene Ordner, alle vorhandenen gelistet",
            not missing and sorted(dirs) == present, str(missing or set(present) ^ set(dirs)))
    except ImportError:
        print("[--] index.theme-Prüfung übersprungen (PyGObject fehlt)")
    print("\nErgebnis:", "alle Prüfungen bestanden" if not fails else f"{len(fails)} fehlgeschlagen")
    return 1 if fails else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "inventory":
        for row in plan():
            print("\t".join(row))
    elif cmd == "copy":
        copy()
    elif cmd == "index":
        index()
    elif cmd == "recolor":
        recolor()
    elif cmd == "check":
        sys.exit(check())
    else:
        sys.exit(__doc__)
