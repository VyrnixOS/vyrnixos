# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# VyrnixOS interactive bash configuration (package vyrnix-bash).
# The bash counterpart of vyrnix-zsh: same behaviour, keys, aliases and
# prompt, as far as bash allows (differences: README.md).
# Sourced from ~/.bashrc, after Arch's /etc/bash.bashrc (which already loads
# bash-completion and sets the window title). Everything here is a default:
# set your own values in ~/.bashrc after the source line or in
# ~/.bashrc.local, they win. Needs bash 5.3 (${ cmd; } without a subshell).

[[ $- == *i* ]] || return

VYRNIX_BASH_DIR=${BASH_SOURCE[0]%/*}

# --- PATH --------------------------------------------------------------------
_vyrnix_path_add() { [[ :$PATH: == *:"$1":* ]] || PATH=$1:$PATH; }
_vyrnix_path_add "$HOME/.local/bin"                    # XDG user binaries
[[ -d $HOME/go/bin ]]     && _vyrnix_path_add "$HOME/go/bin"
[[ -d $HOME/.cargo/bin ]] && _vyrnix_path_add "$HOME/.cargo/bin"
unset -f _vyrnix_path_add
export PATH

# --- Environment -------------------------------------------------------------
export EDITOR=${EDITOR:-vim}
export VISUAL=${VISUAL:-$EDITOR}
export PAGER=${PAGER:-less}
export LESS=${LESS:--R --mouse}            # colours and mouse wheel in less
export BAT_THEME=${BAT_THEME:-ansi}        # bat follows the terminal colours
command -v dircolors >/dev/null && eval "$(dircolors -b)"   # LS_COLORS for ls and completion

# --- History -----------------------------------------------------------------
HISTFILE=${HISTFILE:-$HOME/.bash_history}
(( ${HISTSIZE:-0} < 50000 )) && HISTSIZE=50000           # lines kept in memory
(( ${HISTFILESIZE:-0} < 10000 )) && HISTFILESIZE=10000   # lines kept in $HISTFILE
HISTTIMEFORMAT=${HISTTIMEFORMAT:-'%F %T  '}  # store a timestamp; history shows it
HISTCONTROL=ignoreboth:erasedups   # no duplicates, a command starting with a space is not stored
shopt -s histappend                # append, never overwrite the history file
shopt -s histverify                # show !! expansions before running them
shopt -s cmdhist                   # a multi-line command is one entry
# All open shells share one history: before every prompt the new lines are
# appended to the file and the list is read again, with the lines of the
# other shells. ("history -a; history -n" miscounts and misses lines.)
# Costs about 2 ms per prompt with 10,000 lines.
_vyrnix_history_sync() { history -a; history -c; history -r; }

# --- Directories -------------------------------------------------------------
shopt -s autocd                    # a directory name alone changes into it
shopt -s globstar                  # ** matches across directories, as in zsh
# Directory stack as with zsh's auto_pushd, pushd_ignore_dups, pushd_minus:
# every cd remembers the previous directory, `d` lists the stack, `cd -2`
# goes to entry 2. At most 20 entries, no duplicates.
_vyrnix_dirstack_add() {
  local i
  for (( i = ${#DIRSTACK[@]} - 1; i > 0; i-- )); do
    [[ ${DIRSTACK[i]} == "$1" || ${DIRSTACK[i]} == "$PWD" ]] && builtin popd -n "+$i" >/dev/null
  done
  builtin pushd -n "$1" >/dev/null
  (( ${#DIRSTACK[@]} > 20 )) && builtin popd -n -0 >/dev/null
  return 0
}
cd() {
  if [[ $# -eq 1 && $1 =~ ^-[1-9][0-9]*$ ]]; then
    local n=${1#-}
    (( n < ${#DIRSTACK[@]} )) || { echo "cd: no such entry in the directory stack: $1" >&2; return 1; }
    set -- "${DIRSTACK[n]/#\~/$HOME}"
  fi
  builtin cd "$@" || return
  [[ $OLDPWD != "$PWD" ]] && _vyrnix_dirstack_add "$OLDPWD"
  return 0
}
alias ...='cd ../..'
alias ....='cd ../../..'
alias .....='cd ../../../..'
alias -- -='cd -'
alias md='mkdir -p'
alias rd=rmdir
d() { if (( $# )); then dirs "$@"; else dirs -v | head -n 10; fi; }   # recent directories
complete -A directory d

# --- General options ---------------------------------------------------------
shopt -s checkwinsize              # LINES/COLUMNS follow the window size
bind 'set bell-style none'         # no beep
[[ -t 0 ]] && stty -ixon 2>/dev/null   # Ctrl+S/Ctrl+Q free for other uses

# --- Completion --------------------------------------------------------------
# bash-completion is loaded by /etc/bash.bashrc. Readline settings as close
# to vyrnix-zsh as bash gets: Tab lists the candidates and completes the
# common part, further Tabs cycle through them, Shift+Tab backwards.
bind 'set completion-ignore-case on'      # case-insensitive
bind 'set show-all-if-ambiguous on'       # list at the first Tab
bind 'set menu-complete-display-prefix on'
bind 'set colored-stats on'               # candidates in LS_COLORS
bind 'set colored-completion-prefix on'   # the typed part highlighted
bind 'set mark-symlinked-directories on'
bind 'TAB: menu-complete'
bind '"\e[Z": menu-complete-backward'     # Shift+Tab

# --- Key bindings (emacs mode) -----------------------------------------------
set -o emacs
# Up/Down search the history for what is already typed (anywhere in the line).
bind '"\e[A": history-substring-search-backward'
bind '"\eOA": history-substring-search-backward'
bind '"\e[B": history-substring-search-forward'
bind '"\eOB": history-substring-search-forward'
bind '"\e[H": beginning-of-line'      # Home
bind '"\eOH": beginning-of-line'
bind '"\e[F": end-of-line'            # End
bind '"\eOF": end-of-line'
bind '"\e[3~": delete-char'           # Delete
bind '"\e[1;5C": forward-word'        # Ctrl+Right
bind '"\e[1;5D": backward-word'       # Ctrl+Left
bind '"\e[3;5~": kill-word'           # Ctrl+Delete
bind '"\C-h": backward-kill-word'     # Ctrl+Backspace
bind '"\e[5~": previous-history'      # Page Up
bind '"\e[6~": next-history'          # Page Down
# Ctrl+X Ctrl+E edits the line in $EDITOR (bash default; runs it on save).

# Split the line at the cursor (READLINE_POINT counts characters, checked
# with bash 5.3 and umlauts). Sets _vl (left) and _vr (right).
_vyrnix_rl_split() {
  _vl=${READLINE_LINE:0:READLINE_POINT}
  _vr=${READLINE_LINE:READLINE_POINT}
}
_vyrnix_rl_set() {   # <left> <right>: new line, cursor between both
  READLINE_LINE=$1$2
  READLINE_POINT=${#1}
}

# Esc Esc: put "sudo " in front of the current (or, if empty, the last) command.
_vyrnix_sudo_toggle() {
  local line=$READLINE_LINE
  if [[ -z $line ]]; then
    line=$(fc -ln -1)
    line=${line#"${line%%[![:space:]]*}"}
  fi
  if [[ $line == 'sudo '* ]]; then line=${line#sudo }; else line="sudo $line"; fi
  _vyrnix_rl_set "$line" ''
}
bind -x '"\e\e": _vyrnix_sudo_toggle'

# --- Auto-pairing of brackets and quotes -------------------------------------
# Typing ( [ { " ' also inserts the closing character, the cursor stays in
# between. Typing a closing character in front of the same one steps over it;
# Backspace in an empty pair deletes both. Plain insert (no pair) in front of a
# letter or digit, after a backslash, and for a quote directly after a letter
# (don't) or when the quotes before the cursor are not balanced.
# Pasted text is not affected (bracketed paste does not use these keys).
# VYRNIX_AUTOPAIR=0 in ~/.bashrc before the source line turns it off.
if [[ ${VYRNIX_AUTOPAIR:-1} != 0 ]]; then
  _vyrnix_pair_close_of() {     # sets REPLY to the closing character of $1
    case $1 in
      '(') REPLY=')' ;;
      '[') REPLY=']' ;;
      '{') REPLY='}' ;;
      '"') REPLY='"' ;;
      "'") REPLY="'" ;;
      *)   REPLY= ;;
    esac
  }
  _vyrnix_pair_open() {         # $1: the typed character
    local REPLY _vl _vr c=$1 quotes
    _vyrnix_rl_split
    _vyrnix_pair_close_of "$c"
    if [[ $c == "$REPLY" ]]; then                   # quote
      if [[ ${_vr:0:1} == "$c" ]]; then             # step over the closing quote
        _vyrnix_rl_set "$_vl$c" "${_vr:1}"; return
      fi
      quotes=${_vl//[!$c]/}
      if (( ${#quotes} % 2 )) || [[ ${_vl: -1} == [[:alnum:]] ]]; then
        _vyrnix_rl_set "$_vl$c" "$_vr"; return
      fi
    fi
    if [[ ${_vl: -1} == '\' || ${_vr:0:1} == [[:alnum:]] ]]; then
      _vyrnix_rl_set "$_vl$c" "$_vr"; return
    fi
    _vyrnix_rl_set "$_vl$c" "$REPLY$_vr"
  }
  _vyrnix_pair_close() {        # $1: the typed character
    local _vl _vr
    _vyrnix_rl_split
    if [[ ${_vr:0:1} == "$1" ]]; then _vyrnix_rl_set "$_vl$1" "${_vr:1}"
    else _vyrnix_rl_set "$_vl$1" "$_vr"; fi
  }
  _vyrnix_pair_delete() {       # Backspace
    local REPLY _vl _vr
    _vyrnix_rl_split
    [[ -n $_vl ]] || return 0
    _vyrnix_pair_close_of "${_vl: -1}"
    [[ -n $REPLY && ${_vr:0:1} == "$REPLY" ]] && _vr=${_vr:1}
    _vyrnix_rl_set "${_vl%?}" "$_vr"
  }
  bind -m emacs -x '"(": _vyrnix_pair_open "("'
  bind -m emacs -x '"[": _vyrnix_pair_open "["'
  bind -m emacs -x '"{": _vyrnix_pair_open "{"'
  bind -m emacs -x '"\"": _vyrnix_pair_open "\""'
  bind -m emacs -x "\"'\": _vyrnix_pair_open \"'\""
  bind -m emacs -x '")": _vyrnix_pair_close ")"'
  bind -m emacs -x '"]": _vyrnix_pair_close "]"'
  bind -m emacs -x '"}": _vyrnix_pair_close "}"'
  bind -m emacs -x '"\C-?": _vyrnix_pair_delete'
  # Otherwise readline binds the terminal's erase key (Backspace) back to
  # its own function for every new line. Ctrl+W and Ctrl+U keep their
  # emacs-mode functions.
  bind 'set bind-tty-special-chars off'
fi

# --- Colours for man pages ---------------------------------------------------
# less termcap colours, only for man.
man() {
  LESS_TERMCAP_md=$'\e[1;31m' LESS_TERMCAP_me=$'\e[0m' \
  LESS_TERMCAP_us=$'\e[1;32m' LESS_TERMCAP_ue=$'\e[0m' \
  LESS_TERMCAP_so=$'\e[01;33m' LESS_TERMCAP_se=$'\e[0m' \
  GROFF_NO_SGR=1 command man "$@"
}

# --- Tools from Arch packages ------------------------------------------------
# fzf: Ctrl+R history, Ctrl+T files, Alt+C cd (files from the fzf package).
if [[ -r /usr/share/fzf/key-bindings.bash ]]; then
  export FZF_DEFAULT_OPTS=${FZF_DEFAULT_OPTS:---height 40% --layout=reverse --border}
  export FZF_CTRL_T_OPTS=${FZF_CTRL_T_OPTS:-"--preview 'bat --color=always --style=numbers --line-range=:300 {} 2>/dev/null'"}
  export FZF_ALT_C_OPTS=${FZF_ALT_C_OPTS:-"--preview 'eza --tree --level=2 --color=always --icons {}'"}
  command -v fd >/dev/null && export FZF_ALT_C_COMMAND=${FZF_ALT_C_COMMAND:-'fd --type d --hidden --exclude .git'}
  source /usr/share/fzf/key-bindings.bash
  source /usr/share/fzf/completion.bash
fi
command -v zoxide >/dev/null && eval "$(zoxide init bash)"   # z <part>: jump to a directory
command -v direnv >/dev/null && eval "$(direnv hook bash)"   # per-directory .envrc
# command-not-found: suggest the package that has the command (pkgfile).
[[ -r /usr/share/doc/pkgfile/command-not-found.bash ]] && source /usr/share/doc/pkgfile/command-not-found.bash

# --- Aliases -----------------------------------------------------------------
if command -v eza >/dev/null; then
  alias ls='eza -h --group-directories-first --git --icons=auto'
  alias la='ls -la'
  alias ll='ls -l'
  alias l='ls -la'
  alias lt='ls --tree --level=2'
else
  alias ls='ls --color=auto -h'
  alias la='ls -lA'
  alias ll='ls -l'
  alias l='ls -lA'
fi
alias grep='grep --color=auto'
alias diff='diff --color=auto'
alias ip='ip -color=auto'
alias rgi='rg -i'
alias bcat='bat --paging=never'   # cat with syntax highlighting

# Git: the most used short forms, same names as in vyrnix-zsh.
alias g='git'
alias ga='git add'
alias gaa='git add --all'
alias gb='git branch'
alias gc='git commit --verbose'
alias gcm='git commit --message'
alias gco='git checkout'
alias gsw='git switch'
alias gd='git diff'
alias gds='git diff --staged'
alias gf='git fetch'
alias gl='git pull'
alias gp='git push'
alias gst='git status'
alias gss='git status --short'
alias glog='git log --oneline --decorate --graph'
alias glo='git log --oneline --decorate'
alias grb='git rebase'
alias gsta='git stash push'
alias gstp='git stash pop'

# --- Small helpers -----------------------------------------------------------
# x <archive>...: unpack anything bsdtar (libarchive) or the usual tools know.
x() {
  local f
  (( $# )) || { echo "usage: x <archive>..." >&2; return 2; }
  for f in "$@"; do
    [[ -f $f ]] || { echo "x: $f: no such file" >&2; return 1; }
    case ${f,,} in
      *.tar*|*.tgz|*.tbz2|*.txz|*.tzst|*.zip|*.7z|*.rar|*.iso|*.cpio|*.deb)
                 bsdtar -xvf "$f" ;;
      *.gz)      gunzip -k "$f" ;;
      *.bz2)     bunzip2 -k "$f" ;;
      *.xz)      unxz -k "$f" ;;
      *.zst)     unzstd "$f" ;;
      *.lz4)     unlz4 "$f" ;;
      *)         echo "x: $f: unknown archive type" >&2; return 1 ;;
    esac || return
  done
}
alias extract=x

# Copy to the Wayland clipboard (needs wl-clipboard).
copypath() { local p; p=$(realpath -- "${1:-$PWD}") && printf %s "$p" | wl-copy && echo "copied: $p"; }
copyfile() { [[ -f $1 ]] && wl-copy < "$1" && echo "copied contents of $1"; }
# Ctrl+O: copy the current command line.
_vyrnix_copybuffer() { printf %s "$READLINE_LINE" | wl-copy; }
bind -x '"\C-o": _vyrnix_copybuffer'

# --- Terminal integration ----------------------------------------------------
# Window title "user@host:dir": set by /etc/bash.bashrc. While a command
# runs, its name (PS0 is printed after reading a command, before running it).
_vyrnix_preexec() {
  local cmd
  case $TERM in
    foot*|xterm*|alacritty*|kitty*|wezterm*|tmux*|screen*)
      cmd=${ HISTTIMEFORMAT='' fc -ln -1 2>/dev/null; }
      cmd=${cmd#"${cmd%%[![:space:]]*}"}
      cmd=${cmd:0:80}
      printf '\e]2;%s\a' "${cmd//[![:print:]]/}" ;;
  esac
  # foot: prompt marks (OSC 133) to jump between prompts with Ctrl+Shift+Z/X.
  [[ $TERM == foot* ]] && printf '\e]133;C\e\\'
  return 0
}
PS0='${ _vyrnix_preexec; }'

# Runs before every prompt; first in PROMPT_COMMAND so that the prompt still
# sees the exit status of the last command.
_vyrnix_precmd() {
  local ret=$?
  _vyrnix_history_sync
  [[ $TERM == foot* ]] && printf '\e]133;A\e\\'
  declare -F _vp_build >/dev/null && _vp_build "$ret"
  return "$ret"
}

# --- Prompt ------------------------------------------------------------------
# VYRNIX_PROMPT=agnoster (default) or none (keep your own PS1).
[[ ${VYRNIX_PROMPT:-agnoster} == agnoster ]] && source "$VYRNIX_BASH_DIR/prompt-agnoster.bash"

if [[ " ${PROMPT_COMMAND[*]} " != *" _vyrnix_precmd "* ]]; then
  PROMPT_COMMAND=(_vyrnix_precmd "${PROMPT_COMMAND[@]}")
fi
