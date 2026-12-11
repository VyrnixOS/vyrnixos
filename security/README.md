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

## AppArmor

- Profiles: only those of Arch's `apparmor`, in the mode Arch ships them (enforce, complain or unconfined). No profile collection from elsewhere.
- No pop-ups: `aa-notify` is not started. Who wants a desktop message for each denial: `aa-notify -p -s 1 -w 60` in the session's autostart (needs the user in the group that can read the audit log, see `man aa-notify`).
- Status: `sudo aa-status`; denials: `journalctl -b | grep -i 'apparmor="DENIED"'`.
- Kernel: `cat /sys/kernel/security/lsm` must list `apparmor`. `linux-vyrnix` does that by itself. Arch's `linux` needs `lsm=landlock,lockdown,yama,integrity,apparmor,bpf` on the kernel command line: unified kernel images get it from `/etc/cmdline.d/40-vyrnix-security.conf` after `mkinitcpio -P`; boot entries of type 1 (systemd-boot `options`, GRUB `GRUB_CMDLINE_LINUX`) need it added by hand.

## Firewall (ufw)

- Rules: ufw's defaults from Arch, unchanged. Incoming connections are denied, outgoing allowed, answers to own connections pass. ufw's own base rules already let in DHCP, IPv6 neighbour discovery, multicast mDNS (UDP 5353, printers and scanners via Avahi) and UPnP discovery (UDP 1900). Printing with CUPS over IPP/IPPS needs no further rule: CUPS connects to the printer itself.
- One VyrnixOS exception, so that sane-airscan also finds scanners that only use WS-Discovery: multicast to UDP 3702, and answers from source port 3702 out of private and link-local networks (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16`, `fd00::/8`, `fe80::/10`) to the ephemeral ports 32768–60999 only. The rules carry the comment `vyrnix: WS-Discovery for sane-airscan` (`sudo ufw status verbose`); the reasons are in `vyrnix-ufw-enable`.
- Logging: ufw's default `low`: blocked packets are logged, at most 3 a minute with a burst of 10 (`-m limit`), so the journal does not fill up. Silence it with `ufw logging off`.
- Not switched on automatically when sshd is enabled (new SSH logins would be blocked) or when `nftables.service` or `iptables.service` load their own rules. The installation prints what to do.
- Programs that need incoming connections (Steam Remote Play, a torrent client, LAN games): `sudo ufw allow <port>/<tcp|udp>`; list with `sudo ufw status numbered`.

## Way back

- AppArmor off: `sudo systemctl mask apparmor.service`, then reboot (`systemctl disable` does not work: the link lies in `/usr/lib`, not in `/etc`). Undo with `systemctl unmask apparmor.service`. For Arch's `linux` remove `/etc/cmdline.d/40-vyrnix-security.conf` (then `mkinitcpio -P`) or the `lsm=` option from the boot entry.
- Single profile to complain mode: `sudo aa-complain /etc/apparmor.d/<profile>`; back: `sudo aa-enforce …`.
- Firewall off: `sudo ufw disable` (stays off, also after updates and reboots).
- Delete one rule: `sudo ufw status numbered`, then `sudo ufw delete <number>` (also for the WS-Discovery rules, if no scanner needs them).
- Remove the package: `sudo pacman -R vyrnix-security` (`vyrnix-base` depends on it, so only together with `-dd` or after leaving `vyrnix-base`). The links and the command line drop-in go with it; ufw keeps the state it had (switch it off first with `ufw disable` if wanted).
