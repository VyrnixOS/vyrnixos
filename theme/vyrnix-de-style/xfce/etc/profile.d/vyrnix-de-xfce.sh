# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Vyrnix defaults for xfce are read before those in /etc/xdg, which belong to
# Arch and are never changed. ~/.config still comes first. Other desktops find
# nothing of theirs in this folder. The folder lxqt behind /etc/xdg holds links
# to LXQt's own defaults: LXQt adds them itself only while the variable is empty.
case ":${XDG_CONFIG_DIRS:-}:" in
    *:/usr/share/vyrnix/xfce:*) ;;
    *) export XDG_CONFIG_DIRS="/usr/share/vyrnix/xfce:${XDG_CONFIG_DIRS:-/etc/xdg:/usr/share/vyrnix/lxqt}" ;;
esac
