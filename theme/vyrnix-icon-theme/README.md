<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-icon-theme

Icon-Theme **Vyrnix** (Dark) für VyrnixOS, based on Papirus by the Papirus Development Team.

Das Theme enthält nur die Ordner-Icons (22–64 px, dazu @2x, 96 und 128 über Ordner-Symlinks), eingefärbt im VyrnixOS-BSD-Rot (`#e0524d` Vorderseite, `#ab2b28` Rückseite). Alle anderen Icons, auch die symbolischen, erbt es von Papirus-Dark. Bei 16 px verkleinert der Desktop das 22-px-Ordner-Icon, weil die Icon-Suche im ersten Theme bleibt, das den Namen kennt. Es funktioniert damit unter KDE Plasma, Sway und anderen freedesktop-kompatiblen Desktops.

- **Abhängigkeit:** `papirus-icon-theme` (stellt `Papirus-Dark` bereit). `breeze-dark` und `hicolor` sind weitere Rückfallebenen.
- **Installation (später als Paket):** Ordner nach `/usr/share/icons/vyrnix-icon-theme/` kopieren, dann `gtk-update-icon-cache /usr/share/icons/vyrnix-icon-theme` ausführen. Ausgewählt wird das Theme mit seinem Ordnernamen `vyrnix-icon-theme`.
- **Neu erzeugen:** `python3 tools/vyrnix_icons.py copy`, `recolor`, `index`, prüfen mit `check` (im Repo-Root).

**Dateinamen:** Die Icon-Dateinamen stammen unverändert aus Papirus, darunter `folder-gnome.svg`, `folder-red-gnome.svg` und `gnome-home.svg`. Für diese Namen gilt bewusst eine Ausnahme von der VyrnixOS-Regel „kein GNOME in Dateinamen“, weil Programme Icons über diese Namen anfordern.

## Lizenz

Die SVGs und `index.theme` sind von Papirus abgeleitet und stehen wie Papirus unter GPL-3.0-only (siehe `REUSE.toml`, `LICENSES/GPL-3.0-only.txt` und `THIRD-PARTY-NOTICES.md`; die Lizenzangaben für Paper-Anteile, CC-BY-SA-4.0 und LGPL-3.0-only, liegen ebenfalls in `LICENSES/`). Nur die komplett eigenen Dateien (`README.md`, `THIRD-PARTY-NOTICES.md`, `REUSE.toml`) stehen unter MIT (siehe `LICENSE`).
