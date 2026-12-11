#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Processor temperature for the VyrnixOS panels (package vyrnix-skel),
# without paths of a single machine: the first hwmon sensor found of
# k10temp and zenpower (AMD), coretemp (Intel), cpu_thermal (ARM), else the
# ACPI zone. Prints nothing if there is none (the module is then hidden).
#   temperature.sh          JSON for waybar (class "critical" from 85 °C)
#   temperature.sh --plain  text only, for polybar
SYS=${VYRNIX_SYS:-/sys}
temp=""
for want in k10temp zenpower coretemp cpu_thermal acpitz; do
    for h in "$SYS"/class/hwmon/hwmon*; do
        [ "$(cat "$h/name" 2>/dev/null)" = "$want" ] || continue
        read -r temp < "$h/temp1_input" 2>/dev/null && break 2
    done
done
[ -n "$temp" ] || exit 0
c=$((temp / 1000))
if [ "${1:-}" = --plain ]; then
    printf '󰔏  %s°C\n' "$c"
else
    class=normal; [ "$c" -ge 85 ] && class=critical
    printf '{"text":"󰔏  %s°C","class":"%s"}\n' "$c" "$class"
fi
