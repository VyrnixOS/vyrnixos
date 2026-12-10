<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Use the repository

Every VyrnixOS package can be installed on a normal Arch Linux system from the signed repository `[vyrnix]`. Arch stays Arch: the repository only adds packages, it never replaces one from Arch.

> VyrnixOS is still being built. There is no installer yet. The packages run every day on the project's own machine, but they are new: try them on a system where a hiccup does not hurt, and tell us what you notice.

## Before you start

You need an up-to-date Arch Linux on x86-64 and sudo rights. All commands below are typed in a terminal. They change nothing until you run them.

## 1. Fetch the signing key and check it

pacman installs from `[vyrnix]` only what is signed with the VyrnixOS key. The key itself comes in the package `vyrnix-keyring` from the same repository, so the very first trust has to be set up by hand:

`curl -fsSLO https://vyrnixos.org/vyrnix-signing-key.asc`
`gpg --show-keys vyrnix-signing-key.asc`

Compare the **complete** fingerprint with this one:

**43B7 0B58 8E1F FA77 65A7  1D80 A283 3707 06D1 A125**

Check it through a second way as well, for example in the [keyring README of our source code](https://git.vyrnixos.org/vyrnixos/vyrnixos/src/branch/main/keyring/README.md) or on the page [Package signatures](/signing-key.html). If anything differs, stop here.

## 2. Trust the key in pacman

`sudo pacman-key --add vyrnix-signing-key.asc`
`sudo pacman-key --lsign-key 43B70B588E1FFA7765A71D80A283370706D1A125`

`--lsign-key` signs the key locally: from now on pacman accepts packages signed by it, on this machine only. If pacman has never set up its keyring (fresh chroot or container), run `sudo pacman-key --init` and `sudo pacman-key --populate archlinux` first.

## 3. Add the repository

Open `/etc/pacman.conf` with root rights (for example `sudo nano /etc/pacman.conf`) and add these three lines **at the end**, below `[core]`, `[extra]` and `[multilib]`:

`[vyrnix]`
`SigLevel = Required DatabaseRequired`
`Server = https://repo.vyrnixos.org/$repo/os/$arch`

The place matters: if a package name exists in Arch and in `[vyrnix]`, pacman takes the one from the repository listed first, so Arch always wins. `SigLevel = Required DatabaseRequired` means that every package and the repository database itself must carry a valid signature; otherwise pacman stops.

## 4. Install the keyring and packages

`sudo pacman -Syu vyrnix-keyring`

`vyrnix-keyring` keeps the key up to date: extensions, new subkeys and revocations arrive with normal updates. After that, install what you want to try, always together with a full update, because Arch does not support partial upgrades:

`sudo pacman -Syu vyrnix-zsh vyrnix-gtk-theme`

`pacman -Sl vyrnix` lists everything in the repository. What each package does and what it changes on your system is explained on its own page in the [package overview](/packages/index.html).

## Good to know

- **Kernels:** `linux-vyrnix` and `linux-vyrnix-v3` install next to Arch's kernel. Your boot loader needs an entry for them, set up just like for Arch's `linux`.
- **System name:** `vyrnix-base` makes the system call itself VyrnixOS in `/etc/os-release`. Arch's own files stay unchanged, and removing the package switches back.
- **Settings:** `vyrnix-settings` sets the system to performance, for example the CPU governor, also on battery. Every value is documented and can be overridden with a drop-in file.
- **No telemetry:** no package sends anything anywhere. The repository server keeps access logs with shortened IP addresses for 7 days, see the [privacy policy](/privacy.html).

## Removing it again

Remove the packages you installed with `sudo pacman -Rns <package>`, delete the three `[vyrnix]` lines from `/etc/pacman.conf` and finally remove the key:

`sudo pacman -Rns vyrnix-keyring`
`sudo pacman-key --delete 43B70B588E1FFA7765A71D80A283370706D1A125`
