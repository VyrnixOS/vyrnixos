" SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
" SPDX-License-Identifier: MIT
"
" VyrnixOS default colour scheme for Vim (package vyrnix-vim-theme).
" Plugins load after the user's vimrc, so this only picks "vyrnix" when the
" user has not chosen a colour scheme. To keep Vim's own default, put
"   let g:vyrnix_no_colorscheme = 1
" into ~/.vimrc.
if exists('g:colors_name') || get(g:, 'vyrnix_no_colorscheme', 0) || &t_Co < 16
  finish
endif
colorscheme vyrnix
