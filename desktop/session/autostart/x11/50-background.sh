#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Background picture of VyrnixOS (vyrnix-backgrounds), else the Vyrnix
# background colour (package vyrnix-skel).
if [ -r /usr/share/backgrounds/vyrnix.jpg ]; then
    feh --no-fehbg --bg-fill /usr/share/backgrounds/vyrnix.jpg
else
    xsetroot -solid '#1a2122'
fi
