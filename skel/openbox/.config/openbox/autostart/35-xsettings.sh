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
# One gsd-xsettings per user: it owns a name on the user's D-Bus, which all
# sessions share. One left over from an earlier X11 session keeps that name,
# the new one then exits at once and this session has no XSETTINGS manager
# (seen 2026-12-11: Openbox after i3). End the old one first, wait up to 2 s.
if pkill -u "$(id -u)" -x gsd-xsettings; then
    i=0
    while pgrep -u "$(id -u)" -x gsd-xsettings >/dev/null && [ "$i" -lt 20 ]; do
        sleep 0.1; i=$((i + 1))
    done
fi
/usr/lib/gsd-xsettings >/dev/null 2>&1 &
