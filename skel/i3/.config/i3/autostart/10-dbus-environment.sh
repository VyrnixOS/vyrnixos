#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Pass the display and session variables to D-Bus and the systemd user
# manager, so that programs they start (portals, keyring, notifications,
# flatpak) find the session (package vyrnix-skel). Runs before the rest.
dbus-update-activation-environment --systemd \
    DISPLAY WAYLAND_DISPLAY SWAYSOCK I3SOCK XAUTHORITY \
    XDG_CURRENT_DESKTOP XDG_SESSION_TYPE XDG_SESSION_DESKTOP \
    QT_QPA_PLATFORMTHEME XCURSOR_THEME XCURSOR_SIZE HSA_OVERRIDE_GFX_VERSION \
    2>/dev/null
