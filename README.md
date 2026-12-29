<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# VyrnixOS

VyrnixOS (Vyrnix for short) is plain Arch Linux plus a small set of own
packages for pro audio, gaming, multimedia, video editing and programming.
Performance comes first.

- Arch packages are never changed, rebuilt or replaced; Vyrnix only adds
  configuration (as drop-in files), themes, tools and software Arch does not
  have.
- No AUR. Third-party software comes directly from its upstream project.
- No telemetry. Signed packages, HTTPS only.

Principles: [docs/projekt/principles.en.md](docs/projekt/principles.en.md)
(German: [grundsaetze.de.md](docs/projekt/grundsaetze.de.md)), also on
<https://vyrnixos.org/principles.html>.

## Contents

| Path | What |
|---|---|
| `packaging/` | PKGBUILDs of the Vyrnix packages |
| `theme/` | Vyrnix theme: GTK, icons (based on Papirus), Qt, KDE colours |
| `skel/common/` | settings shared by all window manager sessions (GTK, Qt, terminals, notifications) |
| `skel/sway/`, `skel/labwc/`, `skel/i3/`, `skel/openbox/` | Vyrnix configuration per window manager |
| `keyring/` | public package signing key for `vyrnix-keyring` |
| `tools/` | scripts that generate and check the theme |
| `docs/` | colour palette, logo, package signatures, principles |

## Package repository

Packages are published, signed, at <https://repo.vyrnixos.org>. Before you
trust the signing key, compare its full fingerprint as described on
<https://vyrnixos.org/signing-key.html>:

    43B7 0B58 8E1F FA77 65A7  1D80 A283 3707 06D1 A125

## Source

The public repository is <https://github.com/VyrnixOS/vyrnixos>;
development happens on our own Git server.
It is read-only for the public: there are no accounts to register, issues
or pull requests. Contact: vyrnixos@gmail.com.

## License

Own work is licensed under the MIT License, see [LICENSE](LICENSE).
Third-party parts keep their licenses (for example the icon theme based on
Papirus); every file carries an SPDX header or is covered by a `REUSE.toml`,
and all license texts are in [LICENSES/](LICENSES/). Checked with
[REUSE](https://reuse.software).
