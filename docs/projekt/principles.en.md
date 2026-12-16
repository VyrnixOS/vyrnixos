<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# The VyrnixOS Principles

**VyrnixOS**, or **Vyrnix** for short, is an independent distribution for creators, gamers and developers, built on an unchanged Arch Linux and set up for **pro audio, gaming, multimedia, video editing and programming**, with one clear goal: **performance**.

Vyrnix is not a fork and not a reinvention. Underneath runs Arch Linux exactly as Arch ships it; Vyrnix configures it thoughtfully and adds the things that make the difference on the desktop.

---

## Arch stays Arch

Underneath Vyrnix runs an unmodified Arch Linux. We do not modify, rebuild or replace Arch packages. Arch packages come exclusively from the official Arch repositories, and every Arch update reaches you exactly as Arch ships it.

What the Arch Wiki says applies to you too. A Vyrnix system is a complete Arch Linux at all times.

## We add, we don't replace

Vyrnix packages extend Arch Linux with configuration, sensible defaults, themes, tools, and software that is not available in the Arch repositories. Our settings live in their own clearly named files. We never overwrite Arch's files.

If Arch adopts a piece of software we have been packaging ourselves, we retire our package and the Arch package takes over.

We make one exception, openly: so that a system identifies itself as VyrnixOS, `vyrnix-base` points the link `/etc/os-release` to our identity file. Arch's own file stays unchanged, and removing `vyrnix-base` restores the Arch state.

## Straight from the source

Vyrnix packages are our own work. Software from other projects that Arch does not provide is taken directly from its official upstream source, the project's own Git repository or release, and packaged by us.

We do not take packages from the AUR, nor do we use AUR packages as a template. Every Vyrnix package can be traced back to its origin: source, version and checksum are recorded, and builds are made from fixed, reproducible states.

The AUR itself remains open to you, of course. What you install from it is your choice, and Vyrnix stays compatible with it.

## Performance you can measure

Performance comes first in Vyrnix: low audio latency, smooth gaming, a desktop that stays responsive under load. But an optimization only goes in if it **measurably** helps and keeps the system stable. Claims are no substitute for measurements, so we document our results.

## Secure by default

Vyrnix packages are signed and delivered over encrypted HTTPS connections only. A fresh system exposes no services nobody needs.

**Vyrnix collects no data. No telemetry, no statistics, no phoning home.**

## Your language, everywhere

You set the language once for the whole system. Every program for which Arch has language packs then gets the matching ones: translation, help, dictionaries, text recognition and manual pages. They come unchanged from the Arch repositories.

## Open and transparent

Everything Vyrnix sets up on your system is documented, and every setting comes with a reason. All source code is open for anyone to read. You should always be able to understand what happens on your machine, and to change it.

## Respect for the work of others

Vyrnix stands on the shoulders of many projects, Arch Linux first and foremost. We fully respect the copyrights, licenses and trademarks of others. Every package credits its third-party sources and ships the corresponding license texts.

## Free licenses

- Our own work (programs, configuration, package definitions, scripts and designs) is released under the **MIT License**.
- Software from other projects keeps **its original license**, even inside a Vyrnix package. When a package contains both, it names both.

Every file carries a machine-readable license notice following the REUSE specification.

## Simple, clear, well documented

Vyrnix follows **the Arch Way**: simplicity, transparency, closeness to upstream. Add a touch of **BSD spirit**: clean structure, thorough documentation, and configuration you can read and understand.

---

*VyrnixOS is an independent project and is not officially affiliated with Arch Linux. "Arch Linux" is a trademark of its respective owners.*
