#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Notifications: dunst on Wayland and X11 (package vyrnix-skel;
# ~/.config/dunst/dunstrc and dunstrc.d/).
dunst >/dev/null 2>&1 &
