# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Shell, sudo rule, locked root account."""
import sys

import libcalamares  # noqa: F401  (Calamares makes it available)

sys.path.insert(0, "/usr/lib/vyrnix-installer")
import vyrnix_installer as vi  # noqa: E402


def pretty_name():
    de = str(libcalamares.globalstorage.value("locale") or "").startswith("de")
    return "Benutzer einrichten" if de else "Set up the user"


def pretty_status_message():
    return getattr(vi.step_user, "status", pretty_name)()


def run():
    return vi.step(vi.step_user)
