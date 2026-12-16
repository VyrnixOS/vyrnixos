<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-langpacks

Finds the language packs that Arch offers for the installed programs (translations, manuals, dictionaries, text recognition, manual pages) in the language of the system and installs the missing ones. The packs come unchanged from the Arch repositories. It is a plain Bash program that needs only Arch's `base`, so it also runs in the live system and in a chroot.

## Use

| Command | What it does |
|---|---|
| `vyrnix-langpacks` | shows the language and every pack (installed or missing) |
| `vyrnix-langpacks --verbose` | also names programs for which Arch has no pack in this language |
| `vyrnix-langpacks --json` | the same as JSON, for the installer |
| `sudo vyrnix-langpacks --install` | installs the missing packs with `pacman -S --needed` |
| `vyrnix-langpacks --install --dry-run` | only prints the pacman command |
| `vyrnix-langpacks --hint` | prints only missing packs (used by the pacman hook) |
| `vyrnix-langpacks --orphans` | names packs whose program is gone or whose language is not set; removes nothing |
| `--root DIR` | works on the system mounted at `DIR` (tests, installer target) |

It runs in four ways:

1. as a command (above);
2. after every boot: `vyrnix-langpacks.timer` starts `vyrnix-langpacks.service` two minutes after the start, which installs what is missing. Without network it tries again at the next boot;
3. when the system language changes: `vyrnix-langpacks.path` watches `/etc/locale.conf` (`localectl set-locale` writes it) and starts the same service;
4. after a program with language packs was installed or updated, a pacman hook names missing packs and the command. A hook cannot install packages, because the pacman database is locked while it runs. Run the command, or wait for the next boot.

The service waits for a running pacman and for `vyrnix-hwdetect-firstboot`. Log: `journalctl -u vyrnix-langpacks`.

## Language

Read from `/etc/locale.conf`, the first one that is set: `LANGUAGE` (a list such as `de:en`, packs for every language in it), `LC_MESSAGES`, `LANG`. With `C` or `POSIX`, or without the file, nothing is installed. As in gettext, `LANGUAGE` does not count when the locale is `C`.

For `pt_BR` the Brazilian pack is taken, otherwise the Portuguese one, otherwise none. Names that Arch does not have are skipped.

## Tables

- [`families.tsv`](families.tsv): which program gets which family of packs, and why.
- [`codes.tsv`](codes.tsv): languages whose package name differs from the locale, for example `zh_TW` → `tesseract-data-chi_tra`.

To add a family, add a row to `families.tsv` and the program to the hook; the tests compare the two.

Left out on purpose: `qt5-translations` and `qt6-translations` (all languages in one package, every Qt program pulls them), `texlive-lang*` (typesetting in a language, not a translation of the program), `rhvoice-language-*` (voices, named in English words) and input methods.

## Leaving packs out

Packs that should never be installed or named go into `/etc/vyrnix/langpacks.ignore`, one shell pattern per line. The package does not ship this file.

```
# no GIMP manual, it needs 68 MB
gimp-help-*
```

## Good to know

- Packs are installed explicitly, not as dependencies: nothing depends on them, so `pacman -Qdtq` would call them orphans and a clean-up would remove them.
- Many packs depend on their program. `pacman -R thunderbird` therefore stops while `thunderbird-i18n-de` is installed; remove both together: `sudo pacman -R thunderbird thunderbird-i18n-de`.
- A pack you remove while its program stays comes back after the next boot. Put it into `langpacks.ignore`.
- It never loads new package lists (`pacman -Sy`), because that without a full update breaks an Arch system. If the server no longer has a version, run `sudo pacman -Syu` first.

## Tests

`tests/run-tests.sh` builds small systems (locale.conf, pacman database, one repository list) under a temporary directory and compares the missing packs. No root and no network needed.

## Undo

- `sudo systemctl mask --now vyrnix-langpacks.timer` switches the run after the boot off, `sudo systemctl mask --now vyrnix-langpacks.path` the run after a language change.
- `sudo pacman -R PACK` removes a pack; add it to `langpacks.ignore` so that it stays away.

## License

MIT (see `LICENSE`).
