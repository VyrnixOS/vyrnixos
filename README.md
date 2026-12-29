<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# VyrnixOS

**A complete Linux distribution for pro audio, gaming, multimedia, video
editing and programming, built on an unchanged Arch Linux base.**

[Download](https://vyrnixos.org/download.html) ·
[Picture tour](https://vyrnixos.org/tour.html) ·
[What is VyrnixOS?](https://vyrnixos.org/what-is-vyrnixos.html) ·
[Roadmap](https://vyrnixos.org/roadmap.html) ·
[Deutsch](https://vyrnixos.de)

[![VyrnixOS with labwc: system information in the terminal, a red audio waveform as wallpaper](https://vyrnixos.org/img/tour/labwc-terminal-en.webp)](https://vyrnixos.org/tour.html)

## What you get

- **Live system and installer.** Try it from a USB stick, then install with a
  graphical installer in English or German: btrfs with snapshots you can boot
  and roll back to, encryption with one tick, optional Secure Boot with your
  own keys.
- **Our own kernel.** `linux-vyrnix` with the BORE scheduler and a short list
  of patches, each one [documented](packaging/linux-vyrnix/PATCHES.md).
- **One look everywhere.** sway, labwc, i3 and Openbox share one design and
  the same keys. All 16 desktop environments in Arch, from GNOME to Xfce, and
  more than 20 further window managers start in the Vyrnix design too; their
  layout and functions stay as their developers made them.
- **Everything for one kind of work with one package:** pro audio, gaming,
  emulation, multimedia, graphics and design, office, programming.
- **Hardware detection** that installs the matching drivers.
- **Safe from the start:** signed packages, firewall, AppArmor, no telemetry.

More than 100 packages of our own, all built from this repository.

## Measured, not promised

A setting only stays if it helps measurably, and we publish what did not work
as well. Two kernels on the same notebook (Ryzen 5 PRO 4650U), audio under
full load, 20 minutes per value (December 2026, Linux 7.3.7):

| | Arch `linux` | our kernel with BORE |
|---|---|---|
| Audio dropouts, buffer of 32 samples (0.67 ms) | 89 | **26** |
| Audio dropouts, buffer of 64 samples (1.33 ms) | 28 | **20** |
| Compiling a small kernel | 46.2 s | 46.6 s |
| SuperTuxKart, average | 113.4 FPS | 112.9 FPS |

So: fewer dropouts, no gain in raw speed. Method, limits and all other results:
[kernel tests](https://vyrnixos.org/posts/kernel-tests.html),
[audio under full load](https://vyrnixos.org/posts/audio-under-full-load.html),
[interrupt priority and buffer size](https://vyrnixos.org/posts/interrupt-priority-and-buffer-size.html).

## Principles

- **Arch stays Arch.** Arch's packages are never changed, rebuilt or replaced.
  They come from Arch's own repositories, with Arch's signatures.
- **Add, do not replace.** Our configuration lives in drop-in files.
- **Straight from upstream.** Third-party software is built from the source of
  its own project, with pinned versions and checksums.

All of them: [docs/projekt/principles.en.md](docs/projekt/principles.en.md)
(German: [grundsaetze.de.md](docs/projekt/grundsaetze.de.md)).

## Already on Arch?

You can use our packages there as well:
[Try VyrnixOS on Arch Linux](https://vyrnixos.org/posts/try-vyrnixos-on-arch.html).
Before you trust the signing key, compare its full fingerprint with
<https://vyrnixos.org/signing-key.html>:

    43B7 0B58 8E1F FA77 65A7  1D80 A283 3707 06D1 A125

## In this repository

| Path | What |
|---|---|
| `packaging/` | PKGBUILDs of all Vyrnix packages, kernel patches and configuration |
| `iso/`, `installer/`, `welcome/` | live system, installer and welcome window |
| `base/`, `boot/`, `settings/`, `security/` | base system, boot menu and snapshots, tuning, AppArmor and firewall |
| `hwdetect/`, `modules/`, `langpacks/` | hardware detection, driver modules, language packs |
| `theme/`, `backgrounds/`, `greeter/` | themes, wallpapers, login screen |
| `skel/`, `desktop/`, `bash/`, `zsh/` | window manager sessions, small programs, shells |
| `keyring/`, `mirrorlist/` | signing key and server list for pacman |
| `tools/`, `docs/` | scripts that generate and check all this; documentation |

## Who makes this, and how to reach us

One person decides, AI assistants plan and build:
[how we work](https://vyrnixos.org/posts/how-we-work.html).

Questions and ideas are welcome in
[Discussions](https://github.com/VyrnixOS/vyrnixos/discussions), bugs in the
[issues](https://github.com/VyrnixOS/vyrnixos/issues) or
[by mail](https://vyrnixos.org/report-a-bug.html). Security problems
please by mail only: vyrnixos@gmail.com. We do not take pull requests; changes
are made on our own Git server and published here.

## License

Our own work is under the MIT License, see [LICENSE](LICENSE). Third-party
parts keep their licenses (for example the icon theme based on Papirus). Every
file carries an SPDX header or is covered by a `REUSE.toml`; all texts are in
[LICENSES/](LICENSES/). Checked with [REUSE](https://reuse.software).

VyrnixOS is an independent project and not affiliated with Arch Linux.
