#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Compositor without effects, only vsync against tearing (decision
# 2026-12-11; ~/.config/picom/picom.conf, package vyrnix-skel).
picom -b --dbus --backend glx >/dev/null 2>&1
