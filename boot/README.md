<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-boot

Start-up of an installed VyrnixOS: GRUB look and menu, btrfs snapshots in the
menu, swap in RAM, Secure Boot with your own keys. Only drop-ins, no file of
Arch is changed. The installer sets everything up.

| File | Purpose |
|---|---|
| `/etc/default/grub.d/40-vyrnix-boot.cfg` | name, hidden menu (Esc or Shift), theme, other systems, snapshot menu |
| `/etc/default/grub.d/90-vyrnix-snapshots.cfg`, `/usr/lib/systemd/system/grub-btrfsd.service.d/10-vyrnix-boot.conf` | gives the snapshots the same kernel options as the system (encryption, layer in RAM) |
| `/etc/grub.d/01_vyrnix_boot_check` | shows the menu after a failed start |
| `/usr/share/grub/themes/vyrnix/` | theme |
| `/etc/mkinitcpio.conf.d/50-vyrnix-boot.conf`, `/usr/lib/initcpio/install/vyrnix-snapshot` | lets read-only snapshots start |
| `/usr/share/snapper/config-templates/vyrnix` | snapshots before and after pacman, none by the clock |
| `/usr/lib/systemd/zram-generator.conf.d/50-vyrnix.conf` | swap in RAM (zstd) |
| `/usr/bin/vyrnix-secureboot` | Secure Boot step by step |

Start a snapshot: press Esc while the computer starts, open "VyrnixOS
Snapshots". It runs with a layer in RAM, changes are gone after a restart. To
go back for good, start the snapshot and run `sudo vyrnix-rollback`.

At most 20 snapshots stay (10 pacman runs), plus the one of the installation.
When less than 10 % of the disk is free, the hourly clean-up deletes older ones
early, but never the last 4. The template only serves new installations; a
system installed before 0.1.1 gets the same with

    sudo snapper -c root set-config NUMBER_LIMIT=4-20 NUMBER_LIMIT_IMPORTANT=1-10 FREE_LIMIT=0.1

"quota not working" in the journal of snapper-cleanup is harmless: there are no
quota groups on purpose, they slow btrfs down. `vyrnix-rollback` keeps the
former system as `@old-DATE`; it is never deleted by itself and takes up space
until you delete it (the command is shown at the end of the rollback).

Way back: `sudo pacman -R vyrnix-boot`, then `sudo mkinitcpio -P` and
`sudo grub-mkconfig -o /boot/grub/grub.cfg`.
