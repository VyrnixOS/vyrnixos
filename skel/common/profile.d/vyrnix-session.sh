# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# /etc/profile.d/vyrnix-session.sh (package vyrnix-skel-common): defaults for
# graphical sessions. greetd reads /etc/profile before it starts a session
# (source_profile, default true), so these reach Sway, labwc, i3 and Openbox.
# Variables already set (e.g. in ~/.profile or /etc/environment) win.
# POSIX sh: /etc/profile is read by sh, bash and zsh (emulate sh).

# Qt programs take the Vyrnix colours from qt5ct/qt6ct (vyrnix-qt-theme).
# Qt tries the names in order: qt5ct for Qt 5, qt6ct for Qt 6.
if [ -z "${QT_QPA_PLATFORMTHEME:-}" ]; then
    export QT_QPA_PLATFORMTHEME='qt5ct:qt6ct'
fi

# Keyboard layout for Wayland compositors (labwc, Sway), which read the
# XKB_DEFAULT_* variables (libxkbcommon). Same order as the login screen
# (vyrnix-greeter): the X11 layout from "localectl set-x11-keymap", else the
# console keymap ("de-latin1" -> "de"). X11 sessions read the same
# 00-keyboard.conf through the X server themselves.
if [ -z "${XKB_DEFAULT_LAYOUT:-}" ]; then
    _vyrnix_kbd=/etc/X11/xorg.conf.d/00-keyboard.conf
    _vyrnix_opt() {
        [ -r "$_vyrnix_kbd" ] || return 0
        sed -n "s/^[[:space:]]*Option[[:space:]]*\"$1\"[[:space:]]*\"\([^\"]*\)\".*/\1/p" "$_vyrnix_kbd" | head -n 1
    }
    _vyrnix_l=$(_vyrnix_opt XkbLayout)
    if [ -n "$_vyrnix_l" ]; then
        export XKB_DEFAULT_LAYOUT="$_vyrnix_l"
        _vyrnix_v=$(_vyrnix_opt XkbVariant); [ -z "$_vyrnix_v" ] || export XKB_DEFAULT_VARIANT="$_vyrnix_v"
        _vyrnix_v=$(_vyrnix_opt XkbModel);   [ -z "$_vyrnix_v" ] || export XKB_DEFAULT_MODEL="$_vyrnix_v"
        _vyrnix_v=$(_vyrnix_opt XkbOptions); [ -z "$_vyrnix_v" ] || export XKB_DEFAULT_OPTIONS="$_vyrnix_v"
    elif [ -r /etc/vconsole.conf ]; then
        _vyrnix_l=$(sed -n 's/^KEYMAP=["'\'']\{0,1\}\([^"'\'']*\).*/\1/p' /etc/vconsole.conf | head -n 1)
        [ -z "$_vyrnix_l" ] || export XKB_DEFAULT_LAYOUT="${_vyrnix_l%%-*}"
    fi
    unset -f _vyrnix_opt
    unset _vyrnix_kbd _vyrnix_l _vyrnix_v
fi
