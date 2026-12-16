# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# i3 (package vyrnix-welcome, template for new users): the welcome window
# floats in the middle instead of being tiled.
for_window [class="(?i)org.vyrnixos.welcome"] floating enable, move position center
