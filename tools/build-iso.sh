#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Build the VyrnixOS ISO (work order 2026-12-16-iso-calamares, part 6).
#
#   sudo tools/build-iso.sh [--out DIR] [--work DIR] [--epoch SECONDS]
#                           [--test-repo DIR] [--fast] [--profile-only]
#
# Needs the Arch package archiso and root (mkarchiso installs a complete
# system into a folder). What it does:
#   1. copies Arch's profile "releng" of the installed archiso version
#   2. puts iso/ of this repository on top: package lists, boot menus, files.
#      iso/ only holds our differences, so nothing of Arch is kept here
#   3. runs mkarchiso; packages come from mirror.vyrnixos.org and [vyrnix],
#      every package signature is checked
#   4. writes the ISO, its package list and the check sums to --out
# It does not sign and does not upload anything.
#
# --epoch      time stamp of everything in the ISO (SOURCE_DATE_EPOCH, also
#              the date in the name); default: today 00:00 UTC. The same epoch
#              and the same packages should give the same ISO.
# --test-repo  folder with unsigned packages and a database "vyrnix-test",
#              searched first. Only for tests; the name of the ISO says so.
# --fast       compress quickly (zstd level 3) instead of small; only for tests
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
RELENG=/usr/share/archiso/configs/releng
OUT=$PWD/iso-out WORK="" EPOCH="" TEST="" ONLY=0 FAST=0
die() { echo "build-iso: $*" >&2; exit 1; }
while [ $# -gt 0 ]; do
    case $1 in
        --out) OUT=$(realpath -m "${2:?}"); shift ;;
        --work) WORK=$(realpath -m "${2:?}"); shift ;;
        --epoch) EPOCH=${2:?}; shift ;;
        --test-repo) TEST=$(realpath "${2:?}"); shift ;;
        --fast) FAST=1 ;;
        --profile-only) ONLY=1 ;;
        -h|--help) sed -n '/^# Build the/,/^set -euo/{/^set -euo/d;s/^# \{0,1\}//;p}' "$0"; exit 0 ;;
        *) die "unknown option $1 (see --help)" ;;
    esac
    shift
done
[ "$(id -u)" -eq 0 ] || [ $ONLY -eq 1 ] || die "needs root: sudo tools/build-iso.sh"
[ -d "$RELENG" ] || die "$RELENG missing (package archiso)"
[ -n "$EPOCH" ] || EPOCH=$(date --utc --date="$(date --utc +%F) 00:00" +%s)
[[ $EPOCH =~ ^[0-9]+$ ]] || die "--epoch needs seconds since 1970"
export SOURCE_DATE_EPOCH=$EPOCH LC_ALL=C.UTF-8 TZ=UTC
DATE=$(date --date="@$EPOCH" +%Y.%m.%d)
[ -n "$WORK" ] || WORK=$(mktemp -d /var/tmp/vyrnix-iso.XXXXXX)
P=$WORK/profile
[ ! -e "$P" ] || die "$P exists, use an empty --work"
mkdir -p "$P" "$OUT"

echo "==> profile: releng of $(pacman -Q archiso 2>/dev/null || echo archiso) plus iso/, date $DATE"
cp -a "$RELENG/." "$P/"
entries() { sed 's/[[:space:]]*#.*//; /^[[:space:]]*$/d' "$1"; }    # list without comments

# package list
while read -r p; do
    grep -qx -- "$p" "$P/packages.x86_64" || die "iso/packages.remove: $p is not in releng any more"
    grep -vx -F -- "$p" "$P/packages.x86_64" > "$P/list"; mv "$P/list" "$P/packages.x86_64"
done < <(entries "$ROOT/iso/packages.remove")
entries "$ROOT/iso/packages.add" >> "$P/packages.x86_64"
sort -u -o "$P/packages.x86_64" "$P/packages.x86_64"

# files
while read -r f; do
    [ -e "$P/airootfs/$f" ] || [ -L "$P/airootfs/$f" ] || die "iso/airootfs.remove: $f is not in releng any more"
    rm -r -- "$P/airootfs/${f%/}"
done < <(entries "$ROOT/iso/airootfs.remove")
cp -a --no-preserve=ownership "$ROOT/iso/airootfs/." "$P/airootfs/"
rm -r "$P/efiboot/loader" "$P/syslinux" "$P/grub"
cp -R "$ROOT/iso/efiboot/loader" "$P/efiboot/loader"
cp -R "$ROOT/iso/syslinux" "$P/syslinux"
sed -i "s/@DATE@/$DATE/" "$P/efiboot/loader/entries/"*.conf "$P/syslinux/syslinux.cfg"
echo "$DATE" > "$P/airootfs/etc/vyrnix-iso-release"
cat "$ROOT/iso/profiledef.vyrnix.sh" >> "$P/profiledef.sh"
[ -z "$TEST" ] || echo 'iso_name="vyrnixos-TEST"' >> "$P/profiledef.sh"
[ $FAST -eq 0 ] || echo "airootfs_image_tool_options=('-comp' 'zstd' '-Xcompression-level' '3' '-b' '1M')" >> "$P/profiledef.sh"

# pacman: [vyrnix] below Arch's repositories (decision 2026-12-08), multilib on.
# To build, fixed servers; the live system gets the normal server lists.
repos() {   # repos ARCH-SERVER-LINE VYRNIX-SERVER-LINE
    printf '\n[multilib]\n%s\n\n[vyrnix]\nSigLevel = Required DatabaseRequired\n%s\n' "$1" "$2"
}
# shellcheck disable=SC2016  # $repo and $arch are for pacman
A='Server = https://mirror.vyrnixos.org/$repo/os/$arch'
# shellcheck disable=SC2016
V='Server = https://repo.vyrnixos.org/$repo/os/$arch'
{ cat "$P/pacman.conf"; repos 'Include = /etc/pacman.d/mirrorlist' 'Include = /etc/pacman.d/vyrnix-mirrorlist'; } > "$P/airootfs/etc/pacman.conf"
sed -i "s#^Include = /etc/pacman.d/mirrorlist#$A#" "$P/pacman.conf"
if [ -n "$TEST" ]; then
    sed -i "s#^\[core\]#[vyrnix-test]\nSigLevel = Optional TrustAll\nServer = file://$TEST\n\n[core]#" "$P/pacman.conf"
fi
repos "$A" "$V" >> "$P/pacman.conf"
if [ -n "$TEST" ]; then   # the installer in the VM fetches the same packages from this computer
    sed "s#file://$TEST#http://10.0.2.2:8123#" "$P/pacman.conf" > "$P/airootfs/etc/vyrnix-installer-pacman.conf"
fi
[ $ONLY -eq 0 ] || { echo "==> $P"; exit 0; }

start=$SECONDS
# mkarchiso leaves the real time on the files of the ISO, so two builds would
# never be equal. This stands in front of xorriso, the last step: all dates to
# --epoch, then the real program. Arch's archiso stays as it is.
mkdir -p "$WORK/bin"
cat > "$WORK/bin/xorriso" <<EOF
#!/bin/bash
[ ! -d "$WORK/work/iso" ] || find "$WORK/work/iso" -exec touch -h -d "@$EPOCH" {} +
exec /usr/bin/xorriso "\$@"
EOF
chmod 755 "$WORK/bin/xorriso"
PATH="$WORK/bin:$PATH" mkarchiso -v -w "$WORK/work" -o "$WORK/out" "$P"
iso=$(ls "$WORK/out/"*.iso); n=${iso##*/}
[ -s "$iso" ] || die "no ISO was built"
# the font index must know all fonts (hook zzzz92-vyrnix-font-cache); with
# SOURCE_DATE_EPOCH still set, a stale index shows here as in the live system
fonts=$(chroot "$WORK/work/x86_64/airootfs" /usr/bin/fc-list : family)
for f in "Symbols Nerd Font" "Noto Sans CJK JP" "Noto Sans Arabic"; do
    grep -q -- "$f" <<<"$fonts" || die "the font index of the ISO does not know $f"
done
pacman --root "$WORK/work/x86_64/airootfs" --dbpath "$WORK/work/x86_64/airootfs/var/lib/pacman" -Q > "$OUT/${n%.iso}.packages.txt"
mv "$iso" "$OUT/$n"
(cd "$OUT" && sha256sum "$n" > sha256sums.txt && b2sum "$n" > b2sums.txt)
rm -rf --one-file-system "$WORK"
# shellcheck disable=SC2153  # sudo sets both
[ -z "${SUDO_UID:-}" ] || chown -R "$SUDO_UID:$SUDO_GID" "$OUT"
echo "==> $OUT/$n: $(du -h "$OUT/$n" | cut -f1), $(wc -l < "$OUT/${n%.iso}.packages.txt") packages, built in $(((SECONDS - start) / 60)) min"
