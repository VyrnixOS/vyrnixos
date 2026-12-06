<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-keyring

Öffentlicher Signierschlüssel von VyrnixOS für pacman. Das Paket `vyrnix-keyring` installiert diese Dateien nach `/usr/share/pacman/keyrings/` und führt danach `pacman-key --populate vyrnix` aus.

| Datei | Inhalt |
|---|---|
| `vyrnix.gpg` | öffentlicher Schlüssel `VyrnixOS Package Signing`, ASCII-armored (wie `archlinux.gpg`, `pacman-key` importiert ihn mit `gpg --import`) |
| `vyrnix-trusted` | `<Fingerprint>:4:`: volles Vertrauen für den Hauptschlüssel (Format von `gpg --export-ownertrust`, Kommentarzeilen mit `#` sind erlaubt) |
| `vyrnix-revoked` | Fingerprints widerrufener Schlüssel, eine pro Zeile; **leer**. Keine Kommentare: `pacman-key` liest hier jede Zeile als Schlüssel |

Fingerprint: `43B7 0B58 8E1F FA77 65A7  1D80 A283 3707 06D1 A125`

Format laut `man pacman-key`, Abschnitt zur Bereitstellung eines Schlüsselbunds zum Import, und `/usr/bin/pacman-key` (`populate_keyring`). Fingerprint zum Vergleichen und Einbinden: <https://vyrnixos.org/signing-key.html> (deutsch: <https://vyrnixos.de/signierschluessel.html>).

`vyrnix.gpg` neu erzeugen (nur der öffentliche Teil):

```sh
gpg --export --armor --export-options export-clean 43B70B588E1FFA7765A71D80A283370706D1A125 > keyring/vyrnix.gpg
```

## Lizenz

MIT (siehe `LICENSE`); `vyrnix.gpg` und `vyrnix-revoked` über die `.license`-Dateien daneben.
