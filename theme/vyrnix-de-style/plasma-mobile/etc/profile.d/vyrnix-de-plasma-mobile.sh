# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# This shell always starts with its own global theme org.kde.breeze.mobile.
# The copy in this folder is found first: same theme, Vyrnix colors, icons and
# wallpaper; its other parts are links to the original. Arch's files stay.
case ":${XDG_DATA_DIRS:-}:" in
    *:/usr/share/vyrnix/plasma-mobile:*) ;;
    *) export XDG_DATA_DIRS="/usr/share/vyrnix/plasma-mobile:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}" ;;
esac
