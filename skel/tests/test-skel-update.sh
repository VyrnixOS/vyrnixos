#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Tests for vyrnix-skel-update with a fake /etc/skel and a fake home folder
# (VYRNIX_SKEL, VYRNIX_SKEL_LIST, HOME). No root, no pacman. Run by
# tools/check.py.
set -euo pipefail
U=$(cd "$(dirname "$0")/../bin" && pwd)/vyrnix-skel-update
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FAIL=0 N=0
ok() { N=$((N + 1)); if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; FAIL=$((FAIL + 1)); fi; }

S=$T/skel; H=$T/home; mkdir -p "$S/.config/sway" "$S/.config/waybar/scripts" "$H/.config/sway"
echo template-config > "$S/.config/sway/config"
echo template-style > "$S/.config/waybar/style.css"
printf '#!/bin/sh\necho hi\n' > "$S/.config/waybar/scripts/clock.sh"; chmod +x "$S/.config/waybar/scripts/clock.sh"
echo bash-owned > "$S/.bashrc"
printf '%s\n' .config/sway/config .config/waybar/style.css .config/waybar/scripts/clock.sh > "$T/list"
echo my-config > "$H/.config/sway/config"
echo my-bashrc > "$H/.bashrc"
export VYRNIX_SKEL=$S VYRNIX_SKEL_LIST=$T/list HOME=$H XDG_STATE_HOME=$H/.local/state
run() { "$U" "$@" </dev/null; }

# shellcheck disable=SC2034  # out is read inside the ok checks (eval)
out=$(run --dry-run)
ok "dry run lists the new file" '[[ $out == *"new      ~/.config/waybar/style.css"* ]]'
ok "dry run lists the changed file with a diff" '[[ $out == *"changed  ~/.config/sway/config"* && $out == *"+template-config"* ]]'
ok "dry run changes nothing" '[ "$(cat "$H/.config/sway/config")" = my-config ] && [ ! -e "$H/.config/waybar" ] && [ ! -e "$H/.local/state" ]'
ok "without terminal and --yes it refuses" '! run >/dev/null 2>&1'
ok "PATH limits the update" '[[ $(run --dry-run .config/waybar) != *sway* ]]'

run --yes >/dev/null
B=$(echo "$H"/.local/state/vyrnix/skel-backup-*)
ok "files copied" '[ "$(cat "$H/.config/sway/config")" = template-config ] && [ "$(cat "$H/.config/waybar/style.css")" = template-style ]'
ok "script stays executable" '[ -x "$H/.config/waybar/scripts/clock.sh" ]'
ok "changed file saved first" '[ "$(cat "$B/.config/sway/config")" = my-config ]'
ok "new files listed in added.txt" 'grep -qx .config/waybar/style.css "$B/added.txt"'
ok "files of other packages untouched" '[ "$(cat "$H/.bashrc")" = my-bashrc ]'
ok "second run: nothing to do" '[[ $(run --yes) == *"already match"* ]]'

run --restore "$B" >/dev/null
ok "restore puts the old file back" '[ "$(cat "$H/.config/sway/config")" = my-config ]'
ok "restore removes the added files" '[ ! -e "$H/.config/waybar/style.css" ] && [ ! -e "$H/.config/waybar/scripts/clock.sh" ]'
ok "restore refuses a foreign folder" '! run --restore "$T" 2>/dev/null'

echo "$((N - FAIL))/$N passed"
[ $FAIL -eq 0 ]
