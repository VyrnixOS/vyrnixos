#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Compositor without effects, only vsync against tearing (decision
# 2026-12-11; ~/.config/picom/picom.conf, package vyrnix-skel).
# Without 3D (virtual machine, "safe graphics") the glx backend shows empty
# windows; picom's own report names that case, xrender works there.
backend=glx
picom --diagnostics --backend glx 2>/dev/null | grep -q '^\* Accelerated: 0' && backend=xrender
picom -b --dbus --backend "$backend" >/dev/null 2>&1
