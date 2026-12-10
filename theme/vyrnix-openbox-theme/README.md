<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-openbox-theme

Vyrnix window theme for **Openbox** and **labwc**: title bars, borders,
menus and on-screen displays in the VyrnixOS colours (`tools/palette.py`),
like the Sway window colours. Both window managers read the Openbox theme
format (`openbox-3/themerc`); keys only one of them knows are ignored by the
other.

Installed to `/usr/share/themes/vyrnix-openbox-theme/openbox-3/themerc`.
Selected by name (`<theme><name>vyrnix-openbox-theme</name>`) in `rc.xml`,
which `vyrnix-skel-openbox` and `vyrnix-skel-labwc` do for new users.

Own work, written from the key lists in the Openbox theme documentation and
labwc-theme(5); no file of another theme is copied. MIT, see `LICENSE`.
