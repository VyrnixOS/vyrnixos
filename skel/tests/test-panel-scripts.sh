#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Tests for the panel scripts of vyrnix-skel (skel/common/.config/waybar/
# scripts/) with fake /sys trees (VYRNIX_SYS): desktop without battery,
# Intel notebook, NVIDIA desktop, AMD notebook, nothing at all. No root.
# Run by tools/check.py and check() of vyrnix-skel.
set -euo pipefail
S=$(cd "$(dirname "$0")/../common/.config/waybar/scripts" && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FAIL=0 N=0

hwmon() { local d=$R/class/hwmon/hwmon$1; mkdir -p "$d"; echo "$2" > "$d/name"; echo "$3" > "$d/temp1_input"; }
card() { local d=$R/class/drm/card$1/device; mkdir -p "$d"; echo "$2" > "$d/vendor"; [ -z "${3:-}" ] || echo "$3" > "$d/gpu_busy_percent"; }
bat() { local d=$R/class/power_supply/$1; mkdir -p "$d"; echo Battery > "$d/type"; echo "$2" > "$d/capacity"; echo "$3" > "$d/status"; [ -z "${4:-}" ] || echo "$4" > "$d/scope"; }
expect() {   # expect NAME SCRIPT WANT
    N=$((N + 1))
    local got; got=$(VYRNIX_SYS=$R "$S/$2" --plain)
    if [ "$got" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1: got '$got', want '$3'"; FAIL=$((FAIL + 1)); fi
}

R=$T/desktop-amd-nvidia; mkdir -p "$R"
hwmon 0 nvme 40000; hwmon 1 k10temp 61250
card 0 0x10de; bat hidpp_battery_0 80 Discharging Device
expect "desktop: k10temp, not nvme" temperature.sh "󰔏  61°C"
expect "desktop: NVIDIA without nvidia-smi load" gpu.sh "󰢮  NVIDIA"
expect "desktop: mouse battery ignored" battery.sh ""

R=$T/intel-notebook; mkdir -p "$R"
hwmon 0 acpitz 45000; hwmon 2 coretemp 52000
card 0 0x8086; bat BAT0 35 Discharging
expect "Intel notebook: coretemp before acpitz" temperature.sh "󰔏  52°C"
expect "Intel notebook: Intel GPU" gpu.sh "󰢮  Intel"
expect "Intel notebook: battery 35 %" battery.sh "󰁼  35%"

R=$T/amd-notebook; mkdir -p "$R"
hwmon 3 amdgpu 50000; hwmon 4 k10temp 48000
card 0 0x8086; card 1 0x1002 17; bat BAT1 100 Full
expect "AMD notebook: k10temp" temperature.sh "󰔏  48°C"
expect "two GPUs: the one with a load (AMD)" gpu.sh "󰢮  AMD 17%"
expect "battery full" battery.sh "󰚥  100%"

R=$T/empty; mkdir -p "$R"
expect "no sensor: nothing" temperature.sh ""
expect "no GPU: nothing" gpu.sh ""
expect "no battery: nothing" battery.sh ""

echo "$((N - FAIL))/$N passed"
[ $FAIL -eq 0 ]
