#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Background picture of VyrnixOS (vyrnix-backgrounds), else the Vyrnix
# background colour (package vyrnix-skel).
if [ -r /usr/share/backgrounds/vyrnix.jpg ]; then
    swaybg -m fill -i /usr/share/backgrounds/vyrnix.jpg >/dev/null 2>&1 &
else
    swaybg -c '#1a2122' >/dev/null 2>&1 &
fi
