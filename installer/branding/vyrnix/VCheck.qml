// SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
// SPDX-License-Identifier: MIT

// One choice: box (or circle), name, sentence, remark on the right.
import QtQuick
import QtQuick.Layouts

Rectangle {
    id: row
    property bool checked: false
    property bool fixed: false
    property bool round: false
    property string name: ""
    property string text: ""
    property string remark: ""
    property string warning: ""
    signal toggled()

    Layout.fillWidth: true
    Layout.alignment: Qt.AlignTop
    implicitHeight: Math.max(38, texts.implicitHeight + 14)
    radius: 6
    color: area.containsMouse && !fixed ? "#313c3d" : "#263031"
    border.width: activeFocus ? 2 : 1
    border.color: activeFocus ? "#e6b84a" : checked ? "#ab2b28" : "#3d494a"
    opacity: enabled ? 1 : 0.45
    // usable without a mouse and for screen readers
    activeFocusOnTab: !fixed
    Keys.onSpacePressed: if (!fixed) toggled()
    Accessible.role: round ? Accessible.RadioButton : Accessible.CheckBox
    Accessible.name: name + ". " + text
    Accessible.checked: checked

    RowLayout {
        anchors { fill: parent; leftMargin: 12; rightMargin: 12 }
        spacing: 12
        Rectangle {
            implicitWidth: 20; implicitHeight: 20
            radius: row.round ? 10 : 4
            color: row.checked ? (row.fixed ? "#4a5758" : "#ab2b28") : "#141a1b"
            border.color: row.checked ? color : "#7a8687"
            Text {
                anchors.centerIn: parent
                visible: row.checked
                text: row.round ? "●" : "✓"
                color: "#f0eee2"
                font.pixelSize: row.round ? 9 : 14
                font.bold: true
            }
        }
        ColumnLayout {
            id: texts
            Layout.fillWidth: true
            spacing: 1
            RowLayout {
                Layout.fillWidth: true
                spacing: 8
                Text { text: row.name; color: "#f0eee2"; font.pixelSize: 15; font.weight: Font.Medium }
                Text { visible: row.warning !== ""; text: row.warning; color: "#e8874f"; font.pixelSize: 12 }
                Item { Layout.fillWidth: true }     // keeps the name on the left
            }
            Text {
                visible: row.text !== ""
                Layout.fillWidth: true
                text: row.text; wrapMode: Text.WordWrap
                color: "#a3aba8"; font.pixelSize: 13
            }
        }
        Text { visible: row.remark !== ""; text: row.remark; color: "#a3aba8"; font.pixelSize: 13 }
    }
    MouseArea {
        id: area
        anchors.fill: parent
        hoverEnabled: true
        enabled: !row.fixed
        cursorShape: Qt.PointingHandCursor
        onClicked: row.toggled()
    }
}
