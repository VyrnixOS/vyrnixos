#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Tests for vyrnix-audio-awake (fake pw-dump, a file instead of
# /dev/cpu_dma_latency) and vyrnix-scarlett-state (made-up state files). No
# root, no sound card needed. Run by tools/check.py and check() of
# vyrnix-settings.
set -euo pipefail
D=$(cd "$(dirname "$0")/.." && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FAIL=0 N=0
ok() { N=$((N + 1)); if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; FAIL=$((FAIL + 1)); fi; }

# --- vyrnix-scarlett-state
card() {   # card ID FIRMWARE MINIMUM
    printf "state.%s {\n\tcontrol.1 {\n\t\tiface CARD\n\t\tname 'Firmware Version'\n\t\tvalue %s\n\t\tcomment {\n\t\t\taccess read\n\t\t}\n\t}\n" "$1" "$2"
    printf "\tcontrol.2 {\n\t\tiface CARD\n\t\tname 'Minimum Firmware Version'\n\t\tvalue %s\n\t}\n}\n" "$3"
}
other="state.PCH {
	control.1 {
		iface MIXER
		name 'Master Playback Volume'
		value 2452
	}
}"
echo '0 t scarlett2_notify_sync [snd_usb_audio]' > "$T/old"
{ cat "$T/old"; echo '0 t scarlett2_notify_select_pcm_in [snd_usb_audio]'; } > "$T/fixed"
echo '0 T printk' > "$T/none"
run() {   # run KALLSYMS FIRMWARE MINIMUM: 2i2 between two other cards
    { echo "$other"; card Gen "$2" "$3"; echo "$other"; } > "$T/state"; chmod 640 "$T/state"
    cp "$T/state" "$T/before"
    "$D/vyrnix-scarlett-state" "$T/state" "$T/$1" >/dev/null
}
same() { cmp -s "$T/state" "$T/before"; }
gone() { [ "$(cat "$T/state")" = "$other"$'\n'"$other" ]; }
run old 2452 2115;   ok "old driver, 2i2 with firmware 2452: entry removed, other cards kept" gone
ok "file mode kept, no temporary file left" '[ "$(stat -c %a "$T/state")" = 640 ] && [ "$(ls "$T" | grep -c state)" = 1 ]'
run old 2432 2089;   ok "old driver, 4i4 with firmware 2432: entry removed" gone
run old 2417 2115;   ok "old driver, firmware it knows: unchanged" same
run old 2452 1605;   ok "old driver, other Focusrite device: unchanged" same
run fixed 2452 2115; ok "fixed driver: unchanged" same
run none 2452 2115;  ok "driver not loaded: unchanged" same
ok "no state file: no error" '"$D/vyrnix-scarlett-state" "$T/missing" "$T/old"'

# --- vyrnix-audio-awake
mkdir "$T/bin"
node() { printf '[{"id":%s,"info":{"state":"%s","props":{"media.class":"%s","device.bus":"%s"}}}]\n' "$@"; }
{
    echo '#!/bin/bash'
    echo "cat '$T/feed1'; sleep 0.5; cat '$T/feed2'; sleep 1.2"
} > "$T/bin/pw-dump"; chmod +x "$T/bin/pw-dump"
awake() {   # prints the log lines; the program ends with pw-dump, status 1
    [ ! -w "$T/latency" ] && [ -e "$T/latency" ] || : > "$T/latency"
    PATH="$T/bin:$PATH" python3 -B - "$D/vyrnix-audio-awake" "$T/latency" <<'PY' || true
import importlib.machinery, importlib.util, sys
loader = importlib.machinery.SourceFileLoader("awake", sys.argv[1])
mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("awake", loader))
loader.exec_module(mod)
mod.LATENCY, mod.RELEASE_S = sys.argv[2], 0.3
sys.exit(mod.main())
PY
}
on='USB audio is running: deep CPU sleep off'; off='USB audio is silent: deep CPU sleep on'
node 5 running Audio/Sink usb > "$T/feed1"; node 5 idle Audio/Sink usb > "$T/feed2"
ok "USB card plays, then idle: limit on, then off" '[ "$(awake)" = "$on"$'"'\n'"'"$off" ]'
ok "limit written as 32-bit number 2" '[ "$(od -An -td4 "$T/latency" | tr -d " ")" = 2 ]'
echo '[{"id":5,"info":null}]' > "$T/feed2"
ok "USB card unplugged while playing: limit off" '[ "$(awake)" = "$on"$'"'\n'"'"$off" ]'
node 5 running Audio/Sink pci > "$T/feed1"; node 6 running Stream/Output/Audio usb > "$T/feed2"
ok "built-in card and program streams: no limit" '[ -z "$(awake)" ] && [ ! -s "$T/latency" ]'
node 5 running Audio/Source usb | head -c 40 > "$T/feed1"; node 5 running Audio/Source usb | tail -c +41 > "$T/feed2"
ok "USB recording, JSON arrives in two parts: limit on" '[ "$(awake)" = "$on" ]'

if [ "$(id -u)" != 0 ]; then   # root may write everywhere
    node 5 idle Audio/Source usb > "$T/feed2"; node 5 running Audio/Source usb > "$T/feed1"
    chmod 444 "$T/latency"
    ok "no right to write: one message, keeps running" '[ "$(awake 2>/dev/null | grep -c "no access")" = 1 ]'
fi

echo "$N tests, $FAIL failed"
[ "$FAIL" = 0 ]
