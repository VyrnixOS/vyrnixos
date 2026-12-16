# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Snapshots, encryption, GRUB."""
import sys

import libcalamares  # noqa: F401  (Calamares makes it available)

sys.path.insert(0, "/usr/lib/vyrnix-installer")
import vyrnix_installer as vi  # noqa: E402


def pretty_name():
    de = str(libcalamares.globalstorage.value("locale") or "").startswith("de")
    return "Bootmenü einrichten" if de else "Set up the boot menu"


def pretty_status_message():
    return getattr(vi.step_bootloader, "status", pretty_name)()


def run():
    return vi.step(vi.step_bootloader)
