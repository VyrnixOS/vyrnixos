<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-zsh

The zsh setup of VyrnixOS: a fast, ready-to-use interactive shell without a
framework. Plugins are Arch packages, everything else is plain zsh in two
files. A powerline prompt in the style of agnoster is included.

## Files

| Path | Purpose |
|---|---|
| `/usr/share/vyrnix-zsh/vyrnix.zsh` | the configuration, updated by pacman |
| `/usr/share/vyrnix-zsh/prompt-agnoster.zsh` | the prompt |
| `/usr/share/vyrnix-zsh/zshrc`, `/etc/skel/.zshrc` | template `~/.zshrc`: loads `vyrnix.zsh`, then `~/.zshrc.local` |
| `/usr/share/vyrnix-zsh/zprofile`, `/etc/skel/.zprofile` | empty template for login shells (the login screen starts the session) |
| `/usr/bin/vyrnix-zsh-setup` | sets up an existing user (backs up the old `~/.zshrc`, offers `chsh`) |
| `/usr/lib/systemd/system/pkgfile-update.service.d/vyrnix-zsh-pkgfile-retry.conf` | repeats the pkgfile update when the network is not up yet |

New users get `.zshrc` and `.zprofile` from `/etc/skel`. Existing users run
`vyrnix-zsh-setup` once. For the command-not-found hint run
`sudo pkgfile --update` once; `pkgfile-update.timer` keeps it current.

## What it does

| Area | How |
|---|---|
| History | 50,000 lines, timestamps, shared between shells, no duplicates; `history` shows dates |
| Completion | menu selection, case-insensitive, coloured; dump in `~/.cache/zsh`, full check once a day |
| Keys | emacs mode; Home/End/Delete, Ctrl+arrows, Shift+Tab; Ctrl+X Ctrl+E edits the line in `$EDITOR` |
| Up/Down | search the history for what is already typed (zsh-history-substring-search) |
| Esc Esc | put `sudo` in front of the command, or remove it |
| Brackets, quotes | `( [ { " '` insert the closing character too; typing it steps over, Backspace removes an empty pair; not in front of a word, after `\` or with an open quote |
| Suggestions, colours | zsh-autosuggestions, zsh-syntax-highlighting |
| fzf | Ctrl+R history, Ctrl+T files (bat preview), Alt+C directories (eza preview) |
| Directories | `auto_cd`, directory stack (`d`, `cd -2`), `...` for `../..`, `z <part>` (zoxide) |
| Tools | direnv, command-not-found (pkgfile), coloured man pages |
| `ls` | eza with icons, Git status and directories first; `l`, `la`, `ll`, `lt` |
| Git | `g ga gaa gb gc gcm gco gsw gd gds gf gl gp gst gss glog glo grb gsta gstp` |
| Helpers | `x`/`extract` unpacks archives, `copypath`, `copyfile`, Ctrl+O copies the command line (wl-clipboard) |
| Terminal | window title, prompt marks for foot (OSC 133: Ctrl+Shift+Z/X) |

## Prompt

Segments in the style of agnoster, each only when needed: ✘ error, ⚡ root,
⚙ background jobs, Python virtualenv, `user@host`, directory, Git (branch,
↱ ahead, ↰ behind, ± unstaged, ✚ staged, merge/rebase/bisect; green when
clean, yellow with changes). It is an own implementation of that look: one
`git status` call per prompt, the prompt text is never evaluated as code.
It needs Powerline symbols, which `ttf-nerd-fonts-symbols` provides through
fontconfig.

Settings, in `~/.zshrc` before the `source` line:

```sh
VYRNIX_PROMPT=none              # keep your own PROMPT
VYRNIX_PROMPT_CONTEXT=remote    # user@host only over SSH, as root or with sudo
VYRNIX_PROMPT_DIR_BG=red        # colour of the directory segment
VYRNIX_PROMPT_GIT=0             # no Git segment
VYRNIX_AUTOPAIR=0               # no automatic closing brackets and quotes
```

`git config vyrnix.prompt false` turns the Git segment off for one repository.

## Own settings

Anything after the `source` line in `~/.zshrc` or in `~/.zshrc.local` wins
over the defaults (aliases, options, key bindings, `PROMPT`).

## Thanks

The prompt follows the design of agnoster's theme
(<https://gist.github.com/agnoster/3712874>). The selection of settings follows
what Oh My Zsh enables by default. No code from either is included.
