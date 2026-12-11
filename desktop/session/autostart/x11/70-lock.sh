#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Lock the screen after 30 minutes without input (X screen saver), before
# suspend and on "loginctl lock-session" (Super+Escape), with the Vyrnix
# background colour (package vyrnix-skel). xss-lock does not ask about
# audio: under X11 the screen also locks while music plays.
xset s 1800 1800
xss-lock --transfer-sleep-lock -- i3lock --nofork --color=1a2122 >/dev/null 2>&1 &
