<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Unter Arch ausprobieren

Jedes VyrnixOS-Paket lässt sich auf einem normalen Arch Linux aus dem signierten Repository `[vyrnix]` installieren. Arch bleibt Arch: Das Repository ergänzt nur Pakete und ersetzt nie eines von Arch.

> Diese Anleitung ist für ein vorhandenes Arch Linux. Willst du VyrnixOS neu installieren, nimm die [ISO mit grafischem Installer](/herunterladen.html). Die Pakete laufen jeden Tag auf dem Rechner des Projekts, sind aber neu: Probiere sie auf einem System aus, auf dem ein Stolpern nicht weh tut, und sag uns, was dir auffällt.

## Bevor du anfängst

Du brauchst ein aktuelles Arch Linux auf x86-64 und sudo-Rechte. Alle Befehle unten tippst du im Terminal. Sie ändern nichts, bevor du sie ausführst.

## 1. Signierschlüssel holen und prüfen

pacman installiert aus `[vyrnix]` nur, was mit dem VyrnixOS-Schlüssel signiert ist. Der Schlüssel selbst kommt im Paket `vyrnix-keyring` aus demselben Repository. Das allererste Vertrauen stellst du deshalb von Hand her:

`curl -fsSLO https://vyrnixos.de/vyrnix-signing-key.asc`
`gpg --show-keys vyrnix-signing-key.asc`

Vergleiche den **vollständigen** Fingerprint mit diesem:

**43B7 0B58 8E1F FA77 65A7  1D80 A283 3707 06D1 A125**

Prüfe ihn zusätzlich auf einem zweiten Weg, zum Beispiel in der [README zum Keyring in unserem Quellcode](https://github.com/VyrnixOS/vyrnixos/blob/main/keyring/README.md) oder auf der Seite [Paket-Signaturen](/signierschluessel.html). Weicht etwas ab, hör hier auf.

## 2. Dem Schlüssel in pacman vertrauen

`sudo pacman-key --add vyrnix-signing-key.asc`
`sudo pacman-key --lsign-key 43B70B588E1FFA7765A71D80A283370706D1A125`

`--lsign-key` beglaubigt den Schlüssel lokal: Ab jetzt nimmt pacman Pakete an, die damit signiert sind, und zwar nur auf diesem Rechner. Hat pacman seinen Schlüsselbund noch nie eingerichtet (frische chroot-Umgebung oder Container), vorher `sudo pacman-key --init` und `sudo pacman-key --populate archlinux` ausführen.

## 3. Das Repository eintragen

Öffne `/etc/pacman.conf` mit Root-Rechten (zum Beispiel `sudo nano /etc/pacman.conf`) und füge diese drei Zeilen **am Ende** ein, unter `[core]`, `[extra]` und `[multilib]`:

`[vyrnix]`
`SigLevel = Required DatabaseRequired`
`Server = https://repo.vyrnixos.org/$repo/os/$arch`

Die Stelle ist wichtig: Gibt es einen Paketnamen bei Arch und in `[vyrnix]`, nimmt pacman das Paket aus dem zuerst genannten Repository, Arch gewinnt also immer. `SigLevel = Required DatabaseRequired` heißt: Jedes Paket und die Datenbank des Repositorys müssen gültig signiert sein, sonst bricht pacman ab.

## 4. Keyring und Pakete installieren

`sudo pacman -Syu vyrnix-keyring`

`vyrnix-keyring` hält den Schlüssel aktuell: Verlängerungen, neue Unterschlüssel und Widerrufe kommen mit den normalen Updates. Danach installierst du, was du ausprobieren möchtest, immer zusammen mit einer vollen Aktualisierung, denn Teil-Updates unterstützt Arch nicht:

`sudo pacman -Syu vyrnix-zsh vyrnix-gtk-theme`

`pacman -Sl vyrnix` zeigt alles, was im Repository liegt. Was jedes Paket macht und was es auf deinem System ändert, steht auf seiner eigenen Seite in der [Paketübersicht](/pakete/index.html).

## 5. Der VyrnixOS-Desktop

Für den vollständigen VyrnixOS-Desktop installierst du den Unterbau und einen oder mehrere Fenstermanager:

`sudo pacman -Syu vyrnix-desktop-common sway`

Statt `sway` geht auch `labwc`, `i3` oder `openbox`, oder mehrere davon. Neue Benutzer bekommen alle VyrnixOS-Einstellungen von selbst; für deinen vorhandenen Benutzer übernimmt `vyrnix-skel-update` sie. Dann schaltest du den Anmeldebildschirm ein mit `sudo systemctl enable greetd`: Ab dem nächsten Start zeigt er jeden installierten Fenstermanager. Ohne Anmeldebildschirm startet `vyrnix-session sway` die Sitzung von der Konsole. Mehr: [Vier Fenstermanager, ein Look](/fenstermanager.html).

## 6. Programme für deine Arbeit

Die [Meta-Pakete](/meta-pakete.html) installieren alles für eine Art von Arbeit, zum Beispiel `sudo pacman -Syu vyrnix-proaudio vyrnix-proaudio-plugins`. Welche wozu passen, zeigen die Seiten der Einsatzbereiche, etwa [Pro-Audio](/einsatz/pro-audio.html) oder [Gaming](/einsatz/gaming.html).

## Gut zu wissen

- **Kernel:** `linux-vyrnix` wird neben dem Kernel von Arch installiert. Dein Bootloader braucht einen Eintrag dafür, genauso wie für Archs `linux`.
- **Systemname:** Mit `vyrnix-base` nennt sich das System in `/etc/os-release` VyrnixOS. Die Dateien von Arch bleiben unverändert, und wer das Paket entfernt, hat den alten Zustand zurück.
- **Einstellungen:** `vyrnix-settings` stellt das System auf Leistung, zum Beispiel den CPU-Governor, auch im Akkubetrieb. Jeder Wert ist dokumentiert und lässt sich mit einer Drop-in-Datei überschreiben.
- **Keine Telemetrie:** Kein Paket schickt irgendetwas irgendwohin. Der Repository-Server speichert Zugriffe mit gekürzter IP-Adresse 7 Tage lang, siehe [Datenschutzerklärung](/datenschutz.html).

## Wieder entfernen

Entferne die installierten Pakete mit `sudo pacman -Rns <paket>`, lösche die drei `[vyrnix]`-Zeilen aus `/etc/pacman.conf` und entferne zum Schluss den Schlüssel:

`sudo pacman -Rns vyrnix-keyring`
`sudo pacman-key --delete 43B70B588E1FFA7765A71D80A283370706D1A125`
