# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Vyrnix defaults for COSMIC are read before those in /usr/share/cosmic, which
# belong to Arch and are never changed. ~/.config/cosmic still comes first.
case ":${XDG_DATA_DIRS:-}:" in
    *:/usr/share/vyrnix/cosmic:*) ;;
    *) export XDG_DATA_DIRS="/usr/share/vyrnix/cosmic:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}" ;;
esac
