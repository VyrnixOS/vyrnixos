#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# GNOME Keyring for passwords and SSH keys (package vyrnix-skel). The login
# screen unlocks it with the login password (pam_gnome_keyring); this
# makes sure the daemon runs in sessions without D-Bus activation yet.
systemctl --user start gnome-keyring-daemon.service 2>/dev/null
