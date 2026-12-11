#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Tests for vyrnix-keyboard, vyrnix-sessions and vyrnix-autostart with fake
# systems (--root, HOME). No root needed. Run by tools/check.py and check()
# of vyrnix-desktop-common.
set -euo pipefail
D=$(cd "$(dirname "$0")/.." && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FAIL=0 N=0
ok() { N=$((N + 1)); if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; FAIL=$((FAIL + 1)); fi; }
MAP=/usr/share/systemd/kbd-model-map
system() {   # system NAME: empty fake root with systemd's keyboard table
    R=$T/$1; mkdir -p "$R/etc" "$R/usr/share/systemd"; cp "$MAP" "$R/usr/share/systemd/"
}
kb() { "$D/bin/vyrnix-keyboard" --root "$R" "$@"; }
conf=etc/X11/xorg.conf.d/00-keyboard.conf

# --- vyrnix-keyboard
system de; echo 'KEYMAP=de-latin1' > "$R/etc/vconsole.conf"; kb >/dev/null
ok "KEYMAP de-latin1 -> layout de, model pc105" 'grep -q "\"XkbLayout\" \"de\"" "$R/$conf" && grep -q "\"XkbModel\" \"pc105\"" "$R/$conf"'
ok "no variant line for '-'" '! grep -q XkbVariant "$R/$conf"'
system nodead; echo 'KEYMAP="de-latin1-nodeadkeys"' > "$R/etc/vconsole.conf"; kb >/dev/null
ok "quoted KEYMAP with variant nodeadkeys" 'grep -q "\"XkbVariant\" \"nodeadkeys\"" "$R/$conf"'
system swiss; echo 'KEYMAP=sg' > "$R/etc/vconsole.conf"; kb >/dev/null
ok "KEYMAP sg -> layout ch, variant de_nodeadkeys" 'grep -q "\"XkbLayout\" \"ch\"" "$R/$conf" && grep -q de_nodeadkeys "$R/$conf"'
system prefix; echo 'KEYMAP=de-latin1-unknownthing' > "$R/etc/vconsole.conf"; kb >/dev/null
ok "unknown keymap falls back to its first part" 'grep -q "\"XkbLayout\" \"de\"" "$R/$conf"'
system lang; echo 'LANG=fr_FR.UTF-8' > "$R/etc/locale.conf"; kb >/dev/null
ok "no KEYMAP: LANG fr_FR -> layout fr" 'grep -q "\"XkbLayout\" \"fr\"" "$R/$conf"'
system langbe; echo 'LANG=nl_BE.UTF-8' > "$R/etc/locale.conf"; kb >/dev/null
ok "LANG nl_BE -> its own row, layout be" 'grep -q "\"XkbLayout\" \"be\"" "$R/$conf"'
system langonly; echo 'LANG=de_LU.UTF-8' > "$R/etc/locale.conf"; kb >/dev/null
ok "LANG de_LU without own row -> language de" 'grep -q "\"XkbLayout\" \"de\"" "$R/$conf"'
system none; echo 'LANG=C.UTF-8' > "$R/etc/locale.conf"; kb >/dev/null 2>&1
ok "LANG C: nothing written" '[ ! -e "$R/$conf" ]'
system keep; echo 'KEYMAP=de-latin1' > "$R/etc/vconsole.conf"; mkdir -p "$R/etc/X11/xorg.conf.d"; echo mine > "$R/$conf"
kb --if-missing >/dev/null
ok "--if-missing keeps an existing file" '[ "$(cat "$R/$conf")" = mine ]'
kb --dry-run >/dev/null
ok "--dry-run changes nothing" '[ "$(cat "$R/$conf")" = mine ]'
kb >/dev/null
ok "without options: rewritten, old file saved" 'grep -q XkbLayout "$R/$conf" && [ "$(cat "$R"/$conf.vyrnix-*)" = mine ]'

# --- vyrnix-sessions
R=$T/sess; mkdir -p "$R/usr/share/vyrnix" "$R/usr/bin"; cp -R "$D/sessions" "$R/usr/share/vyrnix/"
touch "$R/usr/bin/sway" "$R/usr/bin/openbox"; chmod +x "$R/usr/bin/"*
"$D/bin/vyrnix-sessions" --root "$R" >/dev/null
# shellcheck disable=SC2034  # S is read inside the ok checks (eval)
S=$R/var/lib/vyrnix/sessions
ok "installed WMs get an entry (sway, openbox)" '[ -f "$S/wayland-sessions/sway.desktop" ] && [ -f "$S/xsessions/openbox.desktop" ]'
ok "missing WMs get none (labwc, i3)" '[ ! -e "$S/wayland-sessions/labwc.desktop" ] && [ ! -e "$S/xsessions/i3.desktop" ]'
touch "$R/usr/bin/i3"; chmod +x "$R/usr/bin/i3"; rm "$R/usr/bin/sway"
"$D/bin/vyrnix-sessions" --root "$R" >/dev/null
ok "after changes: i3 and its hidden shmlog entry, sway gone" '[ -f "$S/xsessions/i3.desktop" ] && grep -q "^NoDisplay=true" "$S/xsessions/i3-with-shmlog.desktop" && [ ! -e "$S/wayland-sessions/sway.desktop" ]'
ok "entries start through vyrnix-session" 'grep -q "^Exec=vyrnix-session i3$" "$S/xsessions/i3.desktop"'
ok "first [ of every template is the section header (ReGreet parser)" 'for f in "$D"/sessions/*/*.desktop; do python3 -c "import sys; s=open(sys.argv[1]).read(); sys.exit(s[s.index(\"[\"):].startswith(\"[Desktop Entry]\") is False)" "$f" || exit 1; done'

# --- vyrnix-autostart
H=$T/home; mkdir -p "$H/.config/sway/autostart"
for n in 20-b 10-a 30-c.off; do echo "echo $n >> \"$T/order\"" > "$H/.config/sway/autostart/$n"; done
echo 'exit 3' > "$H/.config/sway/autostart/15-fail"
HOME=$H XDG_CONFIG_HOME="" "$D/bin/vyrnix-autostart" sway 2>/dev/null
ok "autostart: name order, .off skipped, a failing script does not stop the rest" '[ "$(tr "\n" " " < "$T/order")" = "10-a 20-b " ]'

echo "$((N - FAIL))/$N passed"
[ $FAIL -eq 0 ]
