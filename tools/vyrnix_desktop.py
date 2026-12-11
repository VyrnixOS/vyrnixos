#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Write the shared parts of the four VyrnixOS window manager setups.

    tools/vyrnix_desktop.py write   write all files
    tools/vyrnix_desktop.py check   exit 1 if a file differs (tools/check.py)

From one source each (decision 2026-12-11 "Fenstermanager"):
  desktop/keys.toml      key blocks of sway, i3, openbox, labwc and the key
                         overview in docs/pakete/vyrnix-skel.{de,en}.md
  tools/palette.py       colours of the window frames (sway, i3), waybar,
                         polybar, rofi and dunst
  desktop/session/       the files of ~/.config/<wm>/environment/ and
                         ~/.config/<wm>/autostart/: environment|autostart/
                         all/ (every window manager), wayland/ or x11/,
                         <wm>/ (one window manager); copied into each
"""
import os
import re
import sys
import tomllib
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from palette import P  # noqa: E402

WMS = ("sway", "i3", "openbox", "labwc")
WAYLAND = ("sway", "labwc")
HEAD = "written by tools/vyrnix_desktop.py from {src}, do not edit"
SPDX = ("SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>\n"
        "SPDX-License-Identifier: MIT")


def hash_header(src, what):
    lines = [*SPDX.split("\n"), "", f"{what}", HEAD.format(src=src) + "."]
    return "".join(f"# {l}".rstrip() + "\n" for l in lines)


def load_keys():
    with open(os.path.join(ROOT, "desktop/keys.toml"), "rb") as f:
        binds = tomllib.load(f)["bind"]
    seen = {}
    for b in binds:
        for wm in b.get("only", WMS):
            if wm not in WMS:
                sys.exit(f"keys.toml: unknown window manager {wm} at {b['keys']}")
            if (wm, b["keys"]) in seen:
                sys.exit(f"keys.toml: {b['keys']} twice for {wm}")
            seen[wm, b["keys"]] = True
            if not action(b, wm):
                sys.exit(f"keys.toml: {b['keys']} has no action for {wm}")
    return binds


def action(b, wm):
    """("exec", command) or ("wm", native command/action) for one window manager."""
    if "exec" in b:
        return ("exec", b["exec"])
    if wm in b:
        return ("wm", b[wm])
    if wm in ("sway", "i3") and "tiling" in b:
        return ("wm", b["tiling"])
    if wm in ("openbox", "labwc") and "floating" in b:
        return ("wm", b["floating"])
    return None


MODS_I3 = {"Super": "$mod", "Shift": "Shift", "Ctrl": "Control", "Alt": "Mod1"}
MODS_OB = {"Super": "W", "Shift": "S", "Ctrl": "C", "Alt": "A"}


def split_keys(keys):
    *mods, key = keys.split("+")
    if len(key) == 1:
        key = key.lower()
    return mods, key


def key_i3(keys):
    mods, key = split_keys(keys)
    return "+".join([MODS_I3[m] for m in mods] + [key])


def key_ob(keys):
    mods, key = split_keys(keys)
    return "-".join([MODS_OB[m] for m in mods] + [key])


def parse_floating(s):
    name, *params = s.split()
    return name, [p.split("=", 1) for p in params]


def render_tiling(binds, wm):
    out = [hash_header("desktop/keys.toml", f"VyrnixOS key bindings of {wm} (package vyrnix-skel)")]
    for b in binds:
        if wm not in b.get("only", WMS):
            continue
        kind, cmd = action(b, wm)
        flag = "--locked " if wm == "sway" and b["keys"].startswith("XF86") else ""
        if kind == "exec":
            cmd = f"exec {cmd}" if wm == "sway" else f"exec --no-startup-id {cmd}"
        out.append(f"# {b['en']}\nbindsym {flag}{key_i3(b['keys'])} {cmd}\n")
    return "".join(out)


def render_xml(binds, wm, indent="    "):
    lines = []
    for b in binds:
        if wm not in b.get("only", WMS):
            continue
        kind, cmd = action(b, wm)
        if kind == "exec":
            name, params = "Execute", [("command", cmd)]
        else:
            name, params = parse_floating(cmd)
        if wm == "openbox":
            inner = "".join(f"<{k}>{escape(v, quote=False)}</{k}>" for k, v in params)
            act = f'<action name="{name}">{inner}</action>' if inner else f'<action name="{name}"/>'
        else:
            attrs = "".join(f' {k}="{escape(v)}"' for k, v in params)
            act = f'<action name="{name}"{attrs} />'
        lines.append(f"{indent}<!-- {escape(b['en'], quote=False)} -->\n"
                     f'{indent}<keybind key="{key_ob(b["keys"])}">{act}</keybind>\n')
    return "".join(lines)


BEGIN_XML = "<!-- BEGIN vyrnix-keys: " + HEAD.format(src="desktop/keys.toml") + " -->"
END_XML = "<!-- END vyrnix-keys -->"


def replace_between(text, begin, end, new, path):
    i, j = text.find(begin), text.find(end)
    if i < 0 or j < i:
        sys.exit(f"{path}: marks {begin!r} ... {end!r} missing")
    line_start = text.rfind("\n", 0, i) + 1
    indent = text[line_start:i]
    return text[:i] + begin + "\n" + new + indent + text[j:]


def render_doc(binds, lang):
    names = {"de": ("Tasten", "Was", "Ausnahme"), "en": ("Keys", "What", "Exception")}[lang]
    rows = [f"| {names[0]} | {names[1]} | sway | i3 | openbox | labwc |", "|---|---|---|---|---|---|"]
    for b in binds:
        only = b.get("only", WMS)
        marks = ["✓" if wm in only else "–" for wm in WMS]
        what = b[lang] + (f" ({names[2]}: {b['why']})" if "why" in b and lang == "en" else "")
        if "why" in b and lang == "de":
            what += f" ({names[2]}: {WHY_DE.get(b['why'], b['why'])})"
        rows.append(f"| `{b['keys']}` | {what} | " + " | ".join(marks) + " |")
    return "\n".join(rows) + "\n"


WHY_DE = {
    "openbox and labwc have 4 desktops (their default)": "openbox und labwc haben 4 Arbeitsflächen (ihre Voreinstellung)",
    "tiling only": "nur bei kachelnden Fenstermanagern",
    "sway and i3 switch with Super+arrows/HJKL": "sway und i3 wechseln mit Super+Pfeiltasten/HJKL",
}

# --- colours -----------------------------------------------------------------

# Window frames: (border, background, text, indicator, child_border)
FRAMES = {
    "focused": ("red", "red", "fg0", "red_l", "red"),
    "focused_inactive": ("bg1", "bg1", "fg1", "bg1", "bg1"),
    "unfocused": ("bg0_s", "bg0_s", "fg4", "bg0_s", "bg0_s"),
    "urgent": ("orange", "orange", "fg0", "orange", "orange"),
    "placeholder": ("bg0_s", "bg0_s", "fg4", "bg0_s", "bg0_s"),
}

# Names used by waybar, polybar, rofi and dunst (role -> palette name).
ROLES = {
    "background-deep": "bg0_h", "background": "bg0", "background-alt": "bg0_s", "surface": "bg1", "surface-alt": "bg2",
    "border": "bg4", "foreground": "fg1", "foreground-bright": "fg0", "foreground-dim": "fg4",
    "muted": "gray", "accent": "red", "accent-light": "red_l", "warning": "orange",
    "warning-light": "orange_l", "ok": "green_l", "notice": "yellow_l",
}


def render_frames(wm):
    out = [hash_header("tools/palette.py", f"VyrnixOS window frame colours of {wm} (package vyrnix-skel)")]
    out.append("# class                 border    bg        text      indicator child_border\n")
    for cls, cols in FRAMES.items():
        out.append(f"client.{cls:<16} " + " ".join(f"{P[c]:<9}" for c in cols).rstrip() + "\n")
    out.append(f"client.background       {P['bg0']}\n")
    return "".join(out)


def render_waybar_colors():
    out = ["/*\n" + SPDX + "\n\nVyrnixOS colours for waybar/style.css (package vyrnix-skel);\n"
           + HEAD.format(src="tools/palette.py") + ".\n*/\n"]
    out += [f"@define-color {r.replace('-', '_')} {P[c]};\n" for r, c in ROLES.items()]
    return "".join(out)


def render_rofi_colors():
    out = ["/*\n" + SPDX + "\n\nVyrnixOS colours for rofi/vyrnix.rasi (package vyrnix-skel);\n"
           + HEAD.format(src="tools/palette.py") + ".\n*/\n* {\n"]
    out += [f"    vyrnix-{r}: {P[c]};\n" for r, c in ROLES.items()]
    return "".join(out) + "}\n"


def render_polybar_colors():
    out = [hash_header("tools/palette.py", "VyrnixOS colours for polybar/config.ini (package vyrnix-skel)")
           .replace("# ", "; ").replace("#\n", ";\n"), "[colors]\n"]
    out += [f"{r} = {P[c]}\n" for r, c in ROLES.items()]
    return "".join(out)


def render_dunst_colors():
    sections = {
        "urgency_low": ("bg0_s", "fg4", "bg1", "red", 4),
        "urgency_normal": ("bg0_s", "fg1", "bg2", "red", 6),
        "urgency_critical": ("red", "fg0", "red_l", "fg0", 0),
    }
    out = [hash_header("tools/palette.py", "VyrnixOS notification colours of dunst (package vyrnix-skel);"
                       " dunst reads dunstrc.d/*.conf after dunstrc")]
    for name, (bg, fg, frame, hl, timeout) in sections.items():
        out.append(f"\n[{name}]\n    background = \"{P[bg]}\"\n    foreground = \"{P[fg]}\"\n"
                   f"    frame_color = \"{P[frame]}\"\n    highlight = \"{P[hl]}\"\n    timeout = {timeout}\n")
    return "".join(out)


# --- session files --------------------------------------------------------------

def session_files(wm):
    """{relative path in ~/.config/<wm>/: content} from desktop/session/."""
    files = {}
    kind = "wayland" if wm in WAYLAND else "x11"
    for sub in ("environment", "autostart"):
        for layer in ("all", kind, wm):
            d = os.path.join(ROOT, "desktop/session", sub, layer)
            if not os.path.isdir(d):
                continue
            for n in sorted(os.listdir(d)):
                if n.endswith(".license"):
                    continue
                with open(os.path.join(d, n)) as f:
                    files[f"{sub}/{n}"] = f.read()
    return files


# --- all outputs ------------------------------------------------------------------

def outputs():
    binds = load_keys()
    out = {}
    for wm in ("sway", "i3"):
        out[f"skel/{wm}/.config/{wm}/config.d/40-vyrnix-keys.conf"] = render_tiling(binds, wm)
        out[f"skel/{wm}/.config/{wm}/config.d/45-vyrnix-colors.conf"] = render_frames(wm)
    for wm in ("openbox", "labwc"):
        p = f"skel/{wm}/.config/{wm}/rc.xml"
        with open(os.path.join(ROOT, p)) as f:
            text = f.read()
        i = text.find(BEGIN_XML)
        indent = text[text.rfind("\n", 0, i) + 1:i] if i >= 0 else "    "
        out[p] = replace_between(text, BEGIN_XML, END_XML, render_xml(binds, wm, indent), p)
    for lang in ("de", "en"):
        p = f"docs/pakete/vyrnix-skel.{lang}.md"
        if os.path.exists(os.path.join(ROOT, p)):
            with open(os.path.join(ROOT, p)) as f:
                text = f.read()
            out[p] = replace_between(text, "<!-- BEGIN vyrnix-keys -->", "<!-- END vyrnix-keys -->",
                                     render_doc(binds, lang), p)
    out["skel/common/.config/waybar/colors.css"] = render_waybar_colors()
    out["skel/common/.config/rofi/colors.rasi"] = render_rofi_colors()
    out["skel/common/.config/polybar/colors.ini"] = render_polybar_colors()
    out["skel/common/.config/dunst/dunstrc.d/50-vyrnix-colors.conf"] = render_dunst_colors()
    for wm in WMS:
        for rel, content in session_files(wm).items():
            out[f"skel/{wm}/.config/{wm}/{rel}"] = content
    return out


def expected_session_paths():
    """Session files that exist in skel but no longer come from desktop/session/."""
    stale = []
    for wm in WMS:
        want = set(session_files(wm))
        for sub in ("environment", "autostart"):
            d = os.path.join(ROOT, f"skel/{wm}/.config/{wm}", sub)
            if os.path.isdir(d):
                stale += [f"skel/{wm}/.config/{wm}/{sub}/{n}" for n in os.listdir(d)
                          if f"{sub}/{n}" not in want and not n.endswith(".license")]
    return stale


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    bad = []
    for path, content in outputs().items():
        full = os.path.join(ROOT, path)
        old = open(full).read() if os.path.exists(full) else None
        if old == content:
            continue
        if mode == "write":
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w") as f:
                f.write(content)
            if path.endswith(".sh") or "/autostart/" in path:
                os.chmod(full, 0o755)
            print(f"wrote {path}")
        else:
            bad.append(path)
    stale = expected_session_paths()
    if mode == "write":
        for p in stale:
            print(f"note: {p} is not in desktop/session/ (delete it or move it to desktop/session/<sub>/<wm>/)")
    else:
        bad += [f"{p} (not from desktop/session/)" for p in stale]
    if bad:
        print("out of date (run tools/vyrnix_desktop.py write):\n  " + "\n  ".join(bad))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
