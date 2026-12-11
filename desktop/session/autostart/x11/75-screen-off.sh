#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Switch the screens off 5 minutes after the lock (35 minutes without
# input), as in the Wayland sessions; on again with any input (package
# vyrnix-skel). X DPMS: standby and suspend off (0), "off" after 2100 s.
# Without this, Xorg uses its defaults of 10 minutes for each DPMS step
# (xorg.conf(5)), so the screen went dark before the lock. Like the lock
# (70-lock.sh), the X server does not ask about audio.
xset dpms 0 0 2100
