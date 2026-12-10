<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Third-Party Notices: vyrnix-icon-theme

## Papirus Icon Theme

- **Projekt:** Papirus icon theme (Papirus Development Team)
- **Projektbetreuer** laut Papirus-`AUTHORS` (Tag 20260801, „Project maintainers“, wie dort angegeben):
  - Alexey Varfolomeev (https://github.com/varlesh)
  - Andrew Chadwick (https://github.com/achadwick)
  - maxtron95 (https://github.com/maxtron95)
  - Igor Dyatlov (https://github.com/igor-dyatlov)
  - Sergei Eremenko (https://github.com/SmartFinn)
- **Upstream:** <https://github.com/PapirusDevelopmentTeam/papirus-icon-theme>
- **Version:** 20260801 (Arch-Paket `papirus-icon-theme 20260801-1`)
- **Lizenz:** GPL-3.0-only. Upstream-README: „distributed under the terms of the GNU General Public License, version 3“, ohne „or later“. Volltext: `LICENSES/GPL-3.0-only.txt`.
- **Übernommen:** die Ordner-Icons des roten Ordnersatzes aus `Papirus/{22x22,24x24,32x32,48x48,64x64}/places/` (`folder-red-*.svg`, `user-red-*.svg`) samt ihrer Symlinks, dazu die Ordnerabschnitte und Kopfwerte aus `Papirus-Dark/index.theme`.
- **Änderung:** Ordner-Icons auf die VyrnixOS-Palette umgefärbt. Hauptfläche `#e25252` → `#e0524d`, Rückseite/Lasche `#bf4b4b` → `#ab2b28`. Sonst ist nichts geändert, auch keine Dateinamen. Die generischen Namen (`folder.svg`, `user-home.svg` …) zeigen auf den roten statt auf den blauen Satz.
- Die SVGs und `index.theme` bleiben unter GPL-3.0-only (siehe `REUSE.toml`).

Alle übrigen Icons werden nicht mitgeliefert, sondern zur Laufzeit von Papirus-Dark geerbt (`Inherits=Papirus-Dark,breeze-dark,hicolor`).

## Ursprünge innerhalb von Papirus

Laut der Datei `AUTHORS` von Papirus beruhen einige Papirus-Icons auf diesen Projekten. Welche Ordner-Icons im Einzelnen betroffen sind, nennt Papirus nicht.

| Projekt | Upstream | Lizenz laut Papirus-AUTHORS |
|---|---|---|
| Paper Icon Theme (Sam Hewitt) | <https://github.com/snwh/paper-icon-theme> | CC-BY-SA-4.0, bzw. LGPL-3 laut Debian (siehe unten) |
| Numix icon theme (Numix Project) | <https://github.com/numixproject/numix-icon-theme> | GPL-3.0 |
| Numix Core (Numix Project) | <https://github.com/numixproject/numix-core> | GPL-3.0 |
| elementary+ Icon Theme | <https://github.com/mank319/elementaryPlus> | GPL-3.0 |
| elementary Icon Theme (elementary OS) | <https://github.com/elementary/icons> | GPL-3.0 |
| Breeze Plasma Theme (KDE Visual Design Group) | <http://plasma.kde.org> | LGPL |

### Lizenz der Paper-Anteile

Für die Paper-Anteile gibt es zwei Angaben. Beide Volltexte liegen in `LICENSES/`:

- **CC-BY-SA-4.0** (`LICENSES/CC-BY-SA-4.0.txt`). Quellen: Papirus-`AUTHORS` („License: CC-BY-SA-4.0“) und Papers eigene `COPYING` („licenced under the terms of the Creative Commons Attribution-ShareAlike 4.0 license“).
- **LGPL-3** (`LICENSES/LGPL-3.0-only.txt`). Quelle: Debian-Copyright-Datei von `papirus-icon-theme` (<https://metadata.ftp-master.debian.org/changelogs/main/p/papirus-icon-theme/unstable_copyright>). Ihr Kommentar nennt für Paper „License: LGPL-3“ und verweist auf Papirus-Issue #1049 (<https://github.com/PapirusDevelopmentTeam/papirus-icon-theme/issues/1049#issuecomment-356642584>). Dort schreibt der Paper-Autor Sam Hewitt am 2018-01-10: „The LGPL covers all else.“ und erlaubt Papirus die Umlizenzierung, solange die Nennung erhalten bleibt. Papirus steht seitdem unter GPL-3.
  - Eine Versionsklausel („only“ oder „or later“) steht weder im Issue noch bei Debian. `LGPL-3.0-only` folgt aus der Debian-Kurznotation `LGPL-3` ohne `+`, denn für „or later“ schreibt Debian `LGPL-3+`.

Die SVGs dieses Themes werden wie Papirus unter GPL-3.0-only weitergegeben (`REUSE.toml`).

## Marken und Logos

Marken und Logos Dritter, die in Symbolen auf Ordnern (z. B. Android, Apple, Docker, GitHub, Steam) und in den geerbten App-Icons vorkommen, gehören ihren jeweiligen Inhabern. Ihre Verwendung bedeutet keine Billigung durch die Inhaber.
