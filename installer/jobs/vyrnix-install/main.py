# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Install the base system and everything chosen."""
import sys

import libcalamares  # noqa: F401  (Calamares makes it available)

sys.path.insert(0, "/usr/lib/vyrnix-installer")
import vyrnix_installer as vi  # noqa: E402


def pretty_name():
    de = str(libcalamares.globalstorage.value("locale") or "").startswith("de")
    return "Pakete herunterladen und installieren" if de else "Download and install packages"


def pretty_status_message():
    return getattr(vi.step_install, "status", pretty_name)()


def run():
    return vi.step(vi.step_install)
