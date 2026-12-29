# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Vyrnix defaults for LXDE, next to those in /etc/xdg, which belong to Arch and
# are never changed. ~/.config still wins. lxsession takes the first file it
# finds, so its folder comes first; pcmanfm reads all of them and the last one
# counts, so its folder comes last. Other desktops find nothing of theirs here.
# The folder lxqt behind /etc/xdg holds links to LXQt's own defaults: LXQt adds
# them itself only while the variable is empty.
case ":${XDG_CONFIG_DIRS:-}:" in
    *:/usr/share/vyrnix/lxde:*) ;;
    *) export XDG_CONFIG_DIRS="/usr/share/vyrnix/lxde:${XDG_CONFIG_DIRS:-/etc/xdg:/usr/share/vyrnix/lxqt}:/usr/share/vyrnix/lxde-last" ;;
esac
