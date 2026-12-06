<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Paket-Signaturen

Alle VyrnixOS-Pakete und die Datenbank des Repositorys sind mit dem Signierschlüssel von VyrnixOS signiert. pacman prüft jede Signatur und lehnt alles ab, was nicht mit diesem Schlüssel signiert ist.

- **Schlüssel:** VyrnixOS Package Signing <vyrnixos@gmail.com>
- **Fingerprint:** **43B7 0B58 8E1F FA77 65A7  1D80 A283 3707 06D1 A125**
- **Typ:** Ed25519-Hauptschlüssel (nur zum Beglaubigen) mit eigenem Ed25519-Unterschlüssel zum Signieren
- **Gültig bis:** 2028-12-05; er wird rechtzeitig verlängert
- **Download:** [vyrnix-signing-key.asc](vyrnix-signing-key.asc)

Vergleiche vor dem Vertrauen den **vollständigen** Fingerprint. Derselbe Schlüssel steckt im Paket vyrnix-keyring.

Der Signierschlüssel liegt nur auf dem Build-Rechner des Projekts, der Hauptschlüssel wird offline aufbewahrt. Wird der Schlüssel verlängert, ersetzt oder widerrufen, steht das auf dieser Seite.
