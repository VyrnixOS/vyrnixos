#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Tests for vyrnix-login with a fake system (--root). No root needed. Run by
# tools/check.py and check() of vyrnix-desktop-base.
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FAIL=0 N=0
ok() { N=$((N + 1)); if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; FAIL=$((FAIL + 1)); fi; }
U=$T/usr/lib/systemd/system; mkdir -p "$U" "$T/etc/systemd/system" "$T/usr/lib/vyrnix-greeter"
unit() { printf '[Service]\nExecStart=/bin/true\n[Install]\nAlias=display-manager.service\n' > "$U/$1.service"; }
# shellcheck disable=SC2120  # called with arguments inside the ok checks (eval)
login() { "$D/vyrnix-login" --root "$T" "$@" 2>&1; }
# shellcheck disable=SC2034  # read inside the ok checks (eval)
L=$T/etc/systemd/system/display-manager.service
on() { [ "$(basename "$(readlink "$L")")" = "$1.service" ]; }

ok "nothing installed: auto fails, no link" '! login auto >/dev/null && [ ! -L "$L" ]'
unit greetd
ok "greetd without vyrnix-greeter does not count" '! login auto >/dev/null'
printf '#!/bin/sh\n' > "$T/usr/lib/vyrnix-greeter/vyrnix-greeter"; chmod +x "$T/usr/lib/vyrnix-greeter/vyrnix-greeter"
login status >/dev/null
ok "status changes nothing" '[ ! -L "$L" ]'
ok "auto: vyrnix-greeter alone" 'login auto >/dev/null && on greetd'
unit plasmalogin
ok "auto: Plasma before vyrnix-greeter" 'login auto >/dev/null && on plasmalogin'
unit gdm
ok "auto: GNOME before Plasma" 'login auto >/dev/null && on gdm'
ok "a second time: nothing to do" 'login auto | grep already >/dev/null && on gdm'
ok "by name" 'login greetd | grep "was: gdm" >/dev/null && on greetd'
unit sddm; ln -sf /usr/lib/systemd/system/sddm.service "$L"
ok "status names a foreign login screen" 'login | grep "On: sddm" >/dev/null'
ok "a foreign login screen is replaced" 'login gdm >/dev/null && on gdm'
rm "$U/sddm.service"; ln -sf /usr/lib/systemd/system/sddm.service "$L"
ok "dead link of an uninstalled login screen" 'login gdm >/dev/null && on gdm'
rm "$U/plasmalogin.service"
ok "not installed: refused, the old one stays" '! login plasmalogin >/dev/null && on gdm'
ok "unknown name refused" '! login xdm >/dev/null && on gdm'
ok "off" 'login off >/dev/null && [ ! -L "$L" ]'

echo "$((N - FAIL))/$N passed"
[ $FAIL -eq 0 ]
