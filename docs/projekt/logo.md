<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Logo von VyrnixOS

Offizielles Logo ist Variante **C „Puls-Ring“** (Entscheidung 2026-12-05): ein „V“ in einem roten Ring, darunter ein roter Punkt. Die Wortmarke **„Vyrnix“** steht in hellem Text, **„OS“** in hellem Rot, beides fett in der Systemschrift.

## Dateien

| Datei | Wofür |
|---|---|
| `web/common/vyrnix-logo.svg` | Bildmarke auf dunklem Hintergrund (Standard) |
| `web/common/vyrnix-logo-light.svg` | Bildmarke auf hellem Hintergrund |
| `web/common/favicon.svg` | Favicon: Bildmarke auf dunklem, abgerundetem Quadrat, dickere Linien, ohne Punkt |
| `web/common/apple-touch-icon.png` | 180 × 180 px, aus `favicon.svg` erzeugt (`rsvg-convert -w 180 -h 180 -b '#141a1b'`) |
| `web/common/vyrnix-waveform.svg` | dekorative Wellenform, nur fürs Banner, kein Teil des Logos |

Die Wortmarke ist **echter Text** (HTML), kein Bild. So bleibt sie scharf, nutzt die Systemschrift und ist für Screenreader lesbar.

## Farben (aus `docs/projekt/vyrnix-farben.md`)

| Teil | dunkler Hintergrund | heller Hintergrund |
|---|---|---|
| Ring | red `#ab2b28` | red `#ab2b28` |
| „V“ | fg0 `#f0eee2` | bg1 `#263031` |
| Punkt | red hell `#e0524d` | red `#ab2b28` |
| Wortmarke „Vyrnix“ | fg0 `#f0eee2` | – |
| Wortmarke „OS“ | red hell `#e0524d` | – |

## Größe und Abstand

- **Mindestgröße:** 24 px für die Bildmarke. Darunter (16 px) nur die Favicon-Variante verwenden.
- **Schutzraum:** Rund um die Marke bleibt mindestens **ein Viertel ihrer Breite** frei, ohne Text oder andere Grafik.

## Nicht erlaubt

- verzerren, drehen oder spiegeln
- umfärben mit Farben außerhalb der Palette
- Effekte wie Schatten, Verläufe, Leuchten oder Umrisse
- Anlehnung an das Arch-Linux-Logo oder andere geschützte Marken
- die Wortmarke in eine andere Schrift oder als Bild setzen, wo HTML-Text möglich ist

## Lizenz

Alle Logo-Dateien sind eigene Arbeit unter **MIT**. Der Name „VyrnixOS“ selbst ist davon nicht berührt.
