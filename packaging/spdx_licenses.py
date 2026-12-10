#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Ermittelt die SPDX-Lizenzen je Paket aus dem getaggten Git-Stand.

Aufruf im Repo-Root: python3 packaging/spdx_licenses.py [tag]

Die Zuordnung Quelle -> Paket entspricht packaging/vyrnix-theme/PKGBUILD. Für jede Datei,
die im Paket landet, gilt der SPDX-Kopf der Datei oder, wenn keiner da ist, die passende
Annotation einer REUSE.toml. Symlinks haben keinen eigenen Inhalt. Getrennt ausgegeben werden
die Lizenztexte in LICENSES/, die jedes Paket unter /usr/share/licenses/<pkg>/ mitliefert.
"""
import fnmatch
import re
import subprocess
import sys
import tomllib

TAG = sys.argv[1] if len(sys.argv) > 1 else "theme-v0.2"
PACKAGES = {
    "vyrnix-gtk-theme": "theme/vyrnix-gtk-theme/",
    "vyrnix-icon-theme": "theme/vyrnix-icon-theme/",
    "vyrnix-qt-theme": "theme/vyrnix-qt-theme/",
    "vyrnix-kde-theme": "theme/vyrnix-kde-theme/",
    "vyrnix-openbox-theme": "theme/vyrnix-openbox-theme/",
    "vyrnix-skel-common": "skel/common/",
    "vyrnix-skel-sway": "skel/sway/",
    "vyrnix-skel-labwc": "skel/labwc/",
    "vyrnix-skel-i3": "skel/i3/",
    "vyrnix-skel-openbox": "skel/openbox/",
}


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout


entries = [l.split("\t", 1) for l in git("ls-tree", "-r", TAG).splitlines()]
files = {path: meta.split()[0] for meta, path in entries}           # Pfad -> Modus
reuse = []
for p in files:
    if p.endswith("REUSE.toml"):
        base = p[: -len("REUSE.toml")]
        for a in tomllib.loads(git("show", f"{TAG}:{p}"))["annotations"]:
            for pat in ([a["path"]] if isinstance(a["path"], str) else a["path"]):  # REUSE: string or list
                reuse.append((base, pat, a["SPDX-License-Identifier"]))


def license_of(p):
    s = git("show", f"{TAG}:{p}")
    # REUSE-IgnoreStart
    m = re.search(r"SPDX-License-Identifier: (\S+)", s)
    # REUSE-IgnoreEnd
    if m:
        return m.group(1)
    for base, pat, lic in reversed(reuse):          # REUSE 3.3: the last match wins
        if p.startswith(base):
            rel = p[len(base):]
            if fnmatch.fnmatch(rel, pat) or (pat.startswith("**/") and fnmatch.fnmatch(rel, pat[3:])):
                return lic
    return None


rc = 0
for pkg, prefix in PACKAGES.items():
    used, texts, missing = {}, [], []
    for p, mode in files.items():
        if not p.startswith(prefix) or mode == "120000":            # Symlink
            continue
        rel = p[len(prefix):]
        if rel.startswith("LICENSES/"):
            texts.append(rel[len("LICENSES/"):-len(".txt")])
            continue
        if rel == "LICENSE":
            continue                                                # MIT-Text, kein SPDX-Kopf
        lic = license_of(p)
        if lic is None:
            missing.append(p)
        else:
            used[lic] = used.get(lic, 0) + 1
    rc |= bool(missing)
    print(f"{pkg}:")
    print("  aus SPDX/REUSE.toml: " + ", ".join(f"{k} ({v})" for k, v in sorted(used.items())))
    print("  Lizenztexte LICENSES/: " + ", ".join(sorted(texts)))
    print("  license=(" + " ".join(f"'{x}'" for x in sorted(set(used) | set(texts))) + ")")
    if missing:
        print("  OHNE Lizenzangabe: " + ", ".join(missing))
sys.exit(rc)
