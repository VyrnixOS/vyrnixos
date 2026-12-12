<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-firefox-theme

Static VyrnixOS theme "Vyrnix" for Firefox: window frame, tabs, toolbars,
address field, menus and sidebar in the VyrnixOS greys, the Vyrnix red as
accent (selected tab line, focused field, highlights). Dark menus and
dialogs (`color_scheme: dark`); web pages keep their own choice.

- `manifest.json` is the whole theme. `tools/vyrnix_mozilla.py make`
  writes it from `tools/palette.py`; `tools/vyrnix_mozilla.py check` (run
  by `tools/check.py`) makes sure it matches. The colour keys are the
  documented names of MDN's `manifest.json/theme` page; the mapping is our
  own and copies no other theme.
- Add-on ID: `vyrnix-theme@vyrnixos.org`.
- Firefox installs only signed themes. The theme is therefore uploaded to
  addons.mozilla.org (AMO), signed and listed there:
  <https://addons.mozilla.org/firefox/addon/vyrnixos-theme/>.
  `tools/vyrnix_mozilla.py zip OUTDIR` writes the ZIP file for the upload.
- `policies.json` (package `vyrnix-firefox-theme`, installed as
  `/etc/firefox/policies/policies.json`) holds only `ExtensionSettings` for
  this theme, installation mode `normal_installed`. When the theme is
  missing from a profile, Firefox installs it from AMO by its ID and makes
  it the active theme. Users can switch to another theme or disable it
  (Firefox keeps that choice); only removing it is not offered while the
  policy is there. No other policy, nothing about telemetry or updates.
  Firefox and Firefox Developer Edition both read this file (system
  directory `/etc/` plus the program name "Firefox" from `application.ini`).
- Own policies: Firefox reads only one policies file. If `/etc/firefox/
  policies/policies.json` exists, `distribution/policies.json` in the
  program folder is not read. Add your own policies to this file; pacman
  keeps your changes on updates (`backup`; if our file changes as well, it
  is written next to yours as `policies.json.pacnew`).
- Way back: pick another theme in Firefox (Add-ons and themes), it stays
  picked. Without the policy: the package is a dependency of
  `vyrnix-desktop-common`; on systems without that, `pacman -R
  vyrnix-firefox-theme`. The theme then stays in existing profiles and can
  be removed in Firefox.

## License

- `manifest.json`, the theme: CC-BY-NC-SA-4.0 (Creative Commons
  Attribution-NonCommercial-ShareAlike 4.0), the license it has on AMO;
  text in `LICENSES/CC-BY-NC-SA-4.0.txt` at the top of the repository.
- `policies.json`, this README and the tool that writes both files: MIT,
  see `LICENSE`.
