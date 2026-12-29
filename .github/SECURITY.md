<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Security

Please report security problems **by mail only**, not in issues,
discussions or anywhere else in public:

**vyrnixos@gmail.com**, with a subject that starts with "Security".

Helpful: the package and its version (`pacman -Q NAME`), what an attacker could
do, and the steps to reproduce it. Text and pictures only, please: we do not
run scripts or programs from mails.

## What happens next

1. These reports come first. You usually get an answer within a week. VyrnixOS
   is a private project, so we cannot guarantee it.
2. We reproduce the problem, fix it and publish new signed packages.
3. After that we describe it in public. Until then please keep it to yourself;
   we do the same. We never publish your name or address.

## Which versions get fixes

VyrnixOS is a rolling distribution: fixes go into the current packages in
<https://repo.vyrnixos.org>. Keep your system up to date with
`sudo pacman -Syu`. Older package versions and older ISO images get no fixes.

## Problems in Arch Linux packages

Almost all programs come unchanged from Arch Linux. If the problem is in one of
them, see <https://security.archlinux.org>. If you are not sure where it
belongs, write to us.

## Check what you download

Packages, package database and ISO images are signed:
<https://vyrnixos.org/signing-key.html>
