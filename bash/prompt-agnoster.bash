# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Powerline prompt in the style of agnoster (package vyrnix-bash).
# The same prompt as in vyrnix-zsh, written for bash. Own implementation,
# modelled on the look of the agnoster theme
# (https://gist.github.com/agnoster/3712874); no code from Oh My Zsh.
# Segments, left to right, each shown only when it has something to say:
#   status   ✘ last command failed, ⚡ root, ⚙ background jobs
#   venv     active Python virtualenv
#   context  user@host
#   dir      current directory
#   git      branch (or ◈ tag / ➦ commit), ↱ ahead ↰ behind ⇅ both,
#            ± unstaged, ✚ staged, <B> bisect, >M< merge, >R> rebase;
#            green when clean, yellow when there are changes
# PS1 is built once per command by _vp_build (called from _vyrnix_precmd).
# Git costs one "git status" call (plus one "git describe" when HEAD is
# detached). Branch and virtualenv names are only referenced as variables in
# PS1, so a branch called "$(cmd)" stays text and is never run.
# Needs a font with Powerline symbols (ttf-nerd-fonts-symbols via fontconfig).
#
# Settings (in ~/.bashrc after sourcing vyrnix.bash, or in ~/.bashrc.local):
#   VYRNIX_PROMPT_CONTEXT=always|remote  user@host always (default) or only
#                                        over SSH, as root or under sudo
#   VYRNIX_PROMPT_DIR_BG=blue            colour of the directory segment
#                                        (name or 0-255)
#   VYRNIX_PROMPT_GIT=0                  no git segment (e.g. huge repos)
#   git config vyrnix.prompt false       no git segment in that repository

: "${VYRNIX_PROMPT_CONTEXT:=always}"
: "${VYRNIX_PROMPT_DIR_BG:=blue}"
: "${VYRNIX_PROMPT_GIT:=1}"
_vp_out='' _vp_bg='' _vp_ref='' _vp_venv=''
_vp_sep=$'\xee\x82\xb0'      # U+E0B0 Powerline arrow
_vp_branch=$'\xee\x82\xa0'   # U+E0A0 Powerline branch symbol

# _vp_sgr fg|bg <colour>: REPLY = SGR parameters for a colour name or 0-255.
_vp_sgr() {
  local base=3
  [[ $1 == bg ]] && base=4
  case $2 in
    black) REPLY=${base}0 ;;  red)     REPLY=${base}1 ;;
    green) REPLY=${base}2 ;;  yellow)  REPLY=${base}3 ;;
    blue)  REPLY=${base}4 ;;  magenta) REPLY=${base}5 ;;
    cyan)  REPLY=${base}6 ;;  white)   REPLY=${base}7 ;;
    default) REPLY=${base}9 ;;
    *) if [[ $2 =~ ^[0-9]+$ ]] && (( $2 < 256 )); then REPLY="${base}8;5;$2"; else REPLY=${base}9; fi ;;
  esac
}
_vp_fg() { local REPLY; _vp_sgr fg "$1"; _vp_esc="\[\e[${REPLY}m\]"; }

# Start a segment: background, foreground, text.
_vp_segment() {
  local REPLY bg fg
  _vp_sgr bg "$1"; bg=$REPLY
  _vp_sgr fg "$2"; fg=$REPLY
  if [[ -n $_vp_bg && $1 != "$_vp_bg" ]]; then
    _vp_sgr fg "$_vp_bg"
    _vp_out+=" \[\e[${bg}m\e[${REPLY}m\]$_vp_sep\[\e[${fg}m\] "
  else
    _vp_out+="\[\e[${bg}m\e[${fg}m\] "
  fi
  _vp_bg=$1
  _vp_out+=$3
}

_vp_git() {
  (( VYRNIX_PROMPT_GIT )) || return
  hash git 2>/dev/null || return
  local out line oid='' head='' ahead=0 behind=0 staged=0 unstaged=0 untracked=0 sym
  out=$(command git status --porcelain=v2 --branch --no-renames 2>/dev/null) || return
  [[ $out == '# branch.'* ]] || return            # not in a work tree
  [[ $(command git config --bool vyrnix.prompt 2>/dev/null) == false ]] && return
  while IFS= read -r line; do
    case $line in
      '# branch.oid '*)  oid=${line#\# branch.oid } ;;
      '# branch.head '*) head=${line#\# branch.head } ;;
      '# branch.ab '*)   line=${line#\# branch.ab }
                         ahead=${line%% *}; ahead=${ahead#+}
                         behind=${line##* }; behind=${behind#-} ;;
      [12]' '*)          [[ ${line:2:1} != . ]] && staged=1
                         [[ ${line:3:1} != . ]] && unstaged=1 ;;
      'u '*)             unstaged=1 ;;
      '? '*)             untracked=1 ;;
    esac
  done <<<"$out"
  if [[ $head == '(detached)' ]]; then
    _vp_ref=$(command git describe --exact-match --tags HEAD 2>/dev/null)
    if [[ -n $_vp_ref ]]; then _vp_ref="◈ $_vp_ref"; else _vp_ref="➦ ${oid:0:7}"; fi
  else
    sym=$_vp_branch
    if (( ahead && behind )); then sym='⇅'
    elif (( ahead )); then sym='↱'
    elif (( behind )); then sym='↰'
    fi
    _vp_ref="$sym $head"
  fi
  local flags='' mode='' gitdir
  (( unstaged )) && flags+='±'
  (( staged )) && flags+='✚'
  gitdir=$(command git rev-parse --git-dir 2>/dev/null)
  if   [[ -e $gitdir/BISECT_LOG ]]; then mode=' <B>'
  elif [[ -e $gitdir/MERGE_HEAD ]]; then mode=' >M<'
  elif [[ -d $gitdir/rebase-merge || -d $gitdir/rebase-apply ]]; then mode=' >R>'
  fi
  if (( staged || unstaged || untracked )); then
    _vp_segment yellow black "\${_vp_ref}${flags:+ $flags}$mode"
  else
    _vp_segment green black "\${_vp_ref}$mode"
  fi
}

# _vp_build <exit status of the last command>: sets PS1.
_vp_build() {
  local sym='' _vp_esc jobs
  _vp_out='\[\e[0m\]' _vp_bg='' _vp_ref='' _vp_venv=''
  if (( $1 )); then _vp_fg red; sym+="$_vp_esc✘"; fi
  if (( EUID == 0 )); then _vp_fg yellow; sym+="$_vp_esc⚡"; fi
  jobs=${ jobs -p; }
  if [[ -n $jobs ]]; then _vp_fg cyan; sym+="$_vp_esc⚙"; fi
  [[ -n $sym ]] && _vp_segment black default "$sym"
  if [[ -n $VIRTUAL_ENV ]]; then
    _vp_venv="(${VIRTUAL_ENV##*/})"
    _vp_segment blue black '${_vp_venv}'
  fi
  if [[ $VYRNIX_PROMPT_CONTEXT == always || -n $SSH_CONNECTION || -n $SUDO_USER ]] || (( EUID == 0 )); then
    if (( EUID == 0 )); then _vp_fg yellow; else _vp_esc=''; fi
    _vp_segment black default "$_vp_esc\\u@\\h"
  fi
  _vp_segment "$VYRNIX_PROMPT_DIR_BG" black '\w'
  _vp_git
  local REPLY
  _vp_sgr fg "$_vp_bg"
  PS1="$_vp_out \[\e[49m\e[${REPLY}m\]$_vp_sep\[\e[39m\] "
}

shopt -s promptvars            # needed for the ${_vp_ref} references in PS1
VIRTUAL_ENV_DISABLE_PROMPT=1   # the venv segment replaces the "(venv)" prefix
