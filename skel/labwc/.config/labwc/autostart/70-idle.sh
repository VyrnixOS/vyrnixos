#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Lock the screen after 30 minutes without input, but not while audio is
# playing or recording (vyrnix-idle-guard); always lock before suspend and
# on "loginctl lock-session" (Super+Escape). Full-screen windows (games,
# videos) keep the screen on through the idle inhibit protocol
# (package vyrnix-skel; ~/.config/swaylock/config).
swayidle -w \
    timeout 1800 'vyrnix-idle-guard swaylock -f' \
    before-sleep 'swaylock -f' \
    lock 'swaylock -f' >/dev/null 2>&1 &
