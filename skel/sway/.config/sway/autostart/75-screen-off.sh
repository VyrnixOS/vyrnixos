#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Switch the screens off 5 minutes after the lock (35 minutes without
# input), again not while audio is playing; on again with any input
# (package vyrnix-skel).
swayidle -w \
    timeout 2100 'vyrnix-idle-guard swaymsg "output * power off"' \
    resume 'swaymsg "output * power on"' >/dev/null 2>&1 &
