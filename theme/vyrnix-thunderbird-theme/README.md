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
- Thunderbird installs only signed themes. The theme is therefore uploaded to
  addons.thunderbird.net (ATN) and signed there;
  `tools/vyrnix_mozilla.py zip OUTDIR` writes the ZIP file for the upload.
- After the upload VyrnixOS installs it for every user with a policy in
  `/etc/thunderbird/policies/policies.json` (ExtensionSettings, installation mode
  `normal_installed`: installed once, users can switch to another theme).

## License

MIT, see `LICENSE`.
