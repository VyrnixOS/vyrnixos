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
| `/etc/grub.d/01_vyrnix_boot_check` | shows the menu after a failed start |
| `/usr/share/grub/themes/vyrnix/` | theme |
| `/etc/mkinitcpio.conf.d/50-vyrnix-boot.conf`, `/usr/lib/initcpio/install/vyrnix-snapshot` | lets read-only snapshots start |
| `/usr/share/snapper/config-templates/vyrnix` | snapshots before and after pacman, none by the clock |
| `/usr/lib/systemd/zram-generator.conf.d/50-vyrnix.conf` | swap in RAM (zstd) |
| `/usr/bin/vyrnix-secureboot` | Secure Boot step by step |

Start a snapshot: press Esc while the computer starts, open "VyrnixOS
Snapshots". It runs with a layer in RAM, changes are gone after a restart. To
go back for good, start the snapshot and run `sudo vyrnix-rollback`.

Way back: `sudo pacman -R vyrnix-boot`, then `sudo mkinitcpio -P` and
`sudo grub-mkconfig -o /boot/grub/grub.cfg`.
