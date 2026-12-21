<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-bash

The bash setup of VyrnixOS: the same behaviour, keys, aliases and prompt as
[vyrnix-zsh](../zsh/README.md), written for bash. No framework, plain bash
in two files. Needs bash 5.3.

## Files

| Path | Purpose |
|---|---|
| `/usr/share/vyrnix-bash/vyrnix.bash` | the configuration, updated by pacman |
| `/usr/share/vyrnix-bash/prompt-agnoster.bash` | the prompt |
| `/usr/share/vyrnix-bash/bashrc` | template `~/.bashrc`: loads `vyrnix.bash`, then `~/.bashrc.local` |
| `/usr/share/vyrnix-bash/bash_profile` | template `~/.bash_profile`: loads `~/.bashrc` (the login screen starts the session) |
| `/usr/bin/vyrnix-bash-setup` | sets up a user (backs up the old `~/.bashrc`; `--chsh` makes bash the login shell) |
| `/usr/lib/systemd/system/timers.target.d/vyrnix-bash-pkgfile.conf` | keeps the pkgfile database current (command-not-found) |
| `/usr/lib/systemd/system/pkgfile-update.service.d/vyrnix-bash-pkgfile-retry.conf` | repeats the pkgfile update when the network is not up yet |

`/etc/skel/.bashrc` belongs to Arch's `bash` package and stays unchanged.
Every user, new or existing, runs `vyrnix-bash-setup` once. It replaces
`~/.bash_profile` only when there is none or it is Arch's unchanged default.
For the command-not-found hint run `sudo pkgfile --update` once.

## What it does

| Area | How |
|---|---|
| History | 50,000 lines, timestamps, shared between shells, no duplicates; `history` shows dates |
| Completion | bash-completion; case-insensitive, coloured; Tab lists and completes the common part, more Tabs cycle, Shift+Tab backwards |
| Keys | emacs mode; Home/End/Delete, Ctrl+arrows, Ctrl+Delete, Ctrl+Backspace, Shift+Tab; Ctrl+X Ctrl+E edits the line in `$EDITOR` |
| Up/Down | search the history for what is already typed |
| Esc Esc | put `sudo` in front of the command, or remove it |
| Brackets, quotes | `( [ { " '` insert the closing character too; typing it steps over, Backspace removes an empty pair; not in front of a word, after `\` or with an open quote |
| fzf | Ctrl+R history, Ctrl+T files (bat preview), Alt+C directories (eza preview) |
| Directories | `autocd`, directory stack (`d`, `cd -2`), `...` for `cd ../..`, `**` across directories, `z <part>` (zoxide) |
| Tools | direnv, command-not-found (pkgfile), coloured man pages |
| `ls` | eza with icons, Git status and directories first; `l`, `la`, `ll`, `lt` |
| Git | `g ga gaa gb gc gcm gco gsw gd gds gf gl gp gst gss glog glo grb gsta gstp` |
| Helpers | `x`/`extract` unpacks archives, `copypath`, `copyfile`, Ctrl+O copies the command line (wl-clipboard) |
| Terminal | window title (the command while it runs), prompt marks for foot (OSC 133: Ctrl+Shift+Z/X) |

## Differences to vyrnix-zsh

- **No suggestions and no syntax colours while typing.** zsh gets them from
  the Arch packages `zsh-autosuggestions` and `zsh-syntax-highlighting`.
  For bash this exists only outside the Arch repositories, so it is left out.
- **Completion:** Tab cycles through the candidates in the line; there is no
  menu to move through with the arrow keys.
- **Ctrl+X Ctrl+E** runs the edited line when the editor closes (bash), zsh
  puts it back into the line first.
- **History** is shared at every prompt (zsh: after every command); it costs
  about 2 ms per prompt with 10,000 lines.

## Prompt

The same segments as vyrnix-zsh, in the style of agnoster: ✘ error, ⚡ root,
⚙ background jobs, Python virtualenv, `user@host`, directory, Git (branch,
↱ ahead, ↰ behind, ± unstaged, ✚ staged, merge/rebase/bisect; green when
clean, yellow with changes). One `git status` call per prompt; branch and
virtualenv names are never run as code. It needs Powerline symbols, which
`ttf-nerd-fonts-symbols` provides through fontconfig.

Settings, in `~/.bashrc` before the `source` line:

```sh
VYRNIX_PROMPT=none              # keep your own PS1
VYRNIX_PROMPT_CONTEXT=remote    # user@host only over SSH, as root or with sudo
VYRNIX_PROMPT_DIR_BG=red        # colour of the directory segment
VYRNIX_PROMPT_GIT=0             # no Git segment
VYRNIX_AUTOPAIR=0               # no automatic closing brackets and quotes
```

`git config vyrnix.prompt false` turns the Git segment off for one repository.

## Own settings

Anything after the `source` line in `~/.bashrc` or in `~/.bashrc.local` wins
over the defaults (aliases, options, key bindings, `PS1`).

## Thanks

The prompt follows the design of agnoster's theme
(<https://gist.github.com/agnoster/3712874>). The selection of settings follows
what Oh My Zsh enables by default. No code from either is included.
