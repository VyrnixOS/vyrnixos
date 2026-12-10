#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Make and check theme/vyrnix-code-theme (colour theme for Code - OSS).

  make   write package.json and themes/vyrnix-color-theme.json from palette.py
  check  the files in the repository are what `make` writes

Colour keys are the documented names of the VS Code theme colour reference
(workbench colours and TextMate scopes); all values come from tools/palette.py.
The mapping is our own; nothing is copied from another theme.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import P  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DST = ROOT / "theme/vyrnix-code-theme"
PKG = DST / "package.json"
THEME = DST / "themes/vyrnix-color-theme.json"


def c(name, alpha=None):
    """Palette colour by name, with an optional alpha byte (two hex digits)."""
    return P[name].lower() + (alpha or "")


def package():
    return {
        "name": "vyrnix-theme",
        "displayName": "Vyrnix",
        "description": "VyrnixOS colour theme",
        "version": "0.1.0",
        "publisher": "vyrnixos",
        "license": "MIT",
        "engines": {"vscode": "*"},
        "categories": ["Themes"],
        "contributes": {"themes": [{
            "id": "Vyrnix", "label": "Vyrnix", "uiTheme": "vs-dark",
            "path": "./themes/vyrnix-color-theme.json"}]},
        "repository": {"type": "git", "url": "https://git.vyrnixos.org/vyrnixos/vyrnixos.git"},
    }


def theme():
    bg_h, bg0, bg0s, bg1, bg2, bg3, bg4 = (c(n) for n in
                                           ("bg0_h", "bg0", "bg0_s", "bg1", "bg2", "bg3", "bg4"))
    gray, fg4, fg3, fg2, fg1, fg0 = (c(n) for n in ("gray", "fg4", "fg3", "fg2", "fg1", "fg0"))
    red, red_l = c("red"), c("red_l")
    colors = {
        # base
        "focusBorder": red, "foreground": fg2, "disabledForeground": gray,
        "descriptionForeground": fg4, "errorForeground": red_l, "icon.foreground": fg3,
        "widget.border": bg_h, "widget.shadow": c("bg0_h", "80"),
        "selection.background": c("bg3"), "textLink.foreground": c("blue_l"),
        "textLink.activeForeground": c("aqua_l"), "textSeparator.foreground": bg3,
        "textBlockQuote.background": bg0s, "textBlockQuote.border": bg4,
        "textCodeBlock.background": bg0s, "textPreformat.foreground": c("orange_l"),
        "textPreformat.background": bg1, "progressBar.background": red,
        # buttons, inputs, dropdowns
        "button.background": red, "button.foreground": fg0, "button.hoverBackground": red_l,
        "button.border": c("red", "00"),
        "button.secondaryBackground": bg2, "button.secondaryForeground": fg1,
        "button.secondaryHoverBackground": bg3,
        "checkbox.background": bg1, "checkbox.border": bg3, "checkbox.foreground": fg1,
        "dropdown.background": bg1, "dropdown.border": bg3, "dropdown.foreground": fg1,
        "dropdown.listBackground": bg0,
        "input.background": bg_h, "input.border": bg3, "input.foreground": fg1,
        "input.placeholderForeground": gray, "inputOption.activeBackground": c("red", "66"),
        "inputOption.activeBorder": red, "inputOption.activeForeground": fg0,
        "inputValidation.errorBackground": bg1, "inputValidation.errorBorder": red_l,
        "inputValidation.warningBackground": bg1, "inputValidation.warningBorder": c("yellow_l"),
        "inputValidation.infoBackground": bg1, "inputValidation.infoBorder": c("blue_l"),
        "badge.background": red, "badge.foreground": fg0,
        "scrollbar.shadow": c("bg0_h", "80"), "scrollbarSlider.background": c("bg4", "99"),
        "scrollbarSlider.hoverBackground": c("gray", "99"),
        "scrollbarSlider.activeBackground": c("gray", "cc"),
        "keybindingLabel.foreground": fg1, "keybindingLabel.background": bg1,
        "keybindingLabel.border": bg3, "keybindingLabel.bottomBorder": bg4,
        # lists and trees
        "list.activeSelectionBackground": c("red", "99"), "list.activeSelectionForeground": fg0,
        "list.inactiveSelectionBackground": bg2, "list.inactiveSelectionForeground": fg1,
        "list.hoverBackground": bg1, "list.focusOutline": red,
        "list.highlightForeground": red_l, "list.errorForeground": red_l,
        "list.warningForeground": c("yellow_l"), "tree.indentGuidesStroke": bg3,
        # window parts
        "titleBar.activeBackground": bg_h, "titleBar.activeForeground": fg2,
        "titleBar.inactiveBackground": bg_h, "titleBar.inactiveForeground": gray,
        "titleBar.border": bg_h,
        "activityBar.background": bg_h, "activityBar.foreground": fg1,
        "activityBar.inactiveForeground": gray, "activityBar.border": bg_h,
        "activityBar.activeBorder": red, "activityBarBadge.background": red,
        "activityBarBadge.foreground": fg0,
        "sideBar.background": bg0, "sideBar.foreground": fg2, "sideBar.border": bg_h,
        "sideBarTitle.foreground": fg1, "sideBarSectionHeader.background": bg0,
        "sideBarSectionHeader.foreground": fg1, "sideBarSectionHeader.border": bg1,
        "editorGroup.border": bg_h, "editorGroupHeader.tabsBackground": bg_h,
        "editorGroupHeader.tabsBorder": bg_h,
        "tab.activeBackground": bg0s, "tab.activeForeground": fg0, "tab.activeBorderTop": red,
        "tab.activeBorder": bg0s, "tab.inactiveBackground": bg_h, "tab.inactiveForeground": fg4,
        "tab.hoverBackground": bg1, "tab.border": bg_h,
        "tab.unfocusedActiveBorderTop": bg4, "tab.unfocusedActiveForeground": fg3,
        "breadcrumb.foreground": fg4, "breadcrumb.focusForeground": fg1,
        "breadcrumb.activeSelectionForeground": fg0, "breadcrumb.background": bg0s,
        "panel.background": bg0, "panel.border": bg1, "panelTitle.activeBorder": red,
        "panelTitle.activeForeground": fg1, "panelTitle.inactiveForeground": gray,
        "panelInput.border": bg3,
        "statusBar.background": bg_h, "statusBar.foreground": fg3, "statusBar.border": bg_h,
        "statusBar.noFolderBackground": bg_h, "statusBar.debuggingBackground": c("orange"),
        "statusBar.debuggingForeground": fg0, "statusBarItem.hoverBackground": bg2,
        "statusBarItem.remoteBackground": red, "statusBarItem.remoteForeground": fg0,
        "statusBarItem.prominentBackground": bg2,
        "menu.background": bg0, "menu.foreground": fg1, "menu.selectionBackground": c("red", "99"),
        "menu.selectionForeground": fg0, "menu.separatorBackground": bg3, "menu.border": bg_h,
        "quickInput.background": bg0, "quickInput.foreground": fg1,
        "quickInputTitle.background": bg1, "pickerGroup.border": bg3,
        "pickerGroup.foreground": red_l,
        "notifications.background": bg1, "notifications.foreground": fg1,
        "notifications.border": bg_h, "notificationCenterHeader.background": bg2,
        "notificationCenterHeader.foreground": fg1, "notificationsErrorIcon.foreground": red_l,
        "notificationsWarningIcon.foreground": c("yellow_l"),
        "notificationsInfoIcon.foreground": c("blue_l"),
        "editorWidget.background": bg0, "editorWidget.border": bg3,
        "editorHoverWidget.background": bg0, "editorHoverWidget.border": bg3,
        "editorSuggestWidget.background": bg0, "editorSuggestWidget.border": bg3,
        "editorSuggestWidget.selectedBackground": bg2,
        "editorSuggestWidget.highlightForeground": red_l,
        "debugToolBar.background": bg1, "settings.headerForeground": fg0,
        "settings.modifiedItemIndicator": red, "settings.dropdownBackground": bg1,
        "settings.dropdownBorder": bg3, "welcomePage.tileBackground": bg0s,
        "welcomePage.progress.foreground": red, "walkThrough.embeddedEditorBackground": bg_h,
        # editor
        "editor.background": bg0s, "editor.foreground": fg1,
        "editorLineNumber.foreground": bg4, "editorLineNumber.activeForeground": fg3,
        "editorCursor.foreground": red_l, "editor.selectionBackground": c("bg3", "cc"),
        "editor.inactiveSelectionBackground": c("bg3", "66"),
        "editor.selectionHighlightBackground": c("bg4", "66"),
        "editor.wordHighlightBackground": c("bg4", "55"),
        "editor.wordHighlightStrongBackground": c("bg4", "88"),
        "editor.findMatchBackground": c("yellow", "66"),
        "editor.findMatchHighlightBackground": c("yellow", "33"),
        "editor.findMatchBorder": c("yellow_l"),
        "editor.lineHighlightBackground": c("bg1", "99"), "editor.lineHighlightBorder": c("bg1", "00"),
        "editor.rangeHighlightBackground": c("bg2", "66"),
        "editorWhitespace.foreground": bg3, "editorIndentGuide.background1": bg2,
        "editorIndentGuide.activeBackground1": bg4, "editorRuler.foreground": bg2,
        "editorBracketMatch.background": c("bg4", "66"), "editorBracketMatch.border": gray,
        "editorBracketHighlight.foreground1": c("yellow_l"),
        "editorBracketHighlight.foreground2": c("purple_l"),
        "editorBracketHighlight.foreground3": c("blue_l"),
        "editorBracketHighlight.foreground4": c("aqua_l"),
        "editorBracketHighlight.foreground5": c("orange_l"),
        "editorBracketHighlight.foreground6": c("green_l"),
        "editorBracketHighlight.unexpectedBracket.foreground": red_l,
        "editorError.foreground": red_l, "editorWarning.foreground": c("yellow_l"),
        "editorInfo.foreground": c("blue_l"), "editorHint.foreground": c("aqua_l"),
        "editorLink.activeForeground": c("blue_l"), "editorCodeLens.foreground": gray,
        "editorGutter.background": bg0s, "editorGutter.addedBackground": c("green"),
        "editorGutter.modifiedBackground": c("blue"), "editorGutter.deletedBackground": red,
        "editorOverviewRuler.border": bg_h,
        "editorOverviewRuler.errorForeground": red_l,
        "editorOverviewRuler.warningForeground": c("yellow_l"),
        "editorOverviewRuler.modifiedForeground": c("blue"),
        "editorOverviewRuler.addedForeground": c("green"),
        "editorOverviewRuler.deletedForeground": red,
        "minimap.background": bg0s, "minimapSlider.background": c("bg4", "55"),
        "minimapSlider.hoverBackground": c("bg4", "88"),
        "peekView.border": red, "peekViewEditor.background": bg0,
        "peekViewResult.background": bg_h, "peekViewTitle.background": bg1,
        "peekViewEditor.matchHighlightBackground": c("yellow", "55"),
        "peekViewResult.matchHighlightBackground": c("yellow", "55"),
        "diffEditor.insertedTextBackground": c("green", "33"),
        "diffEditor.removedTextBackground": c("red", "33"),
        "diffEditor.insertedLineBackground": c("green", "1a"),
        "diffEditor.removedLineBackground": c("red", "1a"),
        "merge.currentHeaderBackground": c("aqua", "88"), "merge.currentContentBackground": c("aqua", "33"),
        "merge.incomingHeaderBackground": c("blue", "88"), "merge.incomingContentBackground": c("blue", "33"),
        # source control and file decorations
        "gitDecoration.addedResourceForeground": c("green_l"),
        "gitDecoration.modifiedResourceForeground": c("blue_l"),
        "gitDecoration.deletedResourceForeground": red_l,
        "gitDecoration.untrackedResourceForeground": c("aqua_l"),
        "gitDecoration.ignoredResourceForeground": bg4,
        "gitDecoration.conflictingResourceForeground": c("orange_l"),
        # integrated terminal: the same colours as foot (vyrnix-skel-common)
        "terminal.background": bg_h, "terminal.foreground": fg1,
        "terminalCursor.foreground": red_l, "terminal.selectionBackground": bg3,
        "terminal.tab.activeBorder": red,
        "terminal.ansiBlack": bg1, "terminal.ansiRed": red, "terminal.ansiGreen": c("green"),
        "terminal.ansiYellow": c("yellow"), "terminal.ansiBlue": c("blue"),
        "terminal.ansiMagenta": c("purple"), "terminal.ansiCyan": c("aqua"),
        "terminal.ansiWhite": fg4, "terminal.ansiBrightBlack": gray,
        "terminal.ansiBrightRed": red_l, "terminal.ansiBrightGreen": c("green_l"),
        "terminal.ansiBrightYellow": c("yellow_l"), "terminal.ansiBrightBlue": c("blue_l"),
        "terminal.ansiBrightMagenta": c("purple_l"), "terminal.ansiBrightCyan": c("aqua_l"),
        "terminal.ansiBrightWhite": fg1,
    }

    def tok(name, scope, color, style=None):
        s = {"foreground": color}
        if style:
            s["fontStyle"] = style
        return {"name": name, "scope": scope, "settings": s}

    tokens = [
        tok("Comments", ["comment", "punctuation.definition.comment"], gray, "italic"),
        tok("Strings", ["string", "string.quoted", "string.template"], c("green_l")),
        tok("Escapes and regular expressions",
            ["constant.character.escape", "string.regexp", "constant.other.placeholder"],
            c("orange_l")),
        tok("Numbers and constants",
            ["constant.numeric", "constant.language", "constant.character", "constant.other",
             "support.constant"], c("purple_l")),
        tok("Keywords and storage",
            ["keyword", "keyword.control", "storage", "storage.type", "storage.modifier"], red_l),
        tok("Operators and punctuation",
            ["keyword.operator", "punctuation", "meta.brace"], fg3),
        tok("Functions",
            ["entity.name.function", "support.function", "meta.function-call entity.name.function"],
            c("aqua_l")),
        tok("Types and classes",
            ["entity.name.type", "entity.name.class", "support.type", "support.class",
             "entity.other.inherited-class", "entity.name.namespace"], c("yellow_l")),
        tok("Variables", ["variable", "variable.other", "meta.definition.variable"], fg1),
        tok("Parameters", ["variable.parameter"], c("blue_l")),
        tok("Language variables", ["variable.language", "support.variable"], c("orange_l")),
        tok("Decorators and annotations",
            ["entity.name.function.decorator", "meta.decorator", "storage.type.annotation"],
            c("orange_l")),
        tok("Tags", ["entity.name.tag", "punctuation.definition.tag"], red_l),
        tok("Attributes", ["entity.other.attribute-name"], c("yellow_l")),
        tok("Keys", ["support.type.property-name", "meta.object-literal.key"], c("blue_l")),
        tok("Markup headings", ["markup.heading", "entity.name.section"], red_l, "bold"),
        tok("Markup bold", ["markup.bold"], fg0, "bold"),
        tok("Markup italic", ["markup.italic"], fg1, "italic"),
        tok("Markup links", ["markup.underline.link", "string.other.link"], c("blue_l")),
        tok("Markup code", ["markup.inline.raw", "markup.fenced_code", "markup.raw"], c("orange_l")),
        tok("Markup quotes", ["markup.quote"], fg4, "italic"),
        tok("Diff inserted", ["markup.inserted"], c("green_l")),
        tok("Diff deleted", ["markup.deleted"], red_l),
        tok("Diff changed", ["markup.changed"], c("blue_l")),
        tok("Invalid", ["invalid", "invalid.illegal"], red_l, "underline"),
    ]
    return {
        "$schema": "vscode://schemas/color-theme",
        "name": "Vyrnix",
        "type": "dark",
        "semanticHighlighting": True,
        "colors": colors,
        "semanticTokenColors": {
            "parameter": c("blue_l"), "property": fg1, "enumMember": c("purple_l"),
            "namespace": c("yellow_l"), "type": c("yellow_l"), "class": c("yellow_l"),
            "function": c("aqua_l"), "method": c("aqua_l"), "macro": c("orange_l"),
            "variable.readonly": c("purple_l"),
        },
        "tokenColors": tokens,
    }


def render(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def cmd_make():
    THEME.parent.mkdir(parents=True, exist_ok=True)
    for path, obj in ((PKG, package()), (THEME, theme())):
        path.write_text(render(obj))
        print(f"{path.relative_to(ROOT)}: written")


def cmd_check():
    bad = [str(p.relative_to(ROOT)) for p, obj in ((PKG, package()), (THEME, theme()))
           if not p.exists() or p.read_text() != render(obj)]
    if bad:
        print("not up to date (run tools/vyrnix_code.py make): " + ", ".join(bad))
        sys.exit(1)
    print("vyrnix-code-theme: package.json and colour theme match palette.py")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("make", "check"):
        sys.exit(__doc__)
    {"make": cmd_make, "check": cmd_check}[sys.argv[1]]()
