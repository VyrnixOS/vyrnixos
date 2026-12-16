// SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
// SPDX-License-Identifier: MIT

// Slideshow during the installation.
import QtQuick
import calamares.slideshow 1.0

Presentation {
    id: show
    // set in onActivate(): the language is chosen after this file is loaded
    property bool de: false
    readonly property var slides2: [
        { img: "sway.jpg", de: ["Vier Arbeitsflächen, ein Bedienkonzept", "sway, labwc, i3 und Openbox sehen gleich aus und hören auf dieselben Tasten. Super+Eingabe öffnet ein Terminal, Super+D den Programmstarter."],
          en: ["Four sessions, one way to use them", "sway, labwc, i3 and Openbox look the same and share their keys. Super+Enter opens a terminal, Super+D the program launcher."] },
        { img: "labwc.jpg", de: ["Ein Aussehen überall", "Fenster, Symbole, Anmeldung, Terminal und viele Programme nutzen dieselbe Farbpalette."],
          en: ["One look everywhere", "Windows, icons, login screen, terminal and many programs use the same colours."] },
        { img: "i3.jpg", de: ["Gebaut für Leistung", "Eigener Kernel mit voller Echtzeit, Einstellungen für Audio ohne Aussetzer und Spiele ohne Ruckeln. Jede Einstellung ist gemessen und dokumentiert."],
          en: ["Built for performance", "Our own fully real-time kernel, settings for audio without dropouts and smooth games. Every setting is measured and documented."] },
        { img: "openbox.jpg", de: ["Arch bleibt Arch", "Unter VyrnixOS liegt ein unverändertes Arch Linux. Wir ergänzen, wir ersetzen nichts. Keine Telemetrie."],
          en: ["Arch stays Arch", "Below VyrnixOS there is an unchanged Arch Linux. We add, we replace nothing. No telemetry."] },
        { img: "", de: ["Ein Netz für Updates", "Mit btrfs entsteht vor und nach jedem Update ein Snapshot. Geht etwas schief: beim Start Esc drücken und „VyrnixOS Snapshots“ öffnen."],
          en: ["A safety net for updates", "With btrfs a snapshot is made before and after every update. If something breaks: press Esc at start and open “VyrnixOS Snapshots”."] }
    ]

    Rectangle { anchors.fill: parent; color: "#141a1b"; z: -1 }

    Timer {
        interval: 14000
        running: show.activatedInCalamares
        repeat: true
        onTriggered: show.goToNextSlide()
    }
    function onActivate() {
        de = Qt.locale().name.substring(0, 2) === "de"
        show.currentSlide = 0
    }
    function onLeave() {}

    Repeater {
        model: show.slides2
        Slide {
            id: slide
            required property var modelData
            readonly property var t: show.de ? modelData.de : modelData.en
            anchors.fill: parent
            Column {
                anchors.centerIn: parent
                width: Math.min(parent.width - 80, 720)
                spacing: 18
                Image {
                    visible: slide.modelData.img !== ""
                    source: slide.modelData.img
                    width: parent.width
                    height: visible ? width * 0.5 : 0
                    fillMode: Image.PreserveAspectCrop
                }
                Image {
                    visible: slide.modelData.img === ""
                    source: "logo.png"
                    anchors.horizontalCenter: parent.horizontalCenter
                }
                Text { width: parent.width; text: slide.t[0]; color: "#f0eee2"; font.pixelSize: 26; font.weight: Font.DemiBold; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter }
                Text { width: parent.width; text: slide.t[1]; color: "#bcc2bd"; font.pixelSize: 16; lineHeight: 1.25; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter }
            }
        }
    }
}
