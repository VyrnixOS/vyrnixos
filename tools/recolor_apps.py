#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Färbt die App-Configs in skel/common/.config um. Jede Ersetzung muss genau n-mal treffen.

Einmalig verwendet: arbeitet auf dem Stand der Adwaita-Quelle (Commit 63fd826) und
bricht ab, ohne etwas zu schreiben, wenn eine Ersetzung nicht genau passt.
Aufruf: recolor_apps.py <pfad/zu/skel/common/.config>
"""
import os
import sys

os.chdir(sys.argv[1])


def sub(path, pairs):
    s = open(path).read()
    for old, new, n in pairs:
        c = s.count(old)
        assert c == n, f"{path}: {old!r} gefunden {c}x, erwartet {n}x"
        s = s.replace(old, new)
    open(path, "w").write(s)


def check_all():
    for p, pairs in JOBS:
        s = open(p).read()
        for old, new, n in pairs:
            assert s.count(old) == n, f"{p}: {old!r} gefunden {s.count(old)}x, erwartet {n}x"
            s = s.replace(old, new)


JOBS = [
    ("foot/foot.ini", [
        ("\nbackground=1e1e1e", "\nbackground=141a1b", 1),
        ("\nforeground=ffffff", "\nforeground=e2e2d6", 1),
        ("selection-background=3584e4", "selection-background=3d494a", 1),
        ("selection-foreground=ffffff", "selection-foreground=f0eee2\ncursor=141a1b e0524d", 1),
        ("regular0=241f31", "regular0=263031", 1), ("regular1=c01c28", "regular1=ab2b28", 1),
        ("regular2=2ec27e", "regular2=8a9a3c", 1), ("regular3=f5c211", "regular3=c9952a", 1),
        ("regular4=1e78e4", "regular4=3f7f8c", 1), ("regular5=9841bb", "regular5=9a5b7e", 1),
        ("regular6=0ab9dc", "regular6=4f8f6f", 1), ("regular7=c0bfbc", "regular7=a3aba8", 1),
        ("bright0=5e5c64", "bright0=7a8687", 1), ("bright1=ed333b", "bright1=e0524d", 1),
        ("bright2=57e389", "bright2=b0bf58", 1), ("bright3=f8e45c", "bright3=e6b84a", 1),
        ("bright4=51a1ff", "bright4=78aeb8", 1), ("bright5=c061cb", "bright5=c48aa8", 1),
        ("bright6=4fd2fd", "bright6=82b896", 1), ("bright7=f6f5f4", "bright7=e2e2d6", 1),
    ]),
    ("mako/config", [
        ("background-color=#2e2e32f5", "background-color=#1f2728f5", 1),
        ("\ntext-color=#ffffff\n", "\ntext-color=#e2e2d6\n", 1),
        ("border-color=#ffffff1a", "border-color=#e2e2d61a", 1),
        ("progress-color=over #3584e4", "progress-color=over #ab2b28", 1),
        ("text-color=#ffffffb3", "text-color=#e2e2d6b3", 1),
        ("border-color=#ffffff0f", "border-color=#e2e2d60f", 1),
        ("background-color=#3a2426f5", "background-color=#1f2728f5", 1),
        ("border-color=#ff7b63", "border-color=#e0524d", 1),
    ]),
    ("swaylock/config", [
        ("\ncolor=1d1d20\n", "\ncolor=141a1b\n", 1),
        ("\nring-color=3a3a3e", "\nring-color=3d494a", 1),
        ("ring-clear-color=f8e45c", "ring-clear-color=e6b84a", 1),
        ("ring-caps-lock-color=f8e45c", "ring-caps-lock-color=e6b84a", 1),
        ("ring-ver-color=78aeed", "ring-ver-color=78aeb8", 1),
        ("ring-wrong-color=ff7b63", "ring-wrong-color=e0524d", 1),
        ("\nkey-hl-color=3584e4", "\nkey-hl-color=ab2b28", 1),
        ("\nbs-hl-color=ff7b63", "\nbs-hl-color=e8874f", 1),
        ("caps-lock-key-hl-color=3584e4", "caps-lock-key-hl-color=ab2b28", 1),
        ("caps-lock-bs-hl-color=ff7b63", "caps-lock-bs-hl-color=e8874f", 1),
        ("=2e2e32cc", "=1f2728cc", 5),
        ("\ntext-color=ffffff", "\ntext-color=e2e2d6", 1),
        ("text-clear-color=f8e45c", "text-clear-color=e6b84a", 1),
        ("text-caps-lock-color=f8e45c", "text-caps-lock-color=e6b84a", 1),
        ("text-ver-color=78aeed", "text-ver-color=78aeb8", 1),
        ("text-wrong-color=ff7b63", "text-wrong-color=e0524d", 1),
        ("=00000000", "=141a1b00", 8),
        ("layout-text-color=ffffff", "layout-text-color=e2e2d6", 1),
    ]),
    ("sway/config.d/50-vyrnix-theme.conf", [
        ("client.focused          #3584e4   #3584e4   #ffffff    #78aeed   #3584e4",
         "client.focused          #ab2b28   #ab2b28   #f0eee2    #e0524d   #ab2b28", 1),
        ("client.focused_inactive #3a3a3e   #3a3a3e   #ffffffcc  #3a3a3e   #3a3a3e",
         "client.focused_inactive #263031   #263031   #e2e2d6cc  #263031   #263031", 1),
        ("client.unfocused        #2e2e32   #2e2e32   #ffffff80  #2e2e32   #2e2e32",
         "client.unfocused        #1f2728   #1f2728   #e2e2d680  #1f2728   #1f2728", 1),
        ("client.urgent           #c01c28   #c01c28   #ffffff    #c01c28   #c01c28",
         "client.urgent           #c4622d   #c4622d   #f0eee2    #c4622d   #c4622d", 1),
        ("client.placeholder      #2e2e32   #2e2e32   #ffffff80  #2e2e32   #2e2e32",
         "client.placeholder      #1f2728   #1f2728   #e2e2d680  #1f2728   #1f2728", 1),
        ("client.background       #222226", "client.background       #1a2122", 1),
    ]),
    ("waybar/scripts/clock.sh", [("color='#78aeed'", "color='#e0524d'", 1)]),
    ("waybar/style.css", [
        ("rgba(255, 255, 255, ", "rgba(226, 226, 214, ", 10),
        ("rgba(30, 30, 30, ", "rgba(20, 26, 27, ", 2),
        ("    background-color: rgba(20, 26, 27, 0.8);\n    color: #ffffff;",
         "    background-color: rgba(20, 26, 27, 0.8);\n    color: #e2e2d6;", 1),
        ("tooltip label {\n    color: #ffffff;", "tooltip label {\n    color: #e2e2d6;", 1),
        ("#workspaces button:hover {\n    color: #ffffff;", "#workspaces button:hover {\n    color: #e2e2d6;", 1),
        ("#workspaces button.focused {\n    color: #ffffff;\n    background: #3584e4;",
         "#workspaces button.focused {\n    color: #f0eee2;\n    background: #ab2b28;", 1),
        ("#workspaces button.focused:hover {\n    background: #4a90e8;",
         "#workspaces button.focused:hover {\n    background: #ab2b28;", 1),
        ("#workspaces button.urgent {\n    color: #ffffff;\n    background: #c01c28;",
         "#workspaces button.urgent {\n    color: #f0eee2;\n    background: #c4622d;", 1),
        ("    color: #ffffff;\n    background: #3584e4;\n    font-weight: bold;",
         "    color: #f0eee2;\n    background: #ab2b28;\n    font-weight: bold;", 1),
        ("#custom-clock {\n    font-weight: bold;\n    color: #ffffff;",
         "#custom-clock {\n    font-weight: bold;\n    color: #e2e2d6;", 1),
        ("    background: rgba(226, 226, 214, 0.22);\n    color: #ffffff;",
         "    background: rgba(226, 226, 214, 0.22);\n    color: #e2e2d6;", 1),
        ("#temperature.critical {\n    color: #ffffff;\n    background: #c01c28;",
         "#temperature.critical {\n    color: #f0eee2;\n    background: #c4622d;", 1),
        ("    color: #8ff0a4;", "    color: #b0bf58;", 1),
        ("    color: #f8e45c;", "    color: #e6b84a;", 1),
        ("#battery.critical:not(.charging) {\n    color: #ffffff;\n    background: #c01c28;",
         "#battery.critical:not(.charging) {\n    color: #f0eee2;\n    background: #c4622d;", 1),
        ("#tray > .needs-attention {\n    background: #c01c28;",
         "#tray > .needs-attention {\n    background: #c4622d;", 1),
    ]),
    ("wofi/style.css", [
        ("rgba(255, 255, 255, ", "rgba(226, 226, 214, ", 6),
        ("background-color: rgba(46, 46, 50, 0.8);   /* #2e2e32 */",
         "background-color: rgba(31, 39, 40, 0.8);   /* #1f2728 */", 1),
        ("    color: #ffffff;\n    background-color: rgba(226, 226, 214, 0.08);",
         "    color: #e2e2d6;\n    background-color: rgba(226, 226, 214, 0.08);", 1),
        ("caret-color: #3584e4;", "caret-color: #e0524d;", 1),
        ("box-shadow: inset 0 0 0 2px rgba(53, 132, 228, 0.6);",
         "box-shadow: inset 0 0 0 2px rgba(224, 82, 77, 0.6);", 1),
        ("#entry:selected #text {\n    color: #ffffff;", "#entry:selected #text {\n    color: #e2e2d6;", 1),
    ]),
]

check_all()  # erst alles prüfen, dann schreiben
for p, pairs in JOBS:
    sub(p, pairs)
print("ok")
