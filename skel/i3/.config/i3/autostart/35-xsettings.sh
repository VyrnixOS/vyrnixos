#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# XSETTINGS manager of gnome-settings-daemon, X11 sessions only (package
# vyrnix-skel, decision 2026-12-11). It hands theme, icons, cursor, fonts
# and text scaling from GSettings (org.gnome.desktop.interface) to running
# GTK and X11 programs, so a change takes effect without a restart. Only
# this one gsd service is started: media-keys, power and keyboard would
# duplicate the key bindings, idle/suspend and keyboard layout of
# VyrnixOS. Not under sway or labwc: there it only serves Xwayland when
# the compositor is Mutter.
[ -x /usr/lib/gsd-xsettings ] || exit 0
/usr/lib/gsd-xsettings >/dev/null 2>&1 &
