# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Services and login screen."""
import sys

import libcalamares  # noqa: F401  (Calamares makes it available)

sys.path.insert(0, "/usr/lib/vyrnix-installer")
import vyrnix_installer as vi  # noqa: E402


def pretty_name():
    de = str(libcalamares.globalstorage.value("locale") or "").startswith("de")
    return "Dienste einschalten" if de else "Switch on services"


def pretty_status_message():
    return getattr(vi.step_services, "status", pretty_name)()


def run():
    return vi.step(vi.step_services)
