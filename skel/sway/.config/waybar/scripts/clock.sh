#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
# Deutsches Datum für waybar: "Donnerstag, 03.12.26 - 15:26" + Kalender-Tooltip
export LC_TIME=de_DE.UTF-8
text=$(date '+%A, %d.%m.%y - %H:%M')
day=$(date +%-d)
cal=$(cal -m --color=never \
  | sed -E "s/(^|[^0-9])${day}([^0-9]|$)/\1<span color='#e0524d'><b>${day}<\/b><\/span>\2/" \
  | sed -E 's/[[:space:]]+$//' \
  | awk 'NF || NR==1' \
  | sed ':a;N;$!ba;s/\n/\\n/g')
printf '{"text":"%s","tooltip":"<tt>%s</tt>"}\n' "$text" "$cal"
