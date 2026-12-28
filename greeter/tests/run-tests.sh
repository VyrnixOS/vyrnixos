#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Tests for vyrnix-greeter-sessions and vyrnix-first-config with fake
# folders. No root needed. Run by tools/check.py and check() of vyrnix-greeter.
set -euo pipefail
D=$(cd "$(dirname "$0")/.." && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FAIL=0 N=0
ok() { N=$((N + 1)); if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; FAIL=$((FAIL + 1)); fi; }
entry() {   # entry FILE LINE...: a session file below $T
    local f=$T/$1; shift; mkdir -p "${f%/*}"; printf '%s\n' "# comment" "[Desktop Entry]" "$@" > "$f"
}
export VYRNIX_FIRST_CONFIG=$T/first; mkdir -p "$T/first"
entry a/wayland-sessions/pantheon.desktop Name=Pantheon "Name[de]=Anders" "Exec=gnome-session --session=pantheon" DesktopNames=Pantheon
entry a/wayland-sessions/phosh.desktop Name=Phosh Exec=phosh-session "DesktopNames=Phosh;GNOME;"
entry a/wayland-sessions/evil.desktop Name=Evil Exec=evil 'DesktopNames=a b$(x)'
entry a/wayland-sessions/plain.desktop Name=Plain 'Exec=plain -c "a b"' "[Desktop Action x]" Name=Wrong Exec=wrong
entry a/xsessions/qtile.desktop Name=Qtile "Exec=/usr/bin/qtile start"
entry a/xsessions/qtile-generic.desktop Name=Qtile "Exec=qtile start"
entry a/wayland-sessions/qtile-generic.desktop Name=Qtile "Exec=qtile start"
entry a/wayland-sessions/qtile-wayland.desktop "Name=Qtile (Wayland)" "Exec=qtile start -b wayland"
entry a/wayland-sessions/gone.desktop Name=Gone Exec=gone Hidden=true
entry a/wayland-sessions/sway.desktop Name=Sway Exec=sway
entry a/xsessions/bspwm.desktop Name=bspwm Exec=bspwm DesktopNames=bspwm
entry b/wayland-sessions/plain.desktop Name=Plain Exec=second
entry v/wayland-sessions/sway.desktop Name=Sway "Exec=vyrnix-session sway"
touch "$T/first/bspwm"
"$D/vyrnix-greeter-sessions" "$T/out" "$T/v" "$T/a" "$T/b" "$T/missing"
# shellcheck disable=SC2034  # W and X are read inside the ok checks (eval)
W=$T/out/wayland-sessions X=$T/out/xsessions
ok "DesktopNames becomes XDG_CURRENT_DESKTOP" 'grep -qx "Exec=env XDG_CURRENT_DESKTOP=Pantheon gnome-session --session=pantheon" "$W/pantheon.desktop"'
ok "translated names are not taken" 'grep -qx "Name=Pantheon" "$W/pantheon.desktop"'
ok "several names joined with a colon" 'grep -qx "Exec=env XDG_CURRENT_DESKTOP=Phosh:GNOME phosh-session" "$W/phosh.desktop"'
ok "strange DesktopNames are ignored" 'grep -qx "Exec=evil" "$W/evil.desktop"'
ok "command kept literally, later sections and folders ignored" 'grep -qx "Exec=plain -c \"a b\"" "$W/plain.desktop" && grep -qx "Name=Plain" "$W/plain.desktop"'
ok "same name under X11 and Wayland: both can be told apart" 'grep -qx "Name=Qtile (X11)" "$X/qtile-generic.desktop" "$X/qtile.desktop" -h && grep -qx "Name=Qtile (Wayland, qtile-generic)" "$W/qtile-generic.desktop" && grep -qx "Name=Qtile (Wayland)" "$W/qtile-wayland.desktop"'
ok "same name, kind and command: shown once" '[ "$(grep -lx "NoDisplay=true" "$X"/qtile*.desktop | wc -l)" = 1 ]'
ok "no visible name twice" '[ -z "$(grep -L "NoDisplay=true" "$X"/* "$W"/* | xargs grep -h "^Name=" | sort | uniq -d)" ]'
ok "hidden entries stay hidden" 'grep -qx "NoDisplay=true" "$W/gone.desktop"'
ok "entries of the VyrnixOS window managers are left alone" '[ ! -e "$W/sway.desktop" ]'
ok "first-config: started through vyrnix-first-config" 'grep -qx "Exec=env XDG_CURRENT_DESKTOP=bspwm /usr/lib/vyrnix-greeter/vyrnix-first-config bspwm bspwm" "$X/bspwm.desktop"'
ok "every file starts with the section (ReGreet parser)" '! head -qn1 "$X"/* "$W"/* | grep -vqx "\[Desktop Entry\]"'

# --- vyrnix-first-config
echo main > "$T/main"; echo keys > "$T/keys"
printf '# comment\n755 %s wm/rc\n644 %s keys/rc\n600 %s/missing wm/no\n' "$T/main" "$T/keys" "$T" > "$T/first/wm"
run() { HOME=$T/$1 XDG_CONFIG_HOME="" "$D/vyrnix-first-config" wm echo started 2>/dev/null; }
mkdir -p "$T/h1" "$T/h2/.config/keys" "$T/h3/.config/wm"
# shellcheck disable=SC2034
r=$(run h1)
ok "first start: files copied with their mode, command started" '[ "$r" = started ] && [ -x "$T/h1/.config/wm/rc" ] && [ "$(cat "$T/h1/.config/keys/rc")" = keys ] && [ ! -x "$T/h1/.config/keys/rc" ]'
echo mine > "$T/h2/.config/keys/rc"; run h2 >/dev/null
ok "an existing file is kept" '[ "$(cat "$T/h2/.config/keys/rc")" = mine ] && [ -f "$T/h2/.config/wm/rc" ]'
echo mine > "$T/h3/.config/wm/rc"; run h3 >/dev/null
ok "main configuration exists: nothing copied" '[ "$(cat "$T/h3/.config/wm/rc")" = mine ] && [ ! -e "$T/h3/.config/keys" ]'
ok "without a list the command still starts" '[ "$(HOME=$T/h1 "$D/vyrnix-first-config" none echo yes)" = yes ]'

# --- mouse pointer: size, its folder in the start script, portal off
# shellcheck disable=SC2016  # evaluated in ok
ok "pointer size 32 for GTK, and the start script uses the file" 'grep -qx "gtk-cursor-theme-size = 32" "$D/gtk-settings.ini" && grep -q "^export XDG_CONFIG_DIRS=/usr/share/vyrnix/greeter:" "$D/vyrnix-greeter" && grep -qx "export GDK_DEBUG=no-portals" "$D/vyrnix-greeter"'

echo "$((N - FAIL))/$N passed"
[ $FAIL -eq 0 ]
