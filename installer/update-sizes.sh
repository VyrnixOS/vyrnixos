#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# update-sizes.sh DBPATH [pacman options]: write software.tsv from
# software.tsv.in with the download size (MiB) of every purpose package on top
# of a system with sway. DBPATH is an empty pacman database folder with synced
# repositories. Run it before each ISO (docs/projekt/iso-monatsbau.md).
set -euo pipefail
db=${1:?DBPATH}; shift
cd "$(dirname "$0")"
mkdir -p "$db/nocache"     # packages in a cache would count as 0
urls() { pacman --dbpath "$db" --cachedir "$db/nocache" "$@" -Sp --noconfirm --print-format '%n %s' "${P[@]}" 2>/dev/null | sort -u; }
base=(pipewire-jack noto-fonts base linux-vyrnix linux-firmware vyrnix-base vyrnix-settings vyrnix-desktop-common sway)
P=("${base[@]}"); urls "$@" > "$db/base.lst"
[ -s "$db/base.lst" ] || { echo "update-sizes: base cannot be resolved" >&2; exit 1; }
{
    printf '# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>\n# SPDX-License-Identifier: MIT\n#\n'
    printf '# Written by update-sizes.sh from software.tsv.in. Columns: package, state\n# (fixed, on, off), possible with "Minimal", download in MiB, not free\n# ("-": all free), name en, name de, text en, text de.\n'
    while IFS=$'\t' read -r id state mini unfree rest; do
        P=("${base[@]}" "$id"); urls "$@" > "$db/with.lst"
        [ -s "$db/with.lst" ] || { echo "update-sizes: $id cannot be resolved" >&2; exit 1; }
        s=$(comm -13 "$db/base.lst" "$db/with.lst" | awk '{s+=$2} END {printf "%d", s/1048576+0.5}')
        printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$id" "$state" "$mini" "$s" "$unfree" "$rest"
    done < <(grep -v '^#' software.tsv.in)
} > software.tsv.new
mv software.tsv.new software.tsv
