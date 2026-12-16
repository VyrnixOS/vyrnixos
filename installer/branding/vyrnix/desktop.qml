// SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
// SPDX-License-Identifier: MIT

// Page "Desktop": several may be chosen, "Minimal" excludes all others.
// The result is a list of packages separated by commas, or "minimal".
import io.calamares.core 1.0
import io.calamares.ui 1.0
import QtQuick
import QtQuick.Layouts
import "data.js" as Data

VPage {
    id: page
    title: ({ de: "Desktop wählen", en: "Choose your desktop" })
    intro: ({ de: "Du kannst mehrere wählen und beim Anmelden wechseln. Später geht das auch noch.",
              en: "You can choose several and switch between them when you log in. You can also do this later." })

    property var sel: ({ sway: true })

    function store() {
        config.packageChoice = Object.keys(sel).sort().join(",")
    }
    function toggle(id) {
        let s = Object.assign({}, sel)
        if (id === "minimal") {
            s = { minimal: true }
        } else {
            if (s[id]) delete s[id]; else s[id] = true
            delete s.minimal
            // nothing chosen means a system without a desktop: say so
            if (Object.keys(s).length === 0) s = { minimal: true }
        }
        sel = s
        store()
    }
    onActivated: store()

    VHeading { Layout.topMargin: 0; text: page.lang === "de" ? "VyrnixOS-Standard (angepasst)" : "VyrnixOS standard (customised)" }
    GridLayout {
        Layout.fillWidth: true
        columns: 2
        columnSpacing: 10
        rowSpacing: 10
        Repeater {
            model: Data.data.vyrnix
            Rectangle {
                id: card
                required property var modelData
                readonly property bool on: page.sel[modelData.id] === true
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                implicitHeight: 96
                radius: 6
                color: cardArea.containsMouse ? "#313c3d" : "#263031"
                border.width: on || activeFocus ? 2 : 1
                border.color: activeFocus ? "#e6b84a" : on ? "#ab2b28" : "#3d494a"
                activeFocusOnTab: true
                Keys.onSpacePressed: page.toggle(modelData.id)
                Accessible.role: Accessible.CheckBox
                Accessible.name: modelData.name
                Accessible.checked: on
                RowLayout {
                    anchors { fill: parent; margins: 8 }
                    spacing: 10
                    Image {
                        source: card.modelData.image
                        Layout.preferredWidth: 128
                        Layout.preferredHeight: 80
                        fillMode: Image.PreserveAspectCrop
                        smooth: true
                    }
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 2
                        Text {
                            text: (card.on ? "✓ " : "") + card.modelData.name
                            color: "#f0eee2"; font.pixelSize: 16; font.weight: Font.DemiBold
                        }
                        Text {
                            Layout.fillWidth: true
                            text: page.tr2(card.modelData.text)
                            wrapMode: Text.WordWrap
                            color: "#a3aba8"; font.pixelSize: 12
                        }
                    }
                }
                MouseArea {
                    id: cardArea
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: page.toggle(card.modelData.id)
                }
            }
        }
    }

    Repeater {
        model: [ { key: "de", de: "Desktop-Umgebungen", en: "Desktop environments" },
                 { key: "tiling", de: "Fenstermanager: Kacheln", en: "Window managers: tiling" },
                 { key: "floating", de: "Fenstermanager: schwebende Fenster", en: "Window managers: floating windows" } ]
        ColumnLayout {
            id: group
            required property var modelData
            Layout.fillWidth: true
            spacing: 6
            VHeading { text: page.tr2(group.modelData) }
            Text {
                Layout.fillWidth: true
                visible: group.modelData.key === "de"
                wrapMode: Text.WordWrap
                color: "#a3aba8"; font.pixelSize: 13
                text: page.lang === "de" ? "Mit Vyrnix-Theme und Vyrnix-Shell, sonst so, wie das jeweilige Projekt es vorsieht."
                                         : "With the Vyrnix theme and shell, otherwise as intended by each project."
            }
            GridLayout {
                Layout.fillWidth: true
                columns: 3
                columnSpacing: 8
                rowSpacing: 6
                Repeater {
                    model: Data.data.groups[group.modelData.key]
                    VCheck {
                        required property var modelData
                        Layout.preferredWidth: 1
                        name: modelData.name
                        remark: ({ wayland: "Wayland", x11: "X11", both: "X11 + Wayland" })[modelData.display]
                        checked: page.sel[modelData.id] === true
                        onToggled: page.toggle(modelData.id)
                    }
                }
            }
        }
    }

    VHeading { text: page.lang === "de" ? "Ohne Desktop" : "Without a desktop" }
    VCheck {
        name: "Minimal"
        text: page.lang === "de" ? "Nur Grundsystem und Konsole, kein Anmeldebildschirm. Schließt alles andere aus."
                                 : "Only the base system and the console, no login screen. Excludes everything else."
        checked: page.sel.minimal === true
        onToggled: page.toggle("minimal")
    }
}
