// SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
// SPDX-License-Identifier: MIT

// Page "Software": purpose packages (vyrnix-meta). The result is a list of
// packages separated by commas.
import io.calamares.core 1.0
import io.calamares.ui 1.0
import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import "data.js" as Data

VPage {
    id: page
    title: ({ de: "Programme wählen", en: "Choose programs" })
    intro: ({ de: "Jedes Häkchen ist ein Paket mit Programmen für einen Zweck. Alles lässt sich später ergänzen oder entfernen.",
              en: "Every tick is a package of programs for one purpose. Everything can be added or removed later." })

    property bool minimal: false
    property var sel: {
        let s = {}
        for (const p of Data.data.software) if (p.state !== "off") s[p.id] = true
        return s
    }
    readonly property var offered: Data.data.software.filter(p => !minimal || p.minimal)

    function chosen(p) { return p.state === "fixed" || sel[p.id] === true }
    function store() {
        config.packageChoice = offered.filter(chosen).map(p => p.id).join(",")
    }
    function toggle(id) {
        let s = Object.assign({}, sel)
        if (s[id]) delete s[id]; else s[id] = true
        sel = s
        store()
    }
    function all(on) {
        let s = {}
        if (on) for (const p of Data.data.software) s[p.id] = true
        sel = s
        store()
    }
    function size(mib) {
        return mib >= 1024 ? (mib / 1024).toLocaleString(Qt.locale(page.lang), "f", 1) + " GB" : mib + " MB"
    }
    onActivated: {
        const m = Global.value("packagechooser_desktop") === "minimal"
        // "Minimal" starts without extras; coming back restores the suggestion
        if (m !== minimal) {
            let s = {}
            if (!m) for (const p of Data.data.software) if (p.state !== "off") s[p.id] = true
            minimal = m
            sel = s
        }
        store()
    }

    RowLayout {
        Layout.fillWidth: true
        Button {
            text: page.lang === "de" ? "Alles auswählen" : "Select all"
            onClicked: page.all(true)
        }
        Button {
            text: page.lang === "de" ? "Nichts auswählen" : "Select none"
            onClicked: page.all(false)
        }
        Item { Layout.fillWidth: true }
        Text {
            color: "#bcc2bd"; font.pixelSize: 13
            text: (page.lang === "de" ? "Download zusätzlich etwa " : "Additional download about ")
                  + page.size(page.offered.filter(page.chosen).reduce((n, p) => n + p.size, 0))
        }
    }
    Repeater {
        model: page.offered
        VCheck {
            required property var modelData
            name: page.tr2(modelData.name)
            text: page.tr2(modelData.text)
            fixed: modelData.state === "fixed"
            checked: page.chosen(modelData)
            remark: fixed ? (page.lang === "de" ? "immer dabei" : "always included") : page.size(modelData.size)
            warning: modelData.unfree === "" ? "" : (page.lang === "de" ? "enthält unfreie Software: " : "contains software that is not free: ") + modelData.unfree
            onToggled: page.toggle(modelData.id)
        }
    }
}
