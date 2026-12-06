<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Package signatures

All VyrnixOS packages and the repository database are signed with the VyrnixOS package signing key. pacman checks every signature and rejects anything that is not signed by this key.

- **Key:** VyrnixOS Package Signing <vyrnixos@gmail.com>
- **Fingerprint:** **43B7 0B58 8E1F FA77 65A7  1D80 A283 3707 06D1 A125**
- **Type:** Ed25519 primary key (certification only) with a separate Ed25519 signing subkey
- **Valid until:** 2028-12-05; it will be extended in time
- **Download:** [vyrnix-signing-key.asc](vyrnix-signing-key.asc)

Before you trust the key, compare the **complete** fingerprint. The same key is part of the package vyrnix-keyring.

The signing key only exists on the build machine of the project, the primary key is kept offline. If the key is ever extended, replaced or revoked, it will be announced on this page.
