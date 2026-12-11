#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Clock of the VyrnixOS panels (package vyrnix-skel): weekday, date and time
# in the language of the session (LC_TIME), with a month calendar as tooltip
# (today in the Vyrnix accent colour). German: "Donnerstag, 03.12.26 - 15:26".
#   clock.sh          JSON for waybar (custom/clock)
#   clock.sh --plain  text only, for polybar
case ${LC_ALL:-${LC_TIME:-${LANG:-}}} in
    de*) text=$(date '+%A, %d.%m.%y - %H:%M') ;;
    *) text=$(date '+%A, %x - %H:%M') ;;
esac
if [ "${1:-}" = --plain ]; then
    printf '%s\n' "$text"
    exit 0
fi
day=$(date +%-d)
cal=$(cal -m --color=never \
  | sed -E "s/(^|[^0-9])${day}([^0-9]|$)/\1<span color='#e0524d'><b>${day}<\/b><\/span>\2/" \
  | sed -E 's/[[:space:]]+$//' \
  | awk 'NF || NR==1' \
  | sed ':a;N;$!ba;s/\n/\\n/g')
printf '{"text":"%s","tooltip":"<tt>%s</tt>"}\n' "$text" "$cal"
