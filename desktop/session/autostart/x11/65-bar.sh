#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Panel: polybar "vyrnix" on every screen (package vyrnix-skel;
# ~/.config/polybar/config.ini).
if command -v polybar >/dev/null; then
    for m in $(polybar --list-monitors 2>/dev/null | cut -d: -f1); do
        MONITOR=$m polybar vyrnix >/dev/null 2>&1 &
    done
fi
