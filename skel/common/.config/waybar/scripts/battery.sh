#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Battery for polybar (package vyrnix-skel; waybar has its own battery
# module, which hides itself without a battery). Only system batteries
# (type Battery, scope not Device: no mouse batteries). Prints nothing
# without a battery, so the module is hidden.
#   battery.sh --plain
SYS=${VYRNIX_SYS:-/sys}
for b in "$SYS"/class/power_supply/*; do
    [ "$(cat "$b/type" 2>/dev/null)" = Battery ] || continue
    [ "$(cat "$b/scope" 2>/dev/null)" = Device ] && continue
    cap=$(cat "$b/capacity" 2>/dev/null) || continue
    case $(cat "$b/status" 2>/dev/null) in
        Charging) icon=󰂄 ;;
        Full|"Not charging") icon=󰚥 ;;
        *) if [ "$cap" -le 10 ]; then icon=󰁺; elif [ "$cap" -le 40 ]; then icon=󰁼; elif [ "$cap" -le 70 ]; then icon=󰂀; else icon=󰁹; fi ;;
    esac
    printf '%s  %s%%\n' "$icon" "$cap"
    exit 0
done
