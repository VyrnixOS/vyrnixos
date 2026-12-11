#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Switch the screens off 5 minutes after the lock (35 minutes without
# input), as in sway; not while audio is playing; on again with any input
# (package vyrnix-skel). labwc has no command of its own for this: wlopm
# uses the wlr-output-power-management protocol (labwc-config(5)).
swayidle -w \
    timeout 2100 "vyrnix-idle-guard wlopm --off '*'" \
    resume "wlopm --on '*'" >/dev/null 2>&1 &
