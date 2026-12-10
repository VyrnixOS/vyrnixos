<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-vim-theme

VyrnixOS colour scheme "vyrnix" for Vim (Arch package `vim`).

- `colors/vyrnix.vim` goes to `/usr/share/vim/vimfiles/colors/`, the
  system-wide runtime folder Arch's Vim reads (`archlinux.vim`). GUI colours
  (gvim, `termguicolors`) are VyrnixOS palette colours. In the terminal it
  uses the 16 ANSI colours, which foot on VyrnixOS already sets to the same
  palette, and the terminal's own background, so it also works without
  `termguicolors`. Vim's terminal window gets the foot colours too.
- `plugin/vyrnix-colorscheme.vim` goes to `/usr/share/vim/vimfiles/plugin/`.
  Plugins load after the user's vimrc, so it picks `vyrnix` only when no
  colour scheme was chosen. Vim's `/etc/vimrc` stays Arch's file.

To keep Vim's own default colours, put `let g:vyrnix_no_colorscheme = 1`
into `~/.vimrc`. A `colorscheme` line in `~/.vimrc` always wins.

## License

MIT, see `LICENSE`.
