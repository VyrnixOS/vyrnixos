#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Vergleicht zwei Git-Stände; Farbwerte werden vorher durch 'COLOR' ersetzt.
Aufruf (im Repo): coloronly_diff.py <alt-rev> <neu-rev|WORKTREE>"""
import re, subprocess, sys, difflib
old, new = sys.argv[1], sys.argv[2]
C = re.compile(r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b"
               r"|rgba?\(\s*[0-9.]+\s*,\s*[0-9.]+\s*,\s*[0-9.]+\s*(?:,\s*[0-9.]+\s*)?\)"
               r"|\b(?:white|black)\b|(?<==)[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?\b"
               r"|(?<==)\d{1,3},\d{1,3},\d{1,3}$|(?<=cursor=)[0-9a-f]{6} [0-9a-f]{6}")
def show(rev, path):
    if rev == "WORKTREE":
        return open(path).read()
    return subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True).stdout
files = subprocess.run(["git", "diff", "--name-only", old] + ([] if new == "WORKTREE" else [new]),
                       capture_output=True, text=True).stdout.split()
bad = 0
for f in files:
    a = [C.sub("COLOR", l) for l in show(old, f).splitlines()]
    b = [C.sub("COLOR", l) for l in show(new, f).splitlines()]
    d = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]
    if d:
        bad += 1
        print(f"== {f}"); print("\n".join(d[:20]))
print(f"{len(files)} Dateien geprüft, {bad} mit Nicht-Farb-Änderungen")
