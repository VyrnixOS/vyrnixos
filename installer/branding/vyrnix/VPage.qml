// SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
// SPDX-License-Identifier: MIT

// Frame of our own pages: title, sentence, scrolling content, language.
// Colours: tools/palette.py.
import io.calamares.core 1.0
import io.calamares.ui 1.0
import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Rectangle {
    id: page
    color: "#1f2728"
    // both are set by Calamares' QML view; the item fills it
    anchors.fill: parent

    property var title: ({ de: "", en: "" })
    property var intro: ({ de: "", en: "" })
    // "de" or "en"; other languages get the English texts and a note
    property string lang: "en"
    property bool otherLanguage: false
    default property alias content: column.data

    signal activated()

    function tr2(t) { return t === undefined ? "" : (t[lang] || t.en || "") }

    // Calamares calls this every time the page is shown
    function onActivate() {
        const l = Qt.locale().name.substring(0, 2)
        lang = l === "de" ? "de" : "en"
        otherLanguage = l !== "de" && l !== "en" && l !== "C"
        activated()
    }
    function onLeave() {}

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 22
        spacing: 8

        Rectangle {
            visible: page.otherLanguage
            Layout.fillWidth: true
            implicitHeight: note.implicitHeight + 14
            radius: 6
            color: "#313c3d"
            Text {
                id: note
                anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: 10 }
                wrapMode: Text.WordWrap
                color: "#e6b84a"
                font.pixelSize: 13
                text: "The information on this page is shown in English. The system will be set up in the language you chose."
            }
        }
        Text {
            text: page.tr2(page.title)
            color: "#f0eee2"
            font.pixelSize: 24
            font.weight: Font.DemiBold
        }
        Text {
            Layout.fillWidth: true
            text: page.tr2(page.intro)
            wrapMode: Text.WordWrap
            color: "#bcc2bd"
            font.pixelSize: 14
        }
        ScrollView {
            id: scroll
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.topMargin: 6
            contentWidth: availableWidth
            clip: true
            ColumnLayout {
                id: column
                width: scroll.availableWidth - 12
                spacing: 6
            }
        }
    }
}
