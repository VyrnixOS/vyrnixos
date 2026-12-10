" SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
" SPDX-License-Identifier: MIT
"
" Vyrnix: VyrnixOS colour scheme for Vim (package vyrnix-vim-theme).
" GUI colours (gvim, 'termguicolors') come from docs/projekt/vyrnix-farben.md.
" Terminal colours use the 16 ANSI colours, which foot on VyrnixOS already
" sets to the same palette, and the terminal's own background (NONE).
" ANSI: 0 bg1, 1 red, 2 green, 3 yellow, 4 blue, 5 purple, 6 aqua, 7 fg4,
"       8 gray, 9 red_l, 10 green_l, 11 yellow_l, 12 blue_l, 13 purple_l,
"       14 aqua_l, 15 fg1.

set background=dark
hi clear
let g:colors_name = 'vyrnix'

" name: [gui, cterm]; "ink" is bg0_h as text colour on a bright background
let s:p = {
      \ 'bg0_h': ['#141a1b', 'NONE'], 'ink': ['#141a1b', '0'], 'bg0': ['#1a2122', 'NONE'],
      \ 'bg1': ['#263031', '0'], 'bg2': ['#313c3d', '0'], 'bg3': ['#3d494a', '8'],
      \ 'bg4': ['#4a5758', '8'], 'gray': ['#7a8687', '8'], 'fg4': ['#a3aba8', '7'],
      \ 'fg1': ['#e2e2d6', '15'], 'fg0': ['#f0eee2', '15'],
      \ 'red': ['#ab2b28', '1'], 'red_l': ['#e0524d', '9'],
      \ 'orange_l': ['#e8874f', '9'], 'yellow': ['#c9952a', '3'],
      \ 'yellow_l': ['#e6b84a', '11'], 'green': ['#8a9a3c', '2'],
      \ 'green_l': ['#b0bf58', '10'], 'aqua_l': ['#82b896', '14'],
      \ 'blue': ['#3f7f8c', '4'], 'blue_l': ['#78aeb8', '12'],
      \ 'purple_l': ['#c48aa8', '13'], 'none': ['NONE', 'NONE'] }

" s:hi(group, foreground, background, attributes)
function! s:hi(group, fg, bg, ...) abort
  let l:a = a:0 ? a:1 : 'NONE'
  execute 'hi' a:group
        \ 'guifg=' . s:p[a:fg][0] 'guibg=' . s:p[a:bg][0] 'gui=' . l:a
        \ 'ctermfg=' . s:p[a:fg][1] 'ctermbg=' . s:p[a:bg][1] 'cterm=' . l:a
endfunction

" Window
call s:hi('Normal', 'fg1', 'bg0_h')
call s:hi('NonText', 'bg4', 'none')
call s:hi('EndOfBuffer', 'bg4', 'none')
call s:hi('SpecialKey', 'bg4', 'none')
call s:hi('LineNr', 'bg4', 'none')
call s:hi('CursorLineNr', 'yellow_l', 'none', 'bold')
call s:hi('CursorLine', 'none', 'bg1')
call s:hi('CursorColumn', 'none', 'bg1')
call s:hi('ColorColumn', 'none', 'bg1')
call s:hi('SignColumn', 'fg4', 'none')
call s:hi('FoldColumn', 'gray', 'none')
call s:hi('Folded', 'gray', 'bg1', 'italic')
call s:hi('VertSplit', 'bg3', 'none')
call s:hi('StatusLine', 'fg0', 'bg2', 'bold')
call s:hi('StatusLineNC', 'fg4', 'bg1')
call s:hi('StatusLineTerm', 'fg0', 'bg2', 'bold')
call s:hi('StatusLineTermNC', 'fg4', 'bg1')
call s:hi('TabLine', 'fg4', 'bg1')
call s:hi('TabLineFill', 'fg4', 'bg1')
call s:hi('TabLineSel', 'fg0', 'red', 'bold')
call s:hi('Pmenu', 'fg1', 'bg1')
call s:hi('PmenuSel', 'fg0', 'red', 'bold')
call s:hi('PmenuSbar', 'none', 'bg2')
call s:hi('PmenuThumb', 'none', 'gray')
call s:hi('WildMenu', 'fg0', 'red', 'bold')
call s:hi('Visual', 'none', 'bg3')
call s:hi('VisualNOS', 'none', 'bg3')
call s:hi('Search', 'ink', 'yellow_l')
call s:hi('IncSearch', 'ink', 'orange_l')
call s:hi('CurSearch', 'ink', 'orange_l')
call s:hi('MatchParen', 'yellow_l', 'bg3', 'bold')
call s:hi('QuickFixLine', 'none', 'bg2')
call s:hi('Directory', 'blue_l', 'none', 'bold')
call s:hi('Title', 'red_l', 'none', 'bold')
call s:hi('ErrorMsg', 'fg0', 'red', 'bold')
call s:hi('WarningMsg', 'yellow_l', 'none', 'bold')
call s:hi('MoreMsg', 'green_l', 'none', 'bold')
call s:hi('ModeMsg', 'yellow_l', 'none', 'bold')
call s:hi('Question', 'aqua_l', 'none', 'bold')
call s:hi('Conceal', 'blue_l', 'none')
call s:hi('ToolbarLine', 'none', 'bg1')
call s:hi('ToolbarButton', 'fg0', 'bg3', 'bold')

" Differences
call s:hi('DiffAdd', 'green_l', 'bg1')
call s:hi('DiffChange', 'blue_l', 'bg1')
call s:hi('DiffDelete', 'red_l', 'bg1')
call s:hi('DiffText', 'ink', 'blue_l')
call s:hi('Added', 'green_l', 'none')
call s:hi('Changed', 'blue_l', 'none')
call s:hi('Removed', 'red_l', 'none')

" Spelling: undercurl in the GUI, underline in the terminal
call s:hi('SpellBad', 'red_l', 'none', 'underline')
call s:hi('SpellCap', 'blue_l', 'none', 'underline')
call s:hi('SpellRare', 'purple_l', 'none', 'underline')
call s:hi('SpellLocal', 'aqua_l', 'none', 'underline')

" Syntax
call s:hi('Comment', 'gray', 'none', 'italic')
call s:hi('Constant', 'purple_l', 'none')
call s:hi('String', 'green_l', 'none')
call s:hi('Character', 'green_l', 'none')
call s:hi('Number', 'purple_l', 'none')
call s:hi('Boolean', 'purple_l', 'none')
call s:hi('Float', 'purple_l', 'none')
call s:hi('Identifier', 'blue_l', 'none')
call s:hi('Function', 'aqua_l', 'none')
call s:hi('Statement', 'red_l', 'none')
call s:hi('Conditional', 'red_l', 'none')
call s:hi('Repeat', 'red_l', 'none')
call s:hi('Label', 'red_l', 'none')
call s:hi('Operator', 'fg4', 'none')
call s:hi('Keyword', 'red_l', 'none')
call s:hi('Exception', 'red_l', 'none')
call s:hi('PreProc', 'orange_l', 'none')
call s:hi('Include', 'orange_l', 'none')
call s:hi('Define', 'orange_l', 'none')
call s:hi('Macro', 'orange_l', 'none')
call s:hi('PreCondit', 'orange_l', 'none')
call s:hi('Type', 'yellow_l', 'none')
call s:hi('StorageClass', 'orange_l', 'none')
call s:hi('Structure', 'yellow_l', 'none')
call s:hi('Typedef', 'yellow_l', 'none')
call s:hi('Special', 'orange_l', 'none')
call s:hi('SpecialChar', 'orange_l', 'none')
call s:hi('Tag', 'blue_l', 'none')
call s:hi('Delimiter', 'fg4', 'none')
call s:hi('SpecialComment', 'fg4', 'none', 'italic')
call s:hi('Debug', 'red_l', 'none')
call s:hi('Underlined', 'blue_l', 'none', 'underline')
call s:hi('Ignore', 'bg4', 'none')
call s:hi('Error', 'red_l', 'none', 'bold,underline')
call s:hi('Todo', 'ink', 'yellow_l', 'bold')

" Terminal window inside Vim: the same 16 colours as foot
let g:terminal_ansi_colors = [
      \ '#263031', '#ab2b28', '#8a9a3c', '#c9952a', '#3f7f8c', '#9a5b7e', '#4f8f6f', '#a3aba8',
      \ '#7a8687', '#e0524d', '#b0bf58', '#e6b84a', '#78aeb8', '#c48aa8', '#82b896', '#e2e2d6' ]

delfunction s:hi
unlet s:p
