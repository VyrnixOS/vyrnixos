<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Die Grundsätze von VyrnixOS

**VyrnixOS**, kurz **Vyrnix**, ist eine eigenständige Distribution für Kreative, Spieler und Entwickler, gebaut auf einem unveränderten Arch Linux und eingerichtet für **Pro-Audio, Gaming, Multimedia, Videoschnitt und Programmierung**, mit einem klaren Ziel: **Leistung**.

Vyrnix ist kein Fork und keine Neuerfindung. Darunter läuft Arch Linux genau so, wie Arch es ausliefert; Vyrnix richtet es durchdacht ein und ergänzt, was am Desktop den Unterschied macht.

---

## Arch bleibt Arch

Unter Vyrnix läuft ein unverändertes Arch Linux. Wir verändern keine Arch-Pakete, wir bauen sie nicht nach und wir ersetzen sie nicht. Arch-Pakete kommen ausschließlich aus den offiziellen Arch-Repositories, und jedes Arch-Update erreicht dich genau so, wie es von Arch kommt.

Das heißt: Was im Arch-Wiki steht, gilt auch für dich. Ein Vyrnix-System ist zu jedem Zeitpunkt ein vollwertiges Arch Linux.

## Wir ergänzen, wir ersetzen nicht

Vyrnix-Pakete erweitern Arch Linux: Konfiguration, Voreinstellungen, Themes, Werkzeuge und Software, die es in den Arch-Repositories nicht gibt. Unsere Einstellungen liegen in eigenen, klar benannten Dateien. Die Dateien von Arch überschreiben wir nicht.

Nimmt Arch eine Software auf, die wir bisher selbst gepackt haben, ziehen wir unser Paket zurück. Ab dann gilt das Arch-Paket.

Eine Ausnahme machen wir offen: Damit sich ein System als VyrnixOS meldet, lässt `vyrnix-base` den Verweis `/etc/os-release` auf unsere Kennung zeigen. Archs eigene Datei bleibt dabei unverändert, und wer `vyrnix-base` entfernt, hat wieder den Arch-Zustand.

## Direkt von der Quelle

Vyrnix-Pakete sind Eigenentwicklungen. Software von anderen Projekten, die es bei Arch nicht gibt, holen wir direkt aus deren offiziellen Quellen, also aus dem Git-Repository oder dem Release des Projekts, und packen sie selbst.

Wir übernehmen keine Pakete aus dem AUR und nutzen AUR-Pakete auch nicht als Vorlage. Jedes Vyrnix-Paket lässt sich bis zu seinem Ursprung zurückverfolgen: Quelle, Version und Prüfsumme sind festgehalten, und gebaut wird aus festgelegten, nachvollziehbaren Ständen.

Das AUR selbst bleibt dir natürlich offen. Was du dort installierst, ist deine Entscheidung, und Vyrnix bleibt dafür kompatibel.

## Leistung, die man messen kann

Leistung steht bei Vyrnix an erster Stelle: niedrige Audio-Latenz, flüssiges Spielen, ein Desktop, der auch unter Last reagiert. Eine Optimierung nehmen wir aber nur auf, wenn sie **messbar** hilft und das System stabil bleibt. Behauptungen ersetzen keine Messung, deshalb dokumentieren wir die Messwerte.

## Sicher ab Werk

Vyrnix-Pakete werden signiert und ausschließlich verschlüsselt über HTTPS ausgeliefert. Ein frisches System öffnet keine Dienste, die niemand braucht.

**Vyrnix sammelt keine Daten. Keine Telemetrie, keine Statistiken, kein „Nach-Hause-Telefonieren“.**

## Deine Sprache, überall

Du stellst die Sprache einmal für das ganze System ein. Zu jedem Programm, für das Arch Sprachpakete hat, gehören dann auch die passenden: Übersetzung, Hilfe, Wörterbücher, Texterkennung und Handbuchseiten. Sie kommen unverändert aus den Arch-Repositories.

## Offen und nachvollziehbar

Alles, was Vyrnix an deinem System einstellt, ist dokumentiert, und zu jeder Einstellung findest du die Begründung. Der gesamte Quelltext ist frei einsehbar. Du sollst jederzeit verstehen können, was auf deinem Rechner passiert, und es ändern können.

## Respekt vor der Arbeit anderer

Vyrnix steht auf den Schultern vieler Projekte, allen voran Arch Linux. Urheberrechte, Lizenzen und Marken anderer achten wir vollständig. Jedes Paket nennt seine Fremdquellen und liefert die zugehörigen Lizenztexte mit.

## Freie Lizenzen

- Unsere eigene Arbeit (Programme, Konfigurationen, Paketbeschreibungen, Skripte und Designs) steht unter der **MIT-Lizenz**.
- Software anderer Projekte behält auch in einem Vyrnix-Paket **ihre ursprüngliche Lizenz**. Enthält ein Paket beides, nennt es beide.

Jede Datei trägt eine maschinenlesbare Lizenzangabe nach der REUSE-Spezifikation.

## Einfach, klar, gut dokumentiert

Vyrnix folgt dem **Arch-Way**: einfach, transparent, nah am Upstream. Dazu kommt ein Stück **BSD-Geist**: klare Struktur, saubere Dokumentation, Konfiguration, die man lesen und verstehen kann.

---

*VyrnixOS ist ein unabhängiges Projekt und steht in keiner offiziellen Verbindung zu Arch Linux. „Arch Linux“ ist eine Marke der jeweiligen Inhaber.*
