# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Openbox, the window manager of LXQt, finds the Vyrnix window frames before
# its file in /etc/xdg, which belongs to Arch and is never changed. ~/.config
# still comes first. The folder lxqt behind /etc/xdg holds links to LXQt's own
# defaults: LXQt adds them itself only while the variable is empty.
case ":${XDG_CONFIG_DIRS:-}:" in
    *:/usr/share/vyrnix/openbox:*) ;;
    *) export XDG_CONFIG_DIRS="/usr/share/vyrnix/openbox:${XDG_CONFIG_DIRS:-/etc/xdg:/usr/share/vyrnix/lxqt}" ;;
esac
