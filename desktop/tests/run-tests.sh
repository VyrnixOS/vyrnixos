#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Tests for vyrnix-keyboard, vyrnix-sessions, vyrnix-autostart (fake systems:
# --root, HOME) and vyrnix-fetch (a fake package source with its own key). No root needed. Run by tools/check.py and check()
# of vyrnix-desktop-common.
set -euo pipefail
D=$(cd "$(dirname "$0")/.." && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FAIL=0 N=0
ok() { N=$((N + 1)); if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; FAIL=$((FAIL + 1)); fi; }
MAP=/usr/share/systemd/kbd-model-map
system() {   # system NAME: empty fake root with systemd's keyboard table
    R=$T/$1; mkdir -p "$R/etc" "$R/usr/share/systemd"; cp "$MAP" "$R/usr/share/systemd/"
}
kb() { "$D/bin/vyrnix-keyboard" --root "$R" "$@"; }
conf=etc/X11/xorg.conf.d/00-keyboard.conf

# --- vyrnix-keyboard
system de; echo 'KEYMAP=de-latin1' > "$R/etc/vconsole.conf"; kb >/dev/null
ok "KEYMAP de-latin1 -> layout de, model pc105" 'grep -q "\"XkbLayout\" \"de\"" "$R/$conf" && grep -q "\"XkbModel\" \"pc105\"" "$R/$conf"'
ok "no variant line for '-'" '! grep -q XkbVariant "$R/$conf"'
system nodead; echo 'KEYMAP="de-latin1-nodeadkeys"' > "$R/etc/vconsole.conf"; kb >/dev/null
ok "quoted KEYMAP with variant nodeadkeys" 'grep -q "\"XkbVariant\" \"nodeadkeys\"" "$R/$conf"'
system swiss; echo 'KEYMAP=sg' > "$R/etc/vconsole.conf"; kb >/dev/null
ok "KEYMAP sg -> layout ch, variant de_nodeadkeys" 'grep -q "\"XkbLayout\" \"ch\"" "$R/$conf" && grep -q de_nodeadkeys "$R/$conf"'
system prefix; echo 'KEYMAP=de-latin1-unknownthing' > "$R/etc/vconsole.conf"; kb >/dev/null
ok "unknown keymap falls back to its first part" 'grep -q "\"XkbLayout\" \"de\"" "$R/$conf"'
system lang; echo 'LANG=fr_FR.UTF-8' > "$R/etc/locale.conf"; kb >/dev/null
ok "no KEYMAP: LANG fr_FR -> layout fr" 'grep -q "\"XkbLayout\" \"fr\"" "$R/$conf"'
system langbe; echo 'LANG=nl_BE.UTF-8' > "$R/etc/locale.conf"; kb >/dev/null
ok "LANG nl_BE -> its own row, layout be" 'grep -q "\"XkbLayout\" \"be\"" "$R/$conf"'
system langonly; echo 'LANG=de_LU.UTF-8' > "$R/etc/locale.conf"; kb >/dev/null
ok "LANG de_LU without own row -> language de" 'grep -q "\"XkbLayout\" \"de\"" "$R/$conf"'
system none; echo 'LANG=C.UTF-8' > "$R/etc/locale.conf"; kb >/dev/null 2>&1
ok "LANG C: nothing written" '[ ! -e "$R/$conf" ]'
system keep; echo 'KEYMAP=de-latin1' > "$R/etc/vconsole.conf"; mkdir -p "$R/etc/X11/xorg.conf.d"; echo mine > "$R/$conf"
kb --if-missing >/dev/null
ok "--if-missing keeps an existing file" '[ "$(cat "$R/$conf")" = mine ]'
kb --dry-run >/dev/null
ok "--dry-run changes nothing" '[ "$(cat "$R/$conf")" = mine ]'
kb >/dev/null
ok "without options: rewritten, old file saved" 'grep -q XkbLayout "$R/$conf" && [ "$(cat "$R"/$conf.vyrnix-*)" = mine ]'

# --- vyrnix-sessions
R=$T/sess; mkdir -p "$R/usr/share/vyrnix" "$R/usr/bin"; cp -R "$D/sessions" "$R/usr/share/vyrnix/"
touch "$R/usr/bin/sway" "$R/usr/bin/openbox"; chmod +x "$R/usr/bin/"*
"$D/bin/vyrnix-sessions" --root "$R" >/dev/null
# shellcheck disable=SC2034  # S is read inside the ok checks (eval)
S=$R/var/lib/vyrnix/sessions
ok "installed WMs get an entry (sway, openbox)" '[ -f "$S/wayland-sessions/sway.desktop" ] && [ -f "$S/xsessions/openbox.desktop" ]'
ok "missing WMs get none (labwc, i3)" '[ ! -e "$S/wayland-sessions/labwc.desktop" ] && [ ! -e "$S/xsessions/i3.desktop" ]'
touch "$R/usr/bin/i3"; chmod +x "$R/usr/bin/i3"; rm "$R/usr/bin/sway"
"$D/bin/vyrnix-sessions" --root "$R" >/dev/null
ok "after changes: i3 and its hidden shmlog entry, sway gone" '[ -f "$S/xsessions/i3.desktop" ] && grep -q "^NoDisplay=true" "$S/xsessions/i3-with-shmlog.desktop" && [ ! -e "$S/wayland-sessions/sway.desktop" ]'
ok "entries start through vyrnix-session" 'grep -q "^Exec=vyrnix-session i3$" "$S/xsessions/i3.desktop"'
ok "first [ of every template is the section header (ReGreet parser)" 'for f in "$D"/sessions/*/*.desktop; do python3 -c "import sys; s=open(sys.argv[1]).read(); sys.exit(s[s.index(\"[\"):].startswith(\"[Desktop Entry]\") is False)" "$f" || exit 1; done'

# --- vyrnix-autostart
H=$T/home; mkdir -p "$H/.config/sway/autostart"
for n in 20-b 10-a 30-c.off; do echo "echo $n >> \"$T/order\"" > "$H/.config/sway/autostart/$n"; done
echo 'exit 3' > "$H/.config/sway/autostart/15-fail"
HOME=$H XDG_CONFIG_HOME="" "$D/bin/vyrnix-autostart" sway 2>/dev/null
ok "autostart: name order, .off skipped, a failing script does not stop the rest" '[ "$(tr "\n" " " < "$T/order")" = "10-a 20-b " ]'

# --- vyrnix-fetch: a fake source, signed with a key made here; sudo and
# "pacman -Q" are replaced, makepkg is the real one
if [ "$(id -u)" -ne 0 ]; then
G=$T/gpg; mkdir -m700 "$G"; mkdir -p "$T/stub" "$T/fh"
key() { gpg --batch --quiet --homedir "$G" --passphrase '' --quick-gen-key "$1" ed25519 sign never 2>/dev/null; gpg --homedir "$G" --with-colons --list-keys "$1" 2>/dev/null | awk -F: '$1 == "fpr" { print $10; exit }'; }
GOOD=$(key good@example.org) EVIL=$(key evil@example.org)
deb() {   # deb NAME VERSION: a package with the files the templates expect
    local b=$T/deb/$1 r=usr/lib/claude-desktop/resources p=$SRC/$1/apt/stable/pool/main/c/$1
    rm -rf "$b"; mkdir -p "$b/usr/bin" "$b/usr/share/doc/$1" "$p"; echo c > "$b/usr/share/doc/$1/copyright"
    if [ "$1" = claude-code ]; then echo "$2" > "$b/usr/bin/claude"; else
        mkdir -p "$b/usr/share/lintian" "$b/$r/linux-mime" "$b/$r/gnome-search-provider"; echo "$2" > "$b/usr/bin/claude-desktop"
        touch "$b/$r/linux-mime/com.anthropic.Claude.xml" "$b/$r/gnome-search-provider/com.anthropic.Claude.search-provider.ini" "$b/$r/gnome-search-provider/com.anthropic.Claude.SearchProvider.service"
    fi
    bsdtar -cJf "$T/deb/data.tar.xz" -C "$b" usr
    bsdtar -cf "$p/$1_$2_amd64.deb" --format ar -C "$T/deb" data.tar.xz
    printf 'Package: %s\nVersion: %s\nFilename: pool/main/c/%s/%s_%s_amd64.deb\nSHA256: %s\n\n' "$1" "$2" "$1" "$1" "$2" "$(sha256sum < "$p/$1_$2_amd64.deb" | cut -d' ' -f1)" >> "$SRC/$1/apt/stable/dists/stable/main/binary-amd64/Packages"
}
sign() {  # sign NAME KEY
    local d=$SRC/$1/apt/stable/dists/stable
    printf 'Date: x\nSHA256:\n %s 1 main/binary-amd64/Packages\n' "$(sha256sum < "$d/main/binary-amd64/Packages" | cut -d' ' -f1)" > "$d/Release"
    gpg --batch --yes --quiet --homedir "$G" -u "$2" -abo "$d/Release.gpg" "$d/Release"
}
source_() {  # source_ NAME: fresh, valid source
    SRC=$T/src-$1; mkdir -p "$SRC/keys" "$SRC"/claude-{code,desktop}/apt/stable/dists/stable/main/binary-amd64
    gpg --homedir "$G" --armor --export "$GOOD" "$EVIL" > "$SRC/keys/claude-code.asc" 2>/dev/null
    deb claude-code 2.1.9-1; deb claude-code 2.1.10-1; deb claude-code 2.1.2-1; deb claude-desktop 1.2.3
    sign claude-code "$GOOD"; sign claude-desktop "$GOOD"
}
cat > "$T/stub/sudo" <<'S'
#!/bin/bash
echo "$*" >> "$OUT/sudo"; for a; do case $a in *.zst) cp "$a" "$OUT/" ;; esac; done
S
cat > "$T/stub/pacman" <<'S'
#!/bin/bash
if [ "$1" = -Q ] && [ $# -eq 2 ]; then grep "^$2 " "$OUT/installed" 2>/dev/null; exit; fi
exec /usr/bin/pacman "$@"
S
chmod +x "$T"/stub/*
fetch() {  # fetch ANSWER [ARGS]: run it against $SRC, results in $OUT
    local a=$1; shift; mkdir -p "$OUT"
    sed -e "s|^TEMPLATES=.*|TEMPLATES=$D/fetch|" -e "s|^PROTO=.*|PROTO='=file'|" -e "s|^CLAUDE_URL=.*|CLAUDE_URL=file://$SRC|" -e "s|^CLAUDE_KEY=.*|CLAUDE_KEY=$GOOD|" "$D/bin/vyrnix-fetch" > "$T/vf"
    echo "$a" | OUT=$OUT HOME=$T/fh XDG_CACHE_HOME=$T/fh/cache LC_ALL=C PATH=$T/stub:$PATH bash "$T/vf" "$@" claude > "$OUT/log" 2>&1
}
export OUT
source_ good; OUT=$T/o1
ok "fetch: both packages built and given to pacman" 'fetch y && [ "$(grep -c "^pacman -U" "$OUT/sudo")" = 1 ] && [ "$(ls "$OUT"/*.zst | wc -l)" = 2 ]'
ok "fetch: newest version by number (2.1.10 over 2.1.9), program unchanged" '[ "$(bsdtar -xOf "$OUT"/claude-code-2.1.10-1-*.zst usr/bin/claude)" = 2.1.10-1 ]'
ok "fetch: claude-desktop depends on claude-code" 'bsdtar -xOf "$OUT"/claude-desktop-*.zst .PKGINFO | grep -qx "depend = claude-code"'
OUT=$T/o2
ok "fetch: answer no changes nothing" 'fetch n && [ ! -e "$OUT/sudo" ]'
OUT=$T/o3; mkdir -p "$OUT"; printf 'claude-code 2.1.10-1\nclaude-desktop 1.2.2-1\n' > "$OUT/installed"
ok "fetch: only the outdated package is updated" 'fetch y && [ "$(ls "$OUT"/*.zst | wc -l)" = 1 ] && ls "$OUT"/claude-desktop-1.2.3-1-*.zst >/dev/null'
OUT=$T/o4; mkdir -p "$OUT"; printf 'claude-code 2.1.11-1\nclaude-desktop 1.2.3-1\n' > "$OUT/installed"
ok "fetch: never a downgrade" 'fetch y && [ ! -e "$OUT/sudo" ]'
OUT=$T/o5
ok "fetch: --check installs nothing" 'fetch y --check && [ ! -e "$OUT/sudo" ] && grep -q "available 2.1.10" "$OUT/log"'
source_ evil; sign claude-desktop "$EVIL"; OUT=$T/o6
ok "fetch: index signed by another key is refused" '! fetch y && [ ! -e "$OUT/sudo" ] && grep -q "no valid signature" "$OUT/log"'
source_ index; echo >> "$SRC/claude-code/apt/stable/dists/stable/main/binary-amd64/Packages"; OUT=$T/o7
ok "fetch: changed package list is refused" '! fetch y && [ ! -e "$OUT/sudo" ] && grep -q "does not match" "$OUT/log"'
source_ deb; echo x >> "$SRC/claude-desktop/apt/stable/pool/main/c/claude-desktop/claude-desktop_1.2.3_amd64.deb"; OUT=$T/o8
ok "fetch: changed package is refused, nothing installed" '! fetch y && [ ! -e "$OUT/sudo" ] && grep -q "wrong checksum" "$OUT/log"'
ok "fetch: no temporary files left" '[ -z "$(ls -A "$T/fh/cache")" ]'
gpgconf --homedir "$G" --kill all
fi

echo "$((N - FAIL))/$N passed"
[ $FAIL -eq 0 ]
