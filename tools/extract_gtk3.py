#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Liest das in libgtk-3 einkompilierte Adwaita-Stylesheet aus (Ersatz für `gresource`).

Aufruf: extract_gtk3.py <ausgabe.css> [dark|light]
"""
import sys

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gio, Gtk  # noqa: E402,F401  (Gtk-Import registriert die Ressourcen)

variant = sys.argv[2] if len(sys.argv) > 2 else "dark"
name = "gtk-contained-dark.css" if variant == "dark" else "gtk-contained.css"
data = Gio.resources_lookup_data("/org/gtk/libgtk/theme/Adwaita/" + name, 0).get_data()
with open(sys.argv[1], "wb") as f:
    f.write(data)
print(f"{name}: {len(data)} Bytes -> {sys.argv[1]}")
