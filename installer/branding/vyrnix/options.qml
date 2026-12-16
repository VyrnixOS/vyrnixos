// SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
// SPDX-License-Identifier: MIT

// Page "System": shell, Secure Boot, detected hardware. The result is a list
// separated by commas: zsh or bash, secureboot.
import io.calamares.core 1.0
import io.calamares.ui 1.0
import QtQuick
import QtQuick.Layouts

VPage {
    id: page
    title: ({ de: "System", en: "System" })
    intro: ({ de: "Voreinstellungen, die für die meisten passen.", en: "Defaults that suit most people." })

    property string shell: "zsh"
    property bool secureBoot: false
    readonly property bool uefi: Global.value("firmwareType") === "efi"
    property var hardware: null

    function store() {
        config.packageChoice = shell + (secureBoot && uefi ? ",secureboot" : "")
    }
    // written by vyrnix-install before Calamares starts (vyrnix-hwdetect --json)
    function readHardware() {
        const x = new XMLHttpRequest()
        x.onreadystatechange = function() {
            if (x.readyState === XMLHttpRequest.DONE) {
                try { page.hardware = JSON.parse(x.responseText) } catch (e) { page.hardware = null }
            }
        }
        x.open("GET", "file:///run/vyrnix-installer/hardware.json")
        x.send()
    }
    onActivated: { store(); readHardware() }

    VHeading { Layout.topMargin: 0; text: page.lang === "de" ? "Shell für das Terminal" : "Shell for the terminal" }
    VCheck {
        round: true; name: "zsh"
        text: page.lang === "de" ? "Voreingestellt: Vorschläge beim Tippen, farbige Befehle, Git im Prompt." : "Default: suggestions while typing, coloured commands, Git in the prompt."
        checked: page.shell === "zsh"
        onToggled: { page.shell = "zsh"; page.store() }
    }
    VCheck {
        round: true; name: "bash"
        text: page.lang === "de" ? "Der Klassiker, genauso eingerichtet wie zsh." : "The classic, set up in the same way as zsh."
        checked: page.shell === "bash"
        onToggled: { page.shell = "bash"; page.store() }
    }

    VHeading { visible: page.uefi; text: "Secure Boot" }
    VCheck {
        visible: page.uefi
        name: page.lang === "de" ? "Secure Boot vorbereiten" : "Prepare Secure Boot"
        text: page.lang === "de" ? "Erzeugt eigene Schlüssel und signiert Kernel und Bootmenü. Einschalten kannst du es nach dem ersten Start, das Willkommensfenster hilft dabei. Dafür muss das TPM in der Firmware an sein."
                                 : "Makes your own keys and signs the kernel and the boot menu. You switch it on after the first start, the welcome window helps. The TPM must be switched on in the firmware."
        checked: page.secureBoot
        onToggled: { page.secureBoot = !page.secureBoot; page.store() }
    }

    VHeading { text: page.lang === "de" ? "Erkannte Hardware" : "Detected hardware" }
    Text {
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        lineHeight: 1.3
        color: "#bcc2bd"; font.pixelSize: 14
        text: {
            const h = page.hardware, de = page.lang === "de"
            if (!h) return de ? "Wird bei der Installation erkannt." : "Will be detected during the installation."
            let t = [ (de ? "Prozessor: " : "Processor: ") + h.cpu.model ]
            const vendors = { amd: "AMD", intel: "Intel", nvidia: "NVIDIA" }
            for (const g of h.gpus) t.push((de ? "Grafik: " : "Graphics: ") + (vendors[g.vendor] || g.vendor) + (g.gfx ? " (" + g.gfx + ")" : ""))
            if (h.modules.length) t.push((de ? "Passende Pakete, werden mitinstalliert: " : "Matching packages, installed as well: ") + h.modules.map(m => m.name).join(", "))
            for (const n of h.notes) t.push(n)
            return t.join("\n")
        }
    }
}
