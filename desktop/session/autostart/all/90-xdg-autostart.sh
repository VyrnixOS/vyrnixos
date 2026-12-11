#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Programs from /etc/xdg/autostart and ~/.config/autostart (network and
# Bluetooth applets, printer queue ...) for the current desktop (package
# vyrnix-skel). Last, after bar and tray are up.
dex --autostart --environment "${XDG_CURRENT_DESKTOP%%:*}" >/dev/null 2>&1 &
