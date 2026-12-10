# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# VyrnixOS interactive zsh configuration (package vyrnix-zsh).
# Sourced from ~/.zshrc. Everything here is a default: set your own values in
# ~/.zshrc after the source line or in ~/.zshrc.local, they win.
# No framework: plugins come as Arch packages, the rest is plain zsh.

[[ -o interactive ]] || return

typeset -g VYRNIX_ZSH_DIR=${${(%):-%x}:A:h}
# Arch installs zsh plugins here (zsh-autosuggestions, zsh-syntax-highlighting,
# zsh-history-substring-search).
: ${VYRNIX_ZSH_PLUGINS:=/usr/share/zsh/plugins}
: ${VYRNIX_ZSH_CACHE:=${XDG_CACHE_HOME:-$HOME/.cache}/zsh}
[[ -d $VYRNIX_ZSH_CACHE ]] || mkdir -p "$VYRNIX_ZSH_CACHE"

# --- PATH --------------------------------------------------------------------
typeset -U path PATH                       # no duplicate entries
path=("$HOME/.local/bin" $path)            # XDG user binaries
[[ -d $HOME/go/bin ]]     && path=("$HOME/go/bin" $path)
[[ -d $HOME/.cargo/bin ]] && path=("$HOME/.cargo/bin" $path)
export PATH

# --- Environment -------------------------------------------------------------
export EDITOR=${EDITOR:-vim}
export VISUAL=${VISUAL:-$EDITOR}
export PAGER=${PAGER:-less}
export LESS=${LESS:--R --mouse}            # colours and mouse wheel in less
export BAT_THEME=${BAT_THEME:-ansi}        # bat follows the terminal colours
(( $+commands[dircolors] )) && eval "$(dircolors -b)"   # LS_COLORS for ls and completion

# --- History -----------------------------------------------------------------
HISTFILE=${HISTFILE:-$HOME/.zsh_history}
(( HISTSIZE < 50000 )) && HISTSIZE=50000   # lines kept in memory
(( SAVEHIST < 10000 )) && SAVEHIST=10000   # lines kept in $HISTFILE
setopt extended_history       # store a timestamp with each command
setopt hist_expire_dups_first # drop duplicates first when the file is full
setopt hist_ignore_dups       # no consecutive duplicates
setopt hist_ignore_all_dups   # an older duplicate is removed
setopt hist_ignore_space      # a command starting with a space is not stored
setopt hist_reduce_blanks
setopt hist_verify            # show !! expansions before running them
setopt share_history          # all open shells share one history
alias history='fc -il 1'      # with yyyy-mm-dd timestamps

# --- Directories -------------------------------------------------------------
setopt auto_cd                # a directory name alone changes into it
setopt auto_pushd             # cd pushes onto the directory stack
setopt pushd_ignore_dups
setopt pushd_minus
alias -g ...='../..'
alias -g ....='../../..'
alias -g .....='../../../..'
alias -- -='cd -'
alias md='mkdir -p'
alias rd=rmdir
d() { (( $# )) && dirs "$@" || dirs -v | head -n 10 }   # recent directories

# --- General options ---------------------------------------------------------
setopt interactive_comments   # allow # comments on the command line
setopt long_list_jobs
setopt multios
setopt no_beep
setopt prompt_subst
unsetopt flow_control         # Ctrl+S/Ctrl+Q free for other uses

# --- Completion --------------------------------------------------------------
# zsh-completions installs into site-functions, already in $fpath.
# The dump is rebuilt once a day; in between compinit skips the security
# check of every completion file (-C), which saves most of its start time.
autoload -Uz compinit
() {
  local dump=$VYRNIX_ZSH_CACHE/zcompdump-$ZSH_VERSION
  if [[ -n $dump(#qN.mh-24) ]]; then
    compinit -C -d "$dump"
  else
    compinit -d "$dump"
  fi
}
zmodload -i zsh/complist
setopt auto_menu complete_in_word always_to_end
unsetopt menu_complete
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{[:lower:]}={[:upper:]}' 'r:|=*' 'l:|=* r:|=*'  # case-insensitive, then partial words
zstyle ':completion:*' special-dirs true
zstyle ':completion:*' list-colors ${(s.:.)LS_COLORS}
zstyle ':completion:*' use-cache yes
zstyle ':completion:*' cache-path "$VYRNIX_ZSH_CACHE/compcache"
zstyle ':completion:*:descriptions' format '%F{yellow}-- %d --%f'
zstyle ':completion:*:*:kill:*:processes' list-colors '=(#b) #([0-9]#) ([0-9a-z-]#)*=01;34=0=01'
zstyle ':completion:*:*:*:*:processes' command "ps -u $USERNAME -o pid,user,comm -w -w"
zstyle ':completion:*:cd:*' tag-order local-directories directory-stack path-directories
compdef _dirs d

# --- Key bindings (emacs mode) -----------------------------------------------
bindkey -e
autoload -Uz up-line-or-beginning-search down-line-or-beginning-search edit-command-line
zle -N up-line-or-beginning-search
zle -N down-line-or-beginning-search
zle -N edit-command-line
# Application mode makes $terminfo key codes valid while the line editor runs.
if (( ${+terminfo[smkx]} && ${+terminfo[rmkx]} )); then
  zle-line-init()   { echoti smkx }
  zle-line-finish() { echoti rmkx }
  zle -N zle-line-init
  zle -N zle-line-finish
fi
() {
  local k
  for k in kcuu1 '^[[A';  do [[ $k == k* ]] && k=${terminfo[$k]}; [[ -n $k ]] && bindkey "$k" up-line-or-beginning-search;   done
  for k in kcud1 '^[[B';  do [[ $k == k* ]] && k=${terminfo[$k]}; [[ -n $k ]] && bindkey "$k" down-line-or-beginning-search; done
  [[ -n ${terminfo[khome]} ]] && bindkey "${terminfo[khome]}" beginning-of-line
  [[ -n ${terminfo[kend]} ]]  && bindkey "${terminfo[kend]}"  end-of-line
  [[ -n ${terminfo[kdch1]} ]] && bindkey "${terminfo[kdch1]}" delete-char
  [[ -n ${terminfo[kcbt]} ]]  && bindkey "${terminfo[kcbt]}"  reverse-menu-complete   # Shift+Tab
  [[ -n ${terminfo[kpp]} ]]   && bindkey "${terminfo[kpp]}"   up-line-or-history      # Page Up
  [[ -n ${terminfo[knp]} ]]   && bindkey "${terminfo[knp]}"   down-line-or-history    # Page Down
}
bindkey '^[[3~'    delete-char
bindkey '^[[1;5C'  forward-word          # Ctrl+Right
bindkey '^[[1;5D'  backward-word         # Ctrl+Left
bindkey '^[[3;5~'  kill-word             # Ctrl+Delete
bindkey '^H'       backward-kill-word    # Ctrl+Backspace
bindkey '^?'       backward-delete-char
bindkey '^X^E'     edit-command-line     # edit the line in $EDITOR
bindkey -M menuselect '^O' accept-and-infer-next-history

# Esc Esc: put "sudo " in front of the current (or, if empty, the last) command.
_vyrnix_sudo_toggle() {
  [[ -z $BUFFER ]] && zle up-history
  if [[ $BUFFER == sudo\ * ]]; then
    BUFFER=${BUFFER#sudo }
  else
    BUFFER="sudo $BUFFER"
  fi
  CURSOR=$#BUFFER
}
zle -N _vyrnix_sudo_toggle
bindkey '\e\e' _vyrnix_sudo_toggle

# --- Auto-pairing of brackets and quotes -------------------------------------
# Typing ( [ { " ' also inserts the closing character, the cursor stays in
# between. Typing a closing character in front of the same one steps over it;
# Backspace in an empty pair deletes both. Plain insert (no pair) in front of a
# letter or digit, after a backslash, and for a quote directly after a letter
# (don't) or when the quotes before the cursor are not balanced.
# Pasted text is not affected (bracketed paste does not use these widgets).
# VYRNIX_AUTOPAIR=0 in ~/.zshrc before the source line turns it off.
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
  _vyrnix_pair_open() {
    local REPLY c=$KEYS quotes
    _vyrnix_pair_close_of $c
    if [[ $c == $REPLY ]]; then                     # quote
      if [[ ${RBUFFER[1]} == $c ]]; then            # step over the closing quote
        (( CURSOR++ )); return
      fi
      quotes=${LBUFFER//[^$c]/}
      if (( $#quotes % 2 )) || [[ ${LBUFFER[-1]} == [[:alnum:]] ]]; then
        zle .self-insert; return
      fi
    fi
    if [[ ${LBUFFER[-1]} == '\' || ${RBUFFER[1]} == [[:alnum:]] ]]; then
      zle .self-insert; return
    fi
    LBUFFER+=$c
    RBUFFER=$REPLY$RBUFFER
  }
  _vyrnix_pair_close() {
    if [[ ${RBUFFER[1]} == $KEYS ]]; then (( CURSOR++ )); else zle .self-insert; fi
  }
  _vyrnix_pair_delete() {
    local REPLY
    _vyrnix_pair_close_of "${LBUFFER[-1]}"
    [[ -n $REPLY && ${RBUFFER[1]} == $REPLY ]] && RBUFFER=${RBUFFER[2,-1]}
    zle .backward-delete-char
  }
  zle -N _vyrnix_pair_open
  zle -N _vyrnix_pair_close
  zle -N _vyrnix_pair_delete
  () {
    local k
    for k in '(' '[' '{' '"' "'"; do bindkey -M emacs "$k" _vyrnix_pair_open;  done
    for k in ')' ']' '}';         do bindkey -M emacs "$k" _vyrnix_pair_close; done
    bindkey -M emacs '^?' _vyrnix_pair_delete
  }
fi

# --- Colours for man pages ---------------------------------------------------
# Instead of Oh My Zsh's colored-man-pages: less termcap colours, only for man.
man() {
  LESS_TERMCAP_md=$'\e[1;31m' LESS_TERMCAP_me=$'\e[0m' \
  LESS_TERMCAP_us=$'\e[1;32m' LESS_TERMCAP_ue=$'\e[0m' \
  LESS_TERMCAP_so=$'\e[01;33m' LESS_TERMCAP_se=$'\e[0m' \
  GROFF_NO_SGR=1 command man "$@"
}

# --- Tools from Arch packages ------------------------------------------------
# fzf: Ctrl+R history, Ctrl+T files, Alt+C cd (files from the fzf package).
if [[ -r /usr/share/fzf/key-bindings.zsh ]]; then
  export FZF_DEFAULT_OPTS=${FZF_DEFAULT_OPTS:---height 40% --layout=reverse --border}
  export FZF_CTRL_T_OPTS=${FZF_CTRL_T_OPTS:-"--preview 'bat --color=always --style=numbers --line-range=:300 {} 2>/dev/null'"}
  export FZF_ALT_C_OPTS=${FZF_ALT_C_OPTS:-"--preview 'eza --tree --level=2 --color=always --icons {}'"}
  (( $+commands[fd] )) && export FZF_ALT_C_COMMAND=${FZF_ALT_C_COMMAND:-'fd --type d --hidden --exclude .git'}
  source /usr/share/fzf/key-bindings.zsh
  source /usr/share/fzf/completion.zsh
fi
(( $+commands[zoxide] )) && eval "$(zoxide init zsh)"      # z <part>: jump to a directory
(( $+commands[direnv] )) && eval "$(direnv hook zsh)"      # per-directory .envrc
# command-not-found: suggest the package that has the command (pkgfile).
[[ -r /usr/share/doc/pkgfile/command-not-found.zsh ]] && source /usr/share/doc/pkgfile/command-not-found.zsh

# --- Aliases -----------------------------------------------------------------
if (( $+commands[eza] )); then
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

# Git: the most used short forms, same names as in Oh My Zsh.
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
  (( $# )) || { print -u2 "usage: x <archive>..."; return 2 }
  for f in "$@"; do
    [[ -f $f ]] || { print -u2 "x: $f: no such file"; return 1 }
    case ${f:l} in
      *.tar*|*.tgz|*.tbz2|*.txz|*.tzst|*.zip|*.7z|*.rar|*.iso|*.cpio|*.deb|*.pkg.tar.*)
                 bsdtar -xvf "$f" ;;
      *.gz)      gunzip -k "$f" ;;
      *.bz2)     bunzip2 -k "$f" ;;
      *.xz)      unxz -k "$f" ;;
      *.zst)     unzstd "$f" ;;
      *.lz4)     unlz4 "$f" ;;
      *)         print -u2 "x: $f: unknown archive type"; return 1 ;;
    esac || return
  done
}
alias extract=x

# Copy to the Wayland clipboard (needs wl-clipboard).
copypath() { print -rn -- "${${1:-$PWD}:A}" | wl-copy && print "copied: ${${1:-$PWD}:A}" }
copyfile() { [[ -f $1 ]] && wl-copy < "$1" && print "copied contents of $1" }
# Ctrl+O: copy the current command line.
_vyrnix_copybuffer() { print -rn -- "$BUFFER" | wl-copy }
zle -N _vyrnix_copybuffer
bindkey '^O' _vyrnix_copybuffer

# --- Terminal integration ----------------------------------------------------
autoload -Uz add-zsh-hook
# Window title: "user@host: dir", while a command runs its name.
case $TERM in
  foot*|xterm*|alacritty*|kitty*|wezterm*|tmux*|screen*)
    _vyrnix_title_precmd()  { print -Pn '\e]2;%n@%m: %~\a' }
    _vyrnix_title_preexec() { print -rn -- $'\e]2;'"${1[1,80]//[^[:print:]]/}"$'\a' }
    add-zsh-hook precmd  _vyrnix_title_precmd
    add-zsh-hook preexec _vyrnix_title_preexec
    ;;
esac
# foot: prompt marks (OSC 133) to jump between prompts with Ctrl+Shift+Z/X.
if [[ $TERM == foot* ]]; then
  _vyrnix_osc133_precmd()  { print -Pn '\e]133;A\e\\' }
  _vyrnix_osc133_preexec() { print -n  '\e]133;C\e\\' }
  add-zsh-hook precmd  _vyrnix_osc133_precmd
  add-zsh-hook preexec _vyrnix_osc133_preexec
fi

# --- Prompt ------------------------------------------------------------------
# VYRNIX_PROMPT=agnoster (default) or none (keep your own PROMPT).
[[ ${VYRNIX_PROMPT:-agnoster} == agnoster ]] && source "$VYRNIX_ZSH_DIR/prompt-agnoster.zsh"

# --- Plugins from Arch packages (last) ----------------------------------------
# Order as the plugins require: syntax highlighting after all widgets are
# defined, history-substring-search after syntax highlighting.
ZSH_AUTOSUGGEST_STRATEGY=(history completion)
ZSH_AUTOSUGGEST_BUFFER_MAX_SIZE=20
_vyrnix_plugin() { [[ -r $VYRNIX_ZSH_PLUGINS/$1/$1.zsh ]] && source "$VYRNIX_ZSH_PLUGINS/$1/$1.zsh" }
_vyrnix_plugin zsh-autosuggestions
_vyrnix_plugin zsh-syntax-highlighting
if _vyrnix_plugin zsh-history-substring-search; then
  # Up/Down search the history for what is already typed.
  () {
    local k
    for k in kcuu1 '^[[A'; do [[ $k == k* ]] && k=${terminfo[$k]}; [[ -n $k ]] && bindkey "$k" history-substring-search-up;   done
    for k in kcud1 '^[[B'; do [[ $k == k* ]] && k=${terminfo[$k]}; [[ -n $k ]] && bindkey "$k" history-substring-search-down; done
  }
fi
unfunction _vyrnix_plugin
