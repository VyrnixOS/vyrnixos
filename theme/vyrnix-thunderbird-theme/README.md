<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-thunderbird-theme

Static VyrnixOS theme "Vyrnix" for Thunderbird: window frame, tabs, toolbars,
address field, menus and sidebar in the VyrnixOS greys, the Vyrnix red as
accent (selected tab line, focused field, highlights). Dark menus and
dialogs (`color_scheme: dark`); web pages keep their own choice.

- `manifest.json` is the whole theme. `tools/vyrnix_mozilla.py make`
  writes it from `tools/palette.py`; `tools/vyrnix_mozilla.py check` (run
  by `tools/check.py`) makes sure it matches. The colour keys are the
  documented names of MDN's `manifest.json/theme` page; the mapping is our
  own and copies no other theme.
- Add-on ID: `vyrnix-thunderbird-theme@vyrnixos.org`.
- The theme is listed on addons.thunderbird.net (ATN):
  <https://addons.thunderbird.net/thunderbird/addon/vyrnix/>.
  `tools/vyrnix_mozilla.py zip OUTDIR` writes the ZIP file for the upload.
  Unlike Firefox add-ons, the file carries no Mozilla signature: ATN does not
  sign, and Thunderbird does not ask for one. It is downloaded over HTTPS.
- `policies.json` (package `vyrnix-thunderbird-theme`, installed as
  `/etc/thunderbird/policies/policies.json`) holds only `ExtensionSettings`
  for this theme, installation mode `normal_installed`. When the theme is
  missing from a profile, Thunderbird installs it from ATN by its ID and
  makes it the active theme. Users can switch to another theme or disable it;
  only removing it is not offered while the policy is there. No other policy,
  nothing about telemetry or updates.
- Own policies: Thunderbird reads only one policies file. Add your own
  policies to this file; pacman keeps your changes on updates (`backup`; if
  our file changes as well, it is written next to yours as
  `policies.json.pacnew`).
- Way back: pick another theme in Thunderbird (Add-ons and Themes). Without
  the policy: the package is a dependency of `vyrnix-desktop-common`; on
  systems without that, `pacman -R vyrnix-thunderbird-theme`. The theme then
  stays in existing profiles and can be removed in Thunderbird.

## License

- `manifest.json`, the theme: CC-BY-NC-SA-3.0 (Creative Commons
  Attribution-NonCommercial-ShareAlike 3.0), the license it has on ATN;
  text in `LICENSES/CC-BY-NC-SA-3.0.txt` at the top of the repository.
- `policies.json`, this README and the tool that writes both files: MIT,
  see `LICENSE`.
