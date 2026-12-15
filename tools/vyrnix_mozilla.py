#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Make and check the static VyrnixOS themes for Firefox and Thunderbird.

  make        write theme/vyrnix-firefox-theme/manifest.json and
              theme/vyrnix-thunderbird-theme/manifest.json from palette.py,
              and the policies.json of each theme that is listed already
  check       the files in the repository are what `make` writes
  zip OUTDIR  write vyrnix-firefox-theme-<version>.zip and
              vyrnix-thunderbird-theme-<version>.zip for the upload to
              addons.mozilla.org / addons.thunderbird.net (manifest.json
              only, fixed file time, so the same input gives the same file)

A static theme is a manifest.json with a "theme" key and nothing else
(MDN, manifest.json/theme). The colour keys are the documented names of
that page; all values come from tools/palette.py. Manifest version 2: valid
for themes in both programs; the add-on ID is set, as MDN recommends
(manifest.json/browser_specific_settings). Decision 2026-12-11 (order
"VyrnixOS-System", part F).

policies.json (package vyrnix-<program>-theme, /etc/<program>/policies/):
only ExtensionSettings for our theme, installation_mode normal_installed
(installed once, the user can disable it or pick another theme). Written
only for themes in POLICY, i.e. once they are listed on AMO / ATN.
"""
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import P  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
VERSION = "1.0.0"

# shared colours: window frame bg0_h, toolbars bg0, fields bg1, accent Vyrnix red
COLORS = {
    "frame": P["bg0_h"],
    "frame_inactive": P["bg0_h"],
    "tab_background_text": P["fg4"],
    "tab_selected": P["bg1"],
    "tab_text": P["fg0"],
    "tab_line": P["red_l"],
    "tab_loading": P["red_l"],
    "toolbar": P["bg0"],
    "toolbar_text": P["fg1"],
    "toolbar_top_separator": P["bg0_h"],
    "toolbar_bottom_separator": P["bg0_h"],
    "toolbar_vertical_separator": P["bg2"],
    "toolbar_field": P["bg1"],
    "toolbar_field_text": P["fg1"],
    "toolbar_field_border": P["bg2"],
    "toolbar_field_focus": P["bg1"],
    "toolbar_field_text_focus": P["fg0"],
    "toolbar_field_border_focus": P["red_l"],
    "toolbar_field_highlight": P["red"],
    "toolbar_field_highlight_text": P["fg0"],
    "button_background_hover": P["bg2"],
    "button_background_active": P["bg3"],
    "icons": P["fg2"],
    "icons_attention": P["red_l"],
    "popup": P["bg0_s"],
    "popup_text": P["fg1"],
    "popup_border": P["bg2"],
    "popup_highlight": P["bg2"],
    "popup_highlight_text": P["fg0"],
    "sidebar": P["bg0_s"],
    "sidebar_text": P["fg1"],
    "sidebar_border": P["bg0_h"],
    "sidebar_highlight": P["bg2"],
    "sidebar_highlight_text": P["fg0"],
    "ntp_background": P["bg0"],
    "ntp_card_background": P["bg1"],
    "ntp_text": P["fg1"],
}

THEMES = {
    "vyrnix-firefox-theme": {
        "id": "vyrnix-theme@vyrnixos.org",
        "program": "Firefox",
        # data_collection_permissions: required for new AMO submissions from
        # 2025-11-03 (MDN browser_specific_settings); a theme collects nothing
        "gecko_extra": {"strict_min_version": "140.0",
                        "data_collection_permissions": {"required": ["none"]}},
    },
    "vyrnix-thunderbird-theme": {
        "id": "vyrnix-thunderbird-theme@vyrnixos.org",
        "program": "Thunderbird",
        "gecko_extra": {"strict_min_version": "128.0"},
    },
}


# Themes listed on addons.mozilla.org (AMO, 2026-12-11, signed) and
# addons.thunderbird.net (ATN, 2026-12-15). ATN does not sign add-ons and
# Thunderbird does not ask for a signature (MOZ_REQUIRE_SIGNING false,
# xpinstall.signatures.required false by default); the file comes over HTTPS.
# Thunderbird 162 has the same policy code as Firefox and looks the ID up on
# ATN (extensions.getAddons.get.url). No install_url: since Firefox 153
# the policy installs an add-on hosted on addons.mozilla.org by its ID, and
# only when it is missing (firefox-admin-docs.mozilla.org, ExtensionSettings;
# Policies.sys.mjs of Firefox 162: installAddonFromRepository only without an
# existing add-on). With an install_url Firefox would download the file again
# at every start in profiles that got the theme another way, and drop it
# because the version is the same (PoliciesHelpers.sys.mjs). Updates come
# through the normal add-on update check of Firefox.
POLICY = {"vyrnix-firefox-theme", "vyrnix-thunderbird-theme"}


def policies(name):
    return {"policies": {"ExtensionSettings": {THEMES[name]["id"]: {
        "installation_mode": "normal_installed",
    }}}}


def manifest(name):
    t = THEMES[name]
    gecko = {"id": t["id"], **t["gecko_extra"]}
    return {
        "manifest_version": 2,
        "name": "Vyrnix",
        "version": VERSION,
        "description": f"Dark theme of VyrnixOS for {t['program']}: "
                       "VyrnixOS greys with the Vyrnix red accent.",
        "author": "The VyrnixOS Authors",
        "homepage_url": "https://vyrnixos.org",
        "browser_specific_settings": {"gecko": gecko},
        "theme": {
            "colors": {k: v.lower() for k, v in COLORS.items()},
            # dark menus and dialogs of the program; web pages keep their own choice
            "properties": {"color_scheme": "dark"},
        },
    }


def text(name):
    return json.dumps(manifest(name), indent=2) + "\n"


def files(name):
    """{path: content} of everything `make` writes for one theme."""
    d = ROOT / "theme" / name
    out = {d / "manifest.json": text(name)}
    if name in POLICY:
        out[d / "policies.json"] = json.dumps(policies(name), indent=2) + "\n"
    return out


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    bad = 0
    for name in THEMES:
        p = ROOT / "theme" / name / "manifest.json"
        if cmd == "make":
            for f, content in files(name).items():
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(content)
                print(f"wrote {f.relative_to(ROOT)}")
        elif cmd == "check":
            for f, content in files(name).items():
                if not f.exists() or f.read_text() != content:
                    print(f"{f.relative_to(ROOT)}: not what `tools/vyrnix_mozilla.py make` writes")
                    bad += 1
        elif cmd == "zip" and len(sys.argv) == 3:
            out = Path(sys.argv[2]) / f"{name}-{VERSION}.zip"
            out.parent.mkdir(parents=True, exist_ok=True)
            info = zipfile.ZipInfo("manifest.json", date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with zipfile.ZipFile(out, "w") as z:
                z.writestr(info, p.read_text())
            print(f"wrote {out}")
        else:
            print(__doc__)
            return 2
    if cmd == "check":
        print("Mozilla themes: OK" if not bad else f"Mozilla themes: {bad} out of date")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
