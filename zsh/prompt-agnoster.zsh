# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Powerline prompt in the style of agnoster (package vyrnix-zsh).
# Own implementation, modelled on the look of the agnoster theme
# (https://gist.github.com/agnoster/3712874); no code from Oh My Zsh.
# Segments, left to right, each shown only when it has something to say:
#   status   ✘ last command failed, ⚡ root, ⚙ background jobs
#   venv     active Python virtualenv
#   context  user@host
#   dir      current directory
#   git      branch (or ◈ tag / ➦ commit), ↱ ahead ↰ behind ⇅ both,
#            ± unstaged, ✚ staged, <B> bisect, >M< merge, >R> rebase;
#            green when clean, yellow when there are changes
# The prompt is built once per command in a precmd hook. Git costs one
# "git status" call (plus one "git describe" when HEAD is detached), where
# the original theme runs about seven git commands per prompt.
# Needs a font with Powerline symbols (ttf-nerd-fonts-symbols via fontconfig).
#
# Settings (in ~/.zshrc after sourcing vyrnix.zsh, or in ~/.zshrc.local):
#   VYRNIX_PROMPT_CONTEXT=always|remote  user@host always (default) or only
#                                        over SSH, as root or under sudo
#   VYRNIX_PROMPT_DIR_BG=blue            colour of the directory segment
#   VYRNIX_PROMPT_GIT=0                  no git segment (e.g. huge repos)
#   git config vyrnix.prompt false       no git segment in that repository

: ${VYRNIX_PROMPT_CONTEXT:=always}
: ${VYRNIX_PROMPT_DIR_BG:=blue}
: ${VYRNIX_PROMPT_GIT:=1}
typeset -g _vp_out _vp_bg

# Start a segment: background, foreground, text.
_vp_segment() {
  if [[ -n $_vp_bg && $1 != $_vp_bg ]]; then
    _vp_out+=" %K{$1}%F{$_vp_bg}"$'\ue0b0'"%F{$2} "
  else
    _vp_out+="%K{$1}%F{$2} "
  fi
  _vp_bg=$1
  _vp_out+=$3
}

_vp_git() {
  (( VYRNIX_PROMPT_GIT )) || return
  (( $+commands[git] )) || return
  local line ref oid head ahead=0 behind=0 staged=0 unstaged=0 untracked=0
  local -a lines
  lines=("${(@f)$(command git status --porcelain=v2 --branch --no-renames 2>/dev/null)}")
  [[ ${lines[1]} == '# branch.'* ]] || return     # not in a work tree
  [[ $(command git config --bool vyrnix.prompt 2>/dev/null) == false ]] && return
  for line in $lines; do
    case $line in
      '# branch.oid '*)  oid=${line#\# branch.oid } ;;
      '# branch.head '*) head=${line#\# branch.head } ;;
      '# branch.ab '*)   line=${line#\# branch.ab }; ahead=${${line%% *}#+}; behind=${${line##* }#-} ;;
      [12]' '*)          [[ ${line[3]} != . ]] && staged=1; [[ ${line[4]} != . ]] && unstaged=1 ;;
      'u '*)             unstaged=1 ;;
      '? '*)             untracked=1 ;;
    esac
  done
  local sym=$'\ue0a0'                             # branch symbol
  if [[ $head == '(detached)' ]]; then
    ref=$(command git describe --exact-match --tags HEAD 2>/dev/null)
    if [[ -n $ref ]]; then ref="◈ $ref"; else ref="➦ ${oid[1,7]}"; fi
  else
    (( ahead && behind )) && sym='⇅' || { (( ahead )) && sym='↱' } || { (( behind )) && sym='↰' }
    ref="$sym $head"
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
    _vp_segment yellow black "${ref//\%/%%}${flags:+ $flags}$mode"
  else
    _vp_segment green black "${ref//\%/%%}$mode"
  fi
}

_vp_precmd() {
  local ret=$? sym=''
  _vp_out='%f%b%k' _vp_bg=''
  (( ret )) && sym+='%F{red}✘'
  (( UID == 0 )) && sym+='%F{yellow}⚡'
  (( ${#jobstates} )) && sym+='%F{cyan}⚙'
  [[ -n $sym ]] && _vp_segment black default "$sym"
  [[ -n $VIRTUAL_ENV ]] && _vp_segment blue black "(${${VIRTUAL_ENV:t}//\%/%%})"
  if [[ $VYRNIX_PROMPT_CONTEXT == always || -n $SSH_CONNECTION || -n $SUDO_USER || UID -eq 0 ]]; then
    _vp_segment black default '%(!.%F{yellow}.)%n@%m'
  fi
  _vp_segment $VYRNIX_PROMPT_DIR_BG black '%~'
  _vp_git
  _vp_out+=" %k%F{$_vp_bg}"$'\ue0b0'"%f "
}

# PROMPT only names the variable: with prompt_subst its value is expanded
# once and never evaluated again, so a branch called "$(cmd)" stays text.
setopt prompt_subst
PROMPT='$_vp_out'
# First precmd hook, so it still sees the exit status of the last command.
precmd_functions=(_vp_precmd ${precmd_functions:#_vp_precmd})
VIRTUAL_ENV_DISABLE_PROMPT=1   # the venv segment replaces the "(venv)" prefix
