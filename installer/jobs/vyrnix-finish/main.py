# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""First snapshot, clean up, keep the log."""
import sys

import libcalamares  # noqa: F401  (Calamares makes it available)

sys.path.insert(0, "/usr/lib/vyrnix-installer")
import vyrnix_installer as vi  # noqa: E402


def pretty_name():
    de = str(libcalamares.globalstorage.value("locale") or "").startswith("de")
    return "Aufräumen" if de else "Clean up"


def pretty_status_message():
    return getattr(vi.step_finish, "status", pretty_name)()


def run():
    return vi.step(vi.step_finish)
