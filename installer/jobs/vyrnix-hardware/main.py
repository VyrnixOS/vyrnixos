# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Drivers for this computer and language packs."""
import sys

import libcalamares  # noqa: F401  (Calamares makes it available)

sys.path.insert(0, "/usr/lib/vyrnix-installer")
import vyrnix_installer as vi  # noqa: E402


def pretty_name():
    de = str(libcalamares.globalstorage.value("locale") or "").startswith("de")
    return "Treiber und Sprachpakete einrichten" if de else "Set up drivers and language packs"


def pretty_status_message():
    return getattr(vi.step_hardware, "status", pretty_name)()


def run():
    return vi.step(vi.step_hardware)
