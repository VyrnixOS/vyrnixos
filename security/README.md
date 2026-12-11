<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-security

AppArmor and a firewall on every VyrnixOS from the start, installed by the package `vyrnix-security`, which `vyrnix-base` pulls in. Both come from Arch unchanged: the profiles and tools of Arch's `apparmor`, the rules of Arch's `ufw`. VyrnixOS only switches them on. No Arch file is changed by the package; `ufw enable` itself records the switch in `/etc/ufw/ufw.conf`, as it does on every Arch system.

| File | Installed as | What |
|---|---|---|
| `40-vyrnix-security.cmdline` | `/etc/cmdline.d/40-vyrnix-security.conf` | `lsm=` with AppArmor for Arch's fallback kernel `linux` (unified kernel images); `linux-vyrnix` has the same list built in |
| (link) | `/usr/lib/systemd/system/sysinit.target.wants/apparmor.service` | loads Arch's AppArmor profiles at boot |
| (link) | `/usr/lib/systemd/system/multi-user.target.wants/ufw.service` | loads the ufw rules at boot, if ufw is on |
| `vyrnix-ufw-enable` | `/usr/lib/vyrnix-security/` | switches ufw on once at installation (not on updates) |
| `vyrnix-ufw-firstboot.service` | `/usr/lib/systemd/system/` | does the same at the first boot when the package was installed in a chroot |
| (link, made by the install script) | `/etc/apparmor.d/disable/tar` | switches Arch's profile for GNU tar off, once (see below) |

## AppArmor

- Profiles: only those of Arch's `apparmor`, in the mode Arch ships them (enforce, complain or unconfined). No profile collection from elsewhere.
- One exception: the profile of GNU tar (`/etc/apparmor.d/tar`) is switched off at installation (and once on the update from 0.1.0), the way `aa-disable` does it: a link in `/etc/apparmor.d/disable/`, which `apparmor_parser` skips. The profile allows every file access (`file rwl /**`) and only limits the network, but it made `tar -cf /dev/null /usr/include` 31 % slower (test laptop, 202 → 265 ms). The link is not a package file: whoever wants the profile runs `sudo aa-enforce /etc/apparmor.d/tar`, and updates leave it that way. `bsdtar` (used by `makepkg` and `pacman`) has no profile.
- No pop-ups: `aa-notify` is not started. Who wants a desktop message for each denial: `aa-notify -p -s 1 -w 60` in the session's autostart (needs the user in the group that can read the audit log, see `man aa-notify`).
- Status: `sudo aa-status`; denials: `journalctl -b | grep -i 'apparmor="DENIED"'`.
- Kernel: `cat /sys/kernel/security/lsm` must list `apparmor`. `linux-vyrnix` does that by itself. Arch's `linux` needs `lsm=landlock,lockdown,yama,integrity,apparmor,bpf` on the kernel command line: unified kernel images get it from `/etc/cmdline.d/40-vyrnix-security.conf` after `mkinitcpio -P`; boot entries of type 1 (systemd-boot `options`, GRUB `GRUB_CMDLINE_LINUX`) need it added by hand.

## Firewall (ufw)

- Rules: ufw's defaults from Arch, unchanged. Incoming connections are denied, outgoing allowed, answers to own connections pass. ufw's own base rules already let in DHCP, IPv6 neighbour discovery, multicast mDNS (UDP 5353, printers and scanners via Avahi) and UPnP discovery (UDP 1900). Printing with CUPS over IPP/IPPS needs no further rule: CUPS connects to the printer itself.
- One VyrnixOS exception, so that sane-airscan also finds scanners that only use WS-Discovery: multicast to UDP 3702, and answers from source port 3702 out of private and link-local networks (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16`, `fd00::/8`, `fe80::/10`) to the ephemeral ports 32768–60999 only. Answers from global IPv6 addresses stay blocked on purpose: a rule for them would have to admit source port 3702 from the whole internet, as the provider's prefix changes. Scanners are still found over IPv4, ULA or link-local addresses. The rules carry the comment `vyrnix: WS-Discovery for sane-airscan` (`sudo ufw status verbose`); the reasons are in `vyrnix-ufw-enable`.
- Logging: ufw's default `low`: blocked packets are logged, at most 3 a minute with a burst of 10 (`-m limit`), so the journal does not fill up. Silence it with `ufw logging off`.
- Not switched on automatically when sshd is enabled (new SSH logins would be blocked) or when `nftables.service` or `iptables.service` load their own rules. The installation prints what to do.
- Programs that need incoming connections (Steam Remote Play, a torrent client, LAN games): `sudo ufw allow <port>/<tcp|udp>`; list with `sudo ufw status numbered`.

## Way back

- AppArmor off: `sudo systemctl mask apparmor.service`, then reboot (`systemctl disable` does not work: the link lies in `/usr/lib`, not in `/etc`). Undo with `systemctl unmask apparmor.service`. For Arch's `linux` remove `/etc/cmdline.d/40-vyrnix-security.conf` (then `mkinitcpio -P`) or the `lsm=` option from the boot entry.
- tar profile back on: `sudo aa-enforce /etc/apparmor.d/tar` (removes the link and loads the profile).
- Single profile to complain mode: `sudo aa-complain /etc/apparmor.d/<profile>`; back: `sudo aa-enforce …`.
- Firewall off: `sudo ufw disable` (stays off, also after updates and reboots).
- Delete one rule: `sudo ufw status numbered`, then `sudo ufw delete <number>` (also for the WS-Discovery rules, if no scanner needs them).
- Remove the package: `sudo pacman -R vyrnix-security` (`vyrnix-base` depends on it, so only together with `-dd` or after leaving `vyrnix-base`). The links and the command line drop-in go with it, so does the tar link (the tar profile is active again from the next boot); ufw keeps the state it had (switch it off first with `ufw disable` if wanted).
