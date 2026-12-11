#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# labwc: pass the display and session variables to D-Bus and the systemd user
# manager, so that programs they start (portals, keyring, notifications,
# flatpak) find this session (package vyrnix-skel). Runs before the rest.
# Only the variables of labwc (Wayland, DISPLAY is Xwayland); every window manager has its own copy.
dbus-update-activation-environment --systemd \
    WAYLAND_DISPLAY DISPLAY \
    XDG_CURRENT_DESKTOP XDG_SESSION_TYPE XDG_SESSION_DESKTOP \
    QT_QPA_PLATFORMTHEME XCURSOR_THEME XCURSOR_SIZE HSA_OVERRIDE_GFX_VERSION \
    2>/dev/null
# The systemd user manager outlives a session: drop what an earlier
# session of another window manager left there, so programs started by
# systemd do not look for a display that is gone.
systemctl --user unset-environment SWAYSOCK I3SOCK XAUTHORITY 2>/dev/null
exit 0
