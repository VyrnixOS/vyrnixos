<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# VyrnixOS – Farbpalette und Icon-Theme (Dark)

Verbindlich festgelegt am 04.12.2026. Primärfarbe ist **BSD-Rot**, die Farbregeln folgen dem Gruvbox-Schema.
Es gibt keine weiteren Farben. Transparenzen (rgba/alpha) auf Basis dieser Werte sind erlaubt.

## Hintergründe

| Name  | Hex       | Verwendung                                |
|-------|-----------|-------------------------------------------|
| bg0_h | `#141a1b` | dunkelster Hintergrund, Views, Terminal   |
| bg0   | `#1a2122` | Fensterhintergrund                        |
| bg0_s | `#1f2728` | Headerbar, Sidebar, Dialoge               |
| bg1   | `#263031` | Karten, Eingabefelder, Popover, Buttons   |
| bg2   | `#313c3d` | Hover, Slider-Spur                        |
| bg3   | `#3d494a` | Rahmen, Trenner                           |
| bg4   | `#4a5758` | aktive/gedrückte Flächen, Scrollbar-Thumb |

## Vordergründe

| Name | Hex       | Verwendung                           |
|------|-----------|--------------------------------------|
| gray | `#7a8687` | deaktiviert, Platzhalter             |
| fg4  | `#a3aba8` | Sekundärtext                         |
| fg3  | `#bcc2bd` | Tertiär / Labels                     |
| fg2  | `#d1d4cc` | gedämpfter Haupttext                 |
| fg1  | `#e2e2d6` | Haupttext                            |
| fg0  | `#f0eee2` | Überschriften, Text auf Akzentfläche |

## Akzente (normal = Flächen, hell = Text/Icons)

| Name                  | Normal    | Hell      |
|-----------------------|-----------|-----------|
| red (Primär, BSD-Rot) | `#ab2b28` | `#e0524d` |
| orange                | `#c4622d` | `#e8874f` |
| yellow                | `#c9952a` | `#e6b84a` |
| green                 | `#8a9a3c` | `#b0bf58` |
| aqua                  | `#4f8f6f` | `#82b896` |
| blue                  | `#3f7f8c` | `#78aeb8` |
| purple                | `#9a5b7e` | `#c48aa8` |

## Farbregeln

1. **Primär/Akzent:** Flächen (Buttons, Auswahl, Slider, Fortschritt, Schalter) sind `#ab2b28` mit Text `#f0eee2`. Roter Text, Links und Fokusrahmen sind `#e0524d`. `#ab2b28` wird nie als Textfarbe auf dunklem Grund verwendet.
2. **Destruktiv:** Orange, also Fläche `#c4622d` und Text `#e8874f`. So bleibt es vom Primär-Rot unterscheidbar. Fehler-*Flächen* sind ebenfalls Orange.
3. **Status:** Erfolg `#b0bf58`, Warnung `#e6b84a`, Fehler (Text) `#e0524d`, Info `#78aeb8`.
4. **Ebenen:** bg0_h < bg0 < bg0_s < bg1 < bg2 < bg3 < bg4. Je höher bzw. interaktiver ein Element ist, desto heller ist es.
5. **Zuordnung nach Rolle**, nicht durch blindes Suchen und Ersetzen von Hexwerten.
6. **Besuchter Link:** purple hell `#c48aa8`.
7. **Überlagerungen:** Weiß-Alpha wird zu fg1 (`rgba(226,226,214,a)`), Schwarz-Alpha bzw. Schatten werden zu bg0_h (`rgba(20,26,27,a)`).

## Terminal (ANSI)

| | Wert |
|---|---|
| background / foreground | `#141a1b` / `#e2e2d6` |
| Cursor | `#e0524d` |
| Selection-Hintergrund | `#3d494a` |

| Index | regular   | bright    |
|-------|-----------|-----------|
| 0     | `#263031` | `#7a8687` |
| 1     | `#ab2b28` | `#e0524d` |
| 2     | `#8a9a3c` | `#b0bf58` |
| 3     | `#c9952a` | `#e6b84a` |
| 4     | `#3f7f8c` | `#78aeb8` |
| 5     | `#9a5b7e` | `#c48aa8` |
| 6     | `#4f8f6f` | `#82b896` |
| 7     | `#a3aba8` | `#e2e2d6` |

## Icon-Theme: vyrnix-icon-theme

| | |
|---|---|
| Paket / Ordner | `vyrnix-icon-theme` → `/usr/share/icons/vyrnix-icon-theme/` |
| Anzeigename | `Vyrnix` |
| Basis | Papirus-Dark (`papirus-icon-theme`), Vorlage ist der rote Papirus-Ordnersatz |
| Vererbung | `Inherits=Papirus-Dark,breeze-dark,hicolor` |
| Umfang | nur Ordner-Icons (`places/`) in 22, 24, 32, 48 und 64 px plus `@2x`, alle anderen Icons erbt das Theme von Papirus-Dark |
| Lizenz | SVGs und `index.theme`: GPL-3.0-only (über `REUSE.toml`), eigene Texte: MIT |

### Ordnerfarben

| Rolle im Ordner                    | Papirus (red) | Vyrnix                   |
|------------------------------------|---------------|--------------------------|
| Hauptfläche (Vorderseite)          | `#e25252`     | `#e0524d` (red hell)     |
| Rückseite / Lasche                 | `#bf4b4b`     | `#ab2b28` (BSD-Rot)      |
| Symbol auf dem Ordner (dunkel)     | `#4f1d1d`     | unverändert              |
| Papierblatt hinter der Vorderseite | `#e4e4e4`     | unverändert              |
| Glanzkante (`opacity:0.1`)         | `#ffffff`     | unverändert              |

### Regeln

- An den SVGs werden nur Farbwerte geändert, weder Pfade, Formen noch Dateinamen oder Symlinks.
- Die generischen Namen (`folder.svg`, `user-home.svg`, `inode-directory.svg` …) zeigen innerhalb des Themes auf die roten Dateien.
- Nicht übernommen: symbolische Icons (`*-symbolic`, `ColorScheme-*`), App-Icons und Logos, Mülleimer und Lesezeichen sowie 16 px. 16-px-Ordner zeichnet GTK aus dem verkleinerten 22-px-Icon, sie sind also trotzdem rot.
- Eine Light-Variante (`vyrnix-icon-theme-light` auf Basis von Papirus-Light) folgt, sobald es die Light-Palette gibt.
