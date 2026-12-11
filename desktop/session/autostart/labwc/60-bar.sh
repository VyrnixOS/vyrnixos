#!/bin/sh
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Panel: the labwc variant of the Vyrnix waybar (package vyrnix-skel;
# ~/.config/waybar/labwc.jsonc and labwc.css).
waybar -c "$HOME/.config/waybar/labwc.jsonc" -s "$HOME/.config/waybar/labwc.css" >/dev/null 2>&1 &
