#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Pictures of the download page (work order 2026-12-17-iso-release, part 4):
# real screenshots of the published ISO in QEMU/KVM, taken with tools/iso-vm.py.
#
#   tools/download-shots.sh ISO live      boot menus, login, the four sessions
#   tools/download-shots.sh ISO sessions  only labwc, i3 and Openbox again
#   tools/download-shots.sh ISO de|en     installer in German or English, then
#                                         the first start of the installed system
#   tools/download-shots.sh convert       PNG -> WebP into web/common/img/download/
#
# "de" and "en" each install once (about 10 minutes, needs the internet) and
# may run at the same time. Every picture is taken at 1920x1080 (boot menus:
# what the firmware shows) and saved as PNG in ~/vyrnix-vm/shots/; "convert"
# makes WebP at most 1280 px wide, quality 82, with a .license file each;
# installer pictures are cut to the installer window, the welcome window to
# itself. For labwc, i3 and Openbox the login screen with the chosen session is
# kept in ~/vyrnix-vm/shots/proof/ (not published), as proof of the choice.
#
# No personal data: the machines get the CPU model "EPYC" instead of the
# host's, user and computer names are examples (Max Muster / Alex Example),
# the live user is "vyrnix". The clicks go to fixed screen positions of the
# ISO 2026.12.17; if a later ISO moves a button, look at the PNG files and
# adjust the positions below. Check every picture before publishing it.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
V=$ROOT/tools/iso-vm.py
RAW=$HOME/vyrnix-vm/shots
OUT=$ROOT/web/common/img/download
REF=$ROOT/tools/download-shots.ref
mkdir -p "$RAW"
vm=""

shot() { "$V" shot "$vm" "$RAW/$1.png" >/dev/null; echo "  $1"; }
click() { "$V" click "$vm" "$1" "$2"; sleep "${3:-2}"; }
key() { "$V" key "$vm" "$@"; }
boot_live() {   # boot_live NAME [extra start options]: fresh machine, boot menu stopped
    vm=$1; shift
    "$V" stop "$vm" 2>/dev/null || true
    rm -rf "$HOME/vyrnix-vm/$vm"
    "$V" start "$vm" --cpu EPYC --iso "$ISO" "$@" >/dev/null
    sleep 4
}
pick_session() { # pick_session NAME: choose a session in ReGreet's list
    # The list has a new order at every start, so the row is found by
    # comparing each row with a picture of the name (tools/download-shots.ref/).
    local tmp best=0 err min=9 r y
    tmp=$(mktemp --suffix=.png)
    click 983 569 3
    "$V" shot "$vm" "$tmp" >/dev/null
    for r in 0 1 2 3; do
        y=$((605 + 30 * r))
        err=$(magick "$tmp" -crop "140x26+835+$y" +repage -colorspace gray "$REF/session-$1.png" \
              -metric RMSE -compare -format '%[distortion]' info: 2>/dev/null)
        if awk -v e="$err" -v m="$min" 'BEGIN {exit !(e < m)}'; then min=$err best=$r; fi
    done
    rm -f "$tmp"
    click 860 $((618 + 30 * best)) 3
    mkdir -p "$RAW/proof"; "$V" shot "$vm" "$RAW/proof/$1-greeter.png" >/dev/null
}
wait_finish() {  # until the side bar marks the last page (red), at most 40 minutes
    local tmp i c
    tmp=$(mktemp --suffix=.png)
    for i in $(seq 80); do
        sleep 30
        "$V" shot "$vm" "$tmp" >/dev/null
        c=$(magick "$tmp" -format '%[hex:p{430,653}]' info:)
        [ "${c:0:6}" != AB2B28 ] || { rm -f "$tmp"; sleep 3; return 0; }
    done
    rm -f "$tmp"; echo "download-shots: installation did not finish" >&2; exit 1
}
login_live() {  # login_live [SESSION]: from the boot menu to a running session
    key ret; sleep 80
    [ -z "${1:-}" ] || pick_session "$1"
    click 1177 622 25
}
field() {       # field X Y TEXT LAYOUT: replace the text of an input field
    click "$1" "$2" 0.5; key ctrl-a; key backspace; "$V" type "$vm" --layout "$4" "$3"; sleep 0.7
}

live() {
    echo "==> live system"
    boot_live dl-live --disk-gb 8
    key down up; sleep 1; shot live-bootmenu-uefi
    key ret; sleep 80
    shot live-greeter
    click 983 569; shot live-sessions
    key esc; sleep 1
    click 1177 622 25; shot live-sway
    click 655 317 3; shot live-welcome-language
    sessions
    boot_live dl-live --disk-gb 8 --bios
    key down up; sleep 1; shot live-bootmenu-bios
    "$V" stop "$vm"
}

sessions() {    # labwc, i3 and Openbox, each from a fresh start
    local wm
    for wm in labwc i3 openbox; do
        boot_live dl-live --disk-gb 8
        login_live "$wm"; shot "live-$wm"
    done
    "$V" stop "$vm"
}

install() {     # install de|en
    local l=$1 next=(1360 897) layout name login
    if [ "$l" = de ]; then layout=de name="Max Muster" login=max; else layout=us name="Alex Example" login=alex; fi
    echo "==> installer ($l)"
    boot_live "dl-$l" --disk-gb 60
    login_live
    click 847 482 20                                   # "Install VyrnixOS"
    if [ "$l" = de ]; then
        click 1075 802 1; "$V" type "$vm" Deutsch; key ret; sleep 3
    fi
    shot "install-1-welcome-$l"
    click "${next[@]}" 4; shot "install-2-location-$l"
    click "${next[@]}" 4; shot "install-3-keyboard-$l"
    click "${next[@]}" 5; click 606 261 3; shot "install-4-partitions-$l"
    click "${next[@]}" 4
    field 698 243 "$name" "$layout"; field 698 300 "$login" "$layout"
    field 698 357 "vyrnix-pc" "$layout"
    field 698 414 test1234test "$layout"; field 904 414 test1234test "$layout"
    shot "install-5-users-$l"
    click "${next[@]}" 4; shot "install-6-desktop-$l"
    click "${next[@]}" 4; shot "install-7-software-$l"
    click "${next[@]}" 4; shot "install-8-system-$l"
    click "${next[@]}" 4; shot "install-9-summary-$l"
    click 1340 897 3; click 1019 583 25                # install, confirm
    shot "install-10-progress-$l"
    wait_finish; shot "install-11-finish-$l"
    click 997 634 1; click 1463 897 5                  # no restart, done
    "$V" stop "$vm"; sleep 3
    "$V" start "$vm" --cpu EPYC --no-cd >/dev/null; sleep 60
    click 1177 622 2; "$V" type "$vm" --layout "$layout" test1234test; key ret; sleep 25
    shot "first-start-$l"
    "$V" stop "$vm"
}

convert_all() {
    mkdir -p "$OUT"
    local png name
    for png in "$RAW"/*.png; do
        name=$(basename "$png" .png)
        crop=()
        case $name in      # only the window, so its text stays readable
            install-*) crop=(-crop 1100x720+410+196 +repage) ;;
            live-welcome-language|first-start-*) crop=(-crop 780x600+570+256 +repage) ;;
        esac
        magick "$png" "${crop[@]}" -resize '1280x>' -strip -quality 82 -define webp:method=6 "$OUT/$name.webp"
        printf 'SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>\nSPDX-License-Identifier: MIT\n' \
            > "$OUT/$name.webp.license"
        echo "$OUT/$name.webp"
    done
    du -ch "$OUT"/*.webp | tail -1
}

case ${1:-} in
    convert) convert_all ;;
    -h|--help|"") sed -n '/^# Pictures/,/^set -euo/{/^set -euo/d;s/^# \{0,1\}//;p}' "$0" ;;
    *)  ISO=$(realpath "$1")
        case ${2:-} in
            live) live ;;
            sessions) vm=""; sessions ;;
            de|en) install "$2" ;;
            *) echo "download-shots: live, de or en" >&2; exit 2 ;;
        esac ;;
esac
