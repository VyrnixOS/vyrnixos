#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Tests for vyrnix-langpacks without root, network or real packages: every
# case builds a small system under a temporary root (locale.conf, pacman
# database of installed packages, one repository list) and compares the
# list of missing packs. Run: langpacks/tests/run-tests.sh
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
SRC=$HERE/..
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FAIL=0 N=0
bin() { "$SRC/vyrnix-langpacks" --tables "$SRC" --root "$R" "$@"; }
ok() { N=$((N + 1)); echo "ok   $1"; }
bad() { N=$((N + 1)); FAIL=$((FAIL + 1)); echo "FAIL $1"; shift; printf '     %s\n' "$@"; }

# Repository list: the names that matter from Arch's repositories (2026-12-16)
REPO=(firefox firefox-i18n-{de,fr,en-us,en-gb,en-ca,pt-br,pt-pt,zh-cn,zh-tw,es-es,es-mx,sr,nb-no,ca,ca-valencia}
      thunderbird thunderbird-i18n-{de,fr,en-us,en-gb,pt-br,pt-pt,zh-cn,zh-tw,es-es,sr,nb-no}
      libreoffice-fresh libreoffice-fresh-{de,fr,en-gb,en-za,pt,pt-br,zh-cn,zh-tw,es,sr,sr-latn,nb,ca,ca-valencia}
      gimp gimp-help-{de,en,en_gb,fr,pt,pt_br,zh_cn,es,ca}
      hunspell hunspell-{de,en_us,en_gb,en_ca,es_any,es_es,es_mx,fr-classical,fr-comprehensive,fr-revised}
      hyphen hyphen-{de,en,es,fr} libmythes mythes-{de,en,es,fr}
      tesseract tesseract-data-{deu,eng,fra,por,chi_sim,chi_tra,spa,srp,srp_latn,nor,cat,osd}
      man-db man-pages-{de,fr,pt_br,zh_cn,zh_tw,es,sr,utils} vim vim-spell-{de,en,fr,pt,es,sr})
mkdir -p "$T/db"
for p in "${REPO[@]}"; do
    mkdir -p "$T/db/$p-1.0-1"
    printf '%%FILENAME%%\n%s-1.0-1-any.pkg.tar.zst\n\n%%NAME%%\n%s\n\n%%VERSION%%\n1.0-1\n\n%%ARCH%%\nany\n\n' "$p" "$p" > "$T/db/$p-1.0-1/desc"
done
(cd "$T/db" && bsdtar -czf "$T/extra.db" -- *)

installed() {   # add packages to the fake system
    local p d
    for p in "$@"; do
        d=$R/var/lib/pacman/local/$p-1.0-1; mkdir -p "$d"
        printf '%%NAME%%\n%s\n\n%%VERSION%%\n1.0-1\n\n%%ARCH%%\nany\n\n' "$p" > "$d/desc"
        printf '%%FILES%%\n\n' > "$d/files"
    done
}
system() {      # system NAME LOCALE.CONF [PACKAGE...]
    R=$T/$1; mkdir -p "$R/etc" "$R/var/lib/pacman/sync" "$R/var/lib/pacman/local"
    echo 9 > "$R/var/lib/pacman/local/ALPM_DB_VERSION"
    [ "$2" = - ] || printf '%b\n' "$2" > "$R/etc/locale.conf"
    printf '[options]\nArchitecture = auto\nSigLevel = Never\n[extra]\nServer = file:///nonexistent\n' > "$R/etc/pacman.conf"
    cp "$T/extra.db" "$R/var/lib/pacman/sync/extra.db"
    installed bash "${@:3}"
}
ALL=(firefox thunderbird libreoffice-fresh gimp hunspell hyphen tesseract man-db vim)

# expect NAME "missing packs": compares with the JSON output, order ignored
expect() {
    local out; out=$(bin --json)
    if python3 -I -c '
import json, sys
got = sorted(json.loads(sys.argv[1])["missing"])
want = sorted(sys.argv[2].split())
if got != want:
    print("     missing but not expected:", sorted(set(got) - set(want)))
    print("     expected but not named:  ", sorted(set(want) - set(got)))
sys.exit(got != want)' "$out" "$2"; then ok "$1"; else bad "$1"; fi
}

DE="firefox-i18n-de thunderbird-i18n-de libreoffice-fresh-de gimp-help-de hunspell-de hyphen-de mythes-de libmythes tesseract-data-deu man-pages-de vim-spell-de"
EN="gimp-help-en hunspell-en_us hyphen-en mythes-en libmythes tesseract-data-eng"
system de 'LANG=de_DE.UTF-8' "${ALL[@]}"
expect "de_DE" "$DE"
system at 'LANG="de_AT.UTF-8"' "${ALL[@]}"
expect "de_AT, quoted: falls back to de" "$DE"
system br 'LANG=pt_BR.UTF-8' "${ALL[@]}"
expect "pt_BR: regional packs, else pt" "firefox-i18n-pt-br thunderbird-i18n-pt-br libreoffice-fresh-pt-br gimp-help-pt_br tesseract-data-por man-pages-pt_br vim-spell-pt"
system pt 'LANG=pt_PT.UTF-8' "${ALL[@]}"
expect "pt_PT" "firefox-i18n-pt-pt thunderbird-i18n-pt-pt libreoffice-fresh-pt gimp-help-pt tesseract-data-por vim-spell-pt"
system us 'LANG=en_US.UTF-8' "${ALL[@]}"
expect "en_US: no interface packs, but manual and dictionaries" "$EN"
system gb 'LANG=en_GB.UTF-8' "${ALL[@]}"
expect "en_GB" "firefox-i18n-en-gb thunderbird-i18n-en-gb libreoffice-fresh-en-gb gimp-help-en_gb hunspell-en_gb hyphen-en mythes-en libmythes tesseract-data-eng"
system ie 'LANG=en_IE.UTF-8' firefox hunspell
expect "en_IE: British dictionary, Firefox as it is" "hunspell-en_gb"
system tw 'LANG=zh_TW.UTF-8' "${ALL[@]}"
expect "zh_TW: never simplified Chinese" "firefox-i18n-zh-tw thunderbird-i18n-zh-tw libreoffice-fresh-zh-tw tesseract-data-chi_tra man-pages-zh_tw"
system fr 'LANG=fr_CA.UTF-8' hunspell firefox
expect "fr_CA: recommended French dictionary" "firefox-i18n-fr hunspell-fr-classical"
system fr2 'LANG=fr_FR.UTF-8' hunspell hunspell-fr-revised
expect "fr_FR: another French dictionary stays" ""
system mx 'LANG=es_CO.UTF-8' hunspell firefox
expect "es_CO: Spanish without country" "firefox-i18n-es-es hunspell-es_any"
system sr 'LANG=sr_RS.UTF-8@latin' libreoffice-fresh tesseract firefox
expect "sr_RS@latin" "firefox-i18n-sr libreoffice-fresh-sr-latn tesseract-data-srp_latn"
system val 'LANG=ca_ES.UTF-8@valencia' firefox gimp
expect "ca_ES@valencia" "firefox-i18n-ca-valencia gimp-help-ca"
system euro 'LANG=de_DE@euro' firefox
expect "de_DE@euro: modifier without meaning here" "firefox-i18n-de hunspell-de"
system c 'LANG=C.UTF-8' "${ALL[@]}"; expect "C.UTF-8: nothing" ""
system posix 'LANG=POSIX\nLANGUAGE=de' "${ALL[@]}"; expect "POSIX: LANGUAGE ignored, as in gettext" ""
system none - "${ALL[@]}"; expect "no locale.conf: nothing" ""
if grep -q 'No language set' <<< "$(bin)"; then ok "no locale.conf: message"; else bad "no locale.conf: message"; fi
system list 'LANG=en_US.UTF-8\nLANGUAGE=de:en' "${ALL[@]}"
expect "LANGUAGE=de:en: both languages" "$DE ${EN/libmythes /}"
system msg 'LANG=en_US.UTF-8\nLC_MESSAGES=de_DE.UTF-8' firefox
expect "LC_MESSAGES before LANG" "firefox-i18n-de hunspell-de"
system noprog 'LANG=de_DE.UTF-8' thunderbird
expect "only installed programs" "thunderbird-i18n-de"
system unknown 'LANG=eo.UTF-8' "${ALL[@]}"
expect "language without packs" ""
if grep -q 'No pack:.*firefox.*eo' <<< "$(bin --verbose)"; then ok "--verbose names languages without a pack"; else bad "--verbose"; fi
system gone 'LANG=af_ZA.UTF-8' tesseract
if grep -q 'tesseract-data-afr.*not in the repositories' <<< "$(bin --verbose)" && [ "$(bin --hint)" = "" ]; then
    ok "name from the table that the repositories lack is skipped"; else bad "unknown name"; fi
system ign 'LANG=de_DE.UTF-8' firefox gimp
mkdir -p "$R/etc/vyrnix"; printf '# no manual\ngimp-help-*\n' > "$R/etc/vyrnix/langpacks.ignore"
expect "langpacks.ignore" "firefox-i18n-de hunspell-de"
system have 'LANG=de_DE.UTF-8' firefox firefox-i18n-de hunspell
expect "installed pack is not missing" "hunspell-de"
installed hunspell-de
if [ -z "$(bin --hint)" ]; then ok "--hint silent when nothing is missing"; else bad "--hint" "$(bin --hint)"; fi

# --install --dry-run prints the command, changes nothing, needs no root
system dry 'LANG=de_DE.UTF-8' thunderbird
out=$(bin --install --yes --dry-run)
if grep -qx "would run: pacman -S --needed --noconfirm --sysroot $R thunderbird-i18n-de" <<< "$out"; then
    ok "--install --dry-run"; else bad "--install --dry-run" "$out"; fi
rm "$R/var/lib/pacman/sync/extra.db"
if ! bin --install --yes --dry-run > /dev/null 2>&1; then
    ok "no package lists: error"; else bad "no package lists"; fi

# --orphans
system orph 'LANG=de_DE.UTF-8' firefox gimp-help-de hunspell-de hunspell-fr-classical tesseract-data-osd man-pages-utils
out=$(bin --orphans)
if grep -q '^gimp-help-de: no program' <<< "$out" && grep -q '^hunspell-fr-classical: not a language' <<< "$out" &&
    ! grep -qE '^(hunspell-de|tesseract-data-osd|man-pages-utils):' <<< "$out"; then ok "--orphans"; else bad "--orphans" "$out"; fi

# the pacman hook names exactly the programs of the table
want=$({ awk -F'\t' '!/^#/ && NF > 1 { print $2 }' "$SRC/families.tsv" | tr , '\n'; echo vyrnix-langpacks; } | sort -u)
have=$(sed -n 's/^Target = //p' "$SRC/90-vyrnix-langpacks.hook" | sort -u)
if [ "$want" = "$have" ]; then ok "hook targets match families.tsv"; else bad "hook targets" "$(diff <(echo "$want") <(echo "$have"))"; fi
# table format: number of columns, known rules, no duplicate keys
if awk -F'\t' '/^#/ || !NF { next } NF != 6 { print FILENAME ": " $0; e = 1 } END { exit e }' "$SRC/families.tsv" &&
    awk -F'\t' 'FNR == NR { if (!/^#/ && NF) r[$4] = 1; next } /^#/ || !NF { next }
        NF != 3 || !($1 in r) || seen[$1 "/" $2]++ { print "codes.tsv: " $0; e = 1 } END { exit e }' \
        "$SRC/families.tsv" "$SRC/codes.tsv"; then ok "tables well formed"; else bad "tables"; fi

echo "$((N - FAIL))/$N passed"
[ $FAIL -eq 0 ]
