# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Own installation steps of VyrnixOS for Calamares (package
vyrnix-calamares-config, /usr/lib/vyrnix-installer/).

Every function step_* is one entry "vyrnix-*" in the sequence of settings.conf
and returns None or a pair (title, text) that Calamares shows as an error.
"""
import glob
import os
import re
import shutil
import subprocess

import libcalamares

log = libcalamares.utils.debug
RUN = "/run/vyrnix-installer"

# Always installed. pipewire-jack comes with the desktops, see packages().
BASE = [
    "base", "linux-vyrnix", "linux-firmware", "mkinitcpio", "sudo",
    "vyrnix-keyring", "vyrnix-mirrorlist", "vyrnix-base", "vyrnix-settings",
    "vyrnix-boot", "vyrnix-hwdetect", "vyrnix-langpacks",
    "grub", "efibootmgr", "os-prober",
    "networkmanager", "terminus-font",
]
# installed before everything else, see step_install()
FIRST = ["base", "vyrnix-keyring", "vyrnix-mirrorlist"]
# tools of the file system in use, for checks and repairs
FS_TOOLS = {"btrfs": ["btrfs-progs"], "ext4": ["e2fsprogs"], "xfs": ["xfsprogs"],
            "fat32": ["dosfstools"], "fat16": ["dosfstools"], "ntfs": ["ntfs-3g"]}
SNAPSHOTS = ["snapper", "snap-pac", "grub-btrfs", "inotify-tools"]
FOUR = ["sway", "labwc", "i3-wm", "openbox"]
# command of vyrnix-session for the automatic login
SESSION = {"sway": "sway", "labwc": "labwc", "i3-wm": "i3", "openbox": "openbox"}
# Name= of their entries in the login screen
SESSION_NAME = {"sway": "Sway", "labwc": "labwc", "i3-wm": "i3", "openbox": "Openbox"}


# --- helpers -----------------------------------------------------------
def gs(key, default=None):
    v = libcalamares.globalstorage.value(key)
    return default if v is None else v


def root():
    return gs("rootMountPoint")


def path(p):
    return os.path.join(root(), p.lstrip("/"))


def choice(name):
    return [x for x in (gs(f"packagechooser_{name}", "") or "").split(",") if x]


def is_minimal():
    return choice("desktop") in ([], ["minimal"])


def root_partition():
    return next(p for p in gs("partitions", []) if p.get("mountPoint") == "/")


def on_btrfs():
    return root_partition().get("fs") == "btrfs"


def encrypted():
    return bool(root_partition().get("luksMapperName"))


def write(p, text, mode=0o644):
    """A file of the new system, with its folder."""
    p = path(p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(p, mode)


def program(cmd):
    """The name for messages, without our wrappers."""
    cmd = cmd[len(NAMESPACE):] if cmd[:len(NAMESPACE)] == NAMESPACE else cmd
    return cmd[2] if cmd[0] == "arch-chroot" else cmd[0]


def run(cmd, on_line=None, check=True):
    """Run a program of the live system, every line goes into the log.
    Returns (exit code, last lines)."""
    log("vyrnix: " + " ".join(cmd))
    tail = []
    with subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, errors="replace",
                          env=dict(os.environ, LC_ALL="C.UTF-8")) as p:
        for line in p.stdout:
            line = line.rstrip()
            if not line:
                continue
            log(line)
            tail = (tail + [line])[-15:]
            if on_line:
                on_line(line)
    if check and p.returncode:
        raise StepError(program(cmd), p.returncode, tail)
    return p.returncode, tail


# pacstrap and arch-chroot mount /dev, /proc, ... once more over the mounts of
# Calamares. Services that stay behind (gpg-agent from pacman-key) keep them
# busy, and at the end the disk cannot be released. In their own mount and
# process namespace everything ends together with the program.
NAMESPACE = ["unshare", "--mount", "--pid", "--fork", "--kill-child", "--mount-proc"]


def target(*cmd, **kw):
    """Run a program inside the new system."""
    return run([*NAMESPACE, "arch-chroot", root(), *cmd], **kw)


class StepError(Exception):
    def __init__(self, program, code, tail):
        super().__init__(f"{program} ended with code {code}")
        self.tail = tail

    def message(self):
        return (f"{self}\n\n" + "\n".join(self.tail[-8:])
                + "\n\nThe whole log: /root/.cache/calamares/session.log")


# --- packages ----------------------------------------------------------
def packages():
    """Everything the installation fetches, in one list."""
    pkgs = list(BASE)
    for p in gs("partitions", []):
        if p.get("mountPoint"):
            pkgs += FS_TOOLS.get(p.get("fs"), [])
    if on_btrfs():
        pkgs += SNAPSHOTS
    if encrypted():
        pkgs += ["cryptsetup"]
    if "secureboot" in choice("options"):
        pkgs += ["sbctl"]
    pkgs += ["vyrnix-zsh", "vyrnix-bash"]      # both shells are set up
    if is_minimal():
        pkgs += [p for p in choice("software") if p in ("vyrnix-cli", "vyrnix-dev")]
    else:
        # First the packages where several could be taken: pacman would take
        # jack2 for JACK, which conflicts with pipewire-jack
        pkgs = ["pipewire-jack", "noto-fonts"] + pkgs
        desktops = choice("desktop")
        # Network, sound, printing and the login screen of the four sessions
        # are the base for every other desktop too (vyrnix-desktop-base)
        if any(d in FOUR for d in desktops):
            pkgs += ["vyrnix-desktop-common"]
        software = choice("software")
        if "vyrnix-office" in software:
            # or Afrikaans for the text recognition; vyrnix-langpacks adds
            # the own language
            pkgs += ["tesseract-data-eng"]
        pkgs += desktops + ["vyrnix-welcome"] + software
    seen = set()
    return [p for p in pkgs if not (p in seen or seen.add(p))]


PACMAN_CONF = """\
# Written by the VyrnixOS installer. Arch's defaults, plus [multilib] (32-bit
# programs such as Steam) and [vyrnix]. Options: man pacman.conf
[options]
HoldPkg = pacman glibc
Architecture = auto
# coloured output and several downloads at the same time
Color
CheckSpace
ParallelDownloads = 5
DownloadUser = alpm
SigLevel = Required DatabaseOptional
LocalFileSigLevel = Optional

[core]
Include = /etc/pacman.d/mirrorlist

[extra]
Include = /etc/pacman.d/mirrorlist

[multilib]
Include = /etc/pacman.d/mirrorlist

# Below Arch's repositories: on the same name Arch's package wins
[vyrnix]
SigLevel = Required DatabaseRequired
Include = /etc/pacman.d/vyrnix-mirrorlist
"""


def step_install():
    """pacstrap: base system and everything chosen."""
    pkgs = packages()
    log("vyrnix: file systems: " + ", ".join(f"{p.get('mountPoint')}={p.get('fs')}" for p in gs("partitions", [])))
    log("vyrnix: packages: " + " ".join(pkgs))
    with open(f"{RUN}/packages.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(pkgs) + "\n")
    # A test ISO brings its own configuration with an additional repository
    conf = "/etc/vyrnix-installer-pacman.conf"
    if not os.path.exists(conf):
        conf = f"{RUN}/pacman.conf"
        with open(conf, "w", encoding="utf-8") as f:
            f.write(PACMAN_CONF)
    # Language before the packages: hooks and vyrnix-langpacks look at it;
    # console keyboard: the initramfs takes it in
    write("/etc/locale.conf", "".join(f"{k}={v}\n" for k, v in gs("localeConf", {}).items()))
    write("/etc/vconsole.conf", f"KEYMAP={gs('keyboardVConsoleKeymap') or 'us'}\n")

    def progress(line):
        # 55 % for downloads, 45 % for installing
        m = re.match(r"\s*\(\s*(\d+)/(\d+)\)\s+(.*)", line)
        if line.endswith("downloading..."):
            progress.n += 1
            part = min(progress.n / max(progress.total, 1), 1) * 0.55
            progress.text = "Downloading packages: " + line.rsplit("-", 3)[0]
        elif (t := re.match(r"Packages? \((\d+)\)", line)):
            progress.total = int(t[1])
            return
        elif line.startswith("installing "):
            progress.i += 1
            part = 0.55 + min(progress.i / max(progress.total, 1), 1) * 0.40
            progress.text = line.rstrip(".").capitalize()
        elif m:
            part = 0.95 + 0.05 * int(m[1]) / int(m[2])
            progress.text = m[3].rstrip(".")
        else:
            return
        libcalamares.job.setprogress(progress.start + progress.span * part)

    progress.text = "Installing packages"
    step_install.status = lambda: progress.text
    # Two transactions: the install scripts of pipewire and wireplumber switch
    # on the sound services with systemctl. In one transaction pacman may
    # unpack them before systemd, and the new system would have no sound.
    # -K: a new, empty keyring in the new system instead of a copy of the live
    # one; the keyring packages fill it. -G: keep that one the second time.
    for option, wanted, start, span in (("-K", FIRST, 0.0, 0.1), ("-G", pkgs, 0.1, 0.9)):
        progress.start, progress.span = start, span
        for attempt in (1, 2, 3):
            try:
                progress.n = progress.i = progress.total = 0
                run([*NAMESPACE, "pacstrap", option, "-C", conf, root(), *wanted, "--noconfirm", "--needed"],
                    on_line=progress)
                break
            except StepError as e:
                # A server that just synchronises or a short network failure:
                # downloaded packages are kept, so trying again is cheap. Any
                # other error would come back, so stop at once.
                if attempt == 3 or not any("retriev" in t or "download" in t for t in e.tail):
                    raise
                log(f"vyrnix: download failed, attempt {attempt + 1}")
    # pacstrap -C does not copy the configuration
    write("/etc/pacman.conf", PACMAN_CONF)
    # the server lists of the live system are the tested ones of VyrnixOS
    shutil.copy("/etc/pacman.d/mirrorlist", path("/etc/pacman.d/mirrorlist"))


# --- users -------------------------------------------------------------
# groups that belong to packages; the others are in modules/users.conf
PACKAGE_GROUPS = ["rtkit", "seat", "realtime", "gamemode"]


def step_user():
    user = gs("username")
    shell = "bash" if "bash" in choice("options") else "zsh"
    target("usermod", "--shell", f"/usr/bin/{shell}", user)
    # Not every selection installs all four packages. A missing group is made
    # here; a package installed later finds it by name and uses it.
    for group in PACKAGE_GROUPS:
        target("groupadd", "--force", "--system", group)
    target("usermod", "--append", "--groups", ",".join(PACKAGE_GROUPS), user)
    write("/etc/sudoers.d/10-vyrnix-wheel",
          "# Written by the VyrnixOS installer: members of the group wheel administrate\n"
          "# the system with sudo and their own password. root has no password.\n"
          "%wheel ALL=(ALL:ALL) ALL\n", 0o440)
    target("passwd", "--lock", "root")


# --- boot --------------------------------------------------------------
def check_fstab():
    """Every subvolume must be in /etc/fstab: without /home the system starts
    and looks empty. Better stop here than after the restart."""
    if not gs("btrfsSubvolumes", []):
        return
    with open(path("/etc/fstab"), encoding="utf-8") as f:
        mounts = {x.split()[1]: x.split()[3] for x in f if x.strip() and not x.startswith("#")}
    missing = [v["mountPoint"] for v in gs("btrfsSubvolumes")
               if f"subvol={v['subvolume']}" not in mounts.get(v["mountPoint"], "").split(",")]
    if missing:
        raise StepError("fstab", 1, ["missing in /etc/fstab: " + " ".join(missing)])


def step_bootloader():
    uefi = gs("firmwareType") == "efi"
    check_fstab()
    if on_btrfs():
        setup_snapper()
    # fallback initramfs with all drivers, for changed hardware
    preset = path("/etc/mkinitcpio.d/linux-vyrnix.preset")
    with open(preset, encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r"^PRESETS=\('default'\)$", "#PRESETS=('default')", text, flags=re.M)
    text = re.sub(r"^#(PRESETS=\('default' 'fallback'\))$", r"\1", text, flags=re.M)
    text = re.sub(r"^#(fallback_image=.*|fallback_options=.*)$", r"\1", text, flags=re.M)
    with open(preset, "w", encoding="utf-8") as f:
        f.write(text)
    if "PRESETS=('default' 'fallback')" not in text.split("\n"):
        log("vyrnix: warning: no fallback initramfs, unknown preset format")
    if encrypted():
        setup_encryption()
    if uefi:
        esp = gs("efiSystemPartition", "/efi")
        target("grub-install", "--target=x86_64-efi", f"--efi-directory={esp}", "--bootloader-id=VyrnixOS")
        # second copy under the standard name: some firmware forgets entries.
        # Never over the one of another system.
        fallback = path(f"{esp}/EFI/BOOT/BOOTX64.EFI")
        if not os.path.exists(fallback):
            os.makedirs(os.path.dirname(fallback), exist_ok=True)
            shutil.copy(path(f"{esp}/EFI/VyrnixOS/grubx64.efi"), fallback)
    else:
        loader = gs("bootLoader") or {}
        if not loader.get("installPath"):
            log("vyrnix: no boot loader wanted (manual partitioning)")
            return
        target("grub-install", "--target=i386-pc", loader["installPath"])
    # On btrfs GRUB cannot write into a file. This first change makes the
    # reserved block outside the files (env_block), so that the very first start
    # can already note whether it worked (01_vyrnix_boot_check).
    target("grub-editenv", "-", "unset", "vyrnix_boot", check=False)
    # initramfs and grub.cfg: step_hardware, when all drivers are there


def setup_snapper():
    """What "snapper create-config" does, without its daemon."""
    with open(path("/usr/share/snapper/config-templates/vyrnix"), encoding="utf-8") as f:
        write("/etc/snapper/configs/root", f.read(), 0o640)
    conf = path("/etc/conf.d/snapper")
    with open(conf, encoding="utf-8") as f:
        text = f.read()
    with open(conf, "w", encoding="utf-8") as f:
        f.write(re.sub(r'^SNAPPER_CONFIGS=.*$', 'SNAPPER_CONFIGS="root"', text, flags=re.M))
    os.chmod(path("/.snapshots"), 0o750)


def setup_encryption():
    """One passphrase: GRUB asks, the initramfs uses the key file."""
    part = root_partition()
    uuid, name = part["luksUuid"], part["luksMapperName"]
    write("/etc/mkinitcpio.conf.d/60-vyrnix-encryption.conf",
          "# Written by the VyrnixOS installer: open the encrypted root partition in\n"
          "# the initramfs with the key file. /boot is on the same encrypted partition,\n"
          "# so the copy in the initramfs is protected by the same passphrase.\n"
          'HOOKS=("${HOOKS[@]/#filesystems/sd-encrypt}" filesystems)\n'
          "FILES+=(/crypto_keyfile.bin)\n")
    write("/etc/default/grub.d/60-vyrnix-encryption.cfg",
          "# Written by the VyrnixOS installer: /boot is encrypted, GRUB asks for the\n"
          "# passphrase; the initramfs then opens the partition with its key file.\n"
          "GRUB_ENABLE_CRYPTODISK=y\n"
          f'GRUB_CMDLINE_LINUX="$GRUB_CMDLINE_LINUX rd.luks.name={uuid}={name} rd.luks.key={uuid}=/crypto_keyfile.bin"\n'
          "# GRUB_BTRFS_ENABLE_CRYPTODISK stays off: the partition is already open when\n"
          "# the snapshot menu loads, and grub-btrfs only knows the option cryptdevice=\n")
    # grub-install reads this only from /etc/default/grub or the environment
    os.environ["GRUB_ENABLE_CRYPTODISK"] = "y"
    os.chmod(path("/crypto_keyfile.bin"), 0o600)
    os.chmod(path("/boot"), 0o700)


# --- drivers and languages -----------------------------------------------
def step_hardware():
    """Drivers and language packs; a failure is no reason to stop, both run
    again at the first start (hwdetect) or once a day (langpacks)."""
    # snap-pac: no snapshots of the half-finished system; step_finish makes one
    os.environ["SNAP_PAC_SKIP"] = "y"
    for tool in ("vyrnix-hwdetect", "vyrnix-langpacks"):
        code, _ = run([tool, "--root", root(), "--install", "--yes"], check=False)
        if code:
            log(f"vyrnix: warning: {tool} ended with {code}, it will try again in the new system")
    target("mkinitcpio", "-P", check=False)
    if "secureboot" in choice("options") and gs("firmwareType") == "efi":
        code, _ = target("vyrnix-secureboot", "prepare", "--chroot", check=False)
        if code:
            log("vyrnix: warning: Secure Boot could not be prepared, later: sudo vyrnix-secureboot prepare")
    target("grub-mkconfig", "-o", "/boot/grub/grub.cfg")


# --- services ------------------------------------------------------------
def unit_exists(unit):
    name = re.sub(r"@[^.]*\.", "@.", unit)
    return any(os.path.exists(path(f"{d}/{name}")) for d in ("/usr/lib/systemd/system", "/etc/systemd/system"))


def step_services():
    units = [
        "NetworkManager.service",
        "systemd-timesyncd.service",       # the right time
        "fstrim.timer",                    # free space to the SSD once a week
        "cups.socket",                     # printing, starts when needed
        "avahi-daemon.service",            # finds printers in the network
        "bluetooth.service",
    ]
    if on_btrfs():
        units += ["snapper-cleanup.timer", "grub-btrfsd.service", "btrfs-scrub@-.timer"]
    for u in units:
        if unit_exists(u):
            run(["systemctl", f"--root={root()}", "enable", u], check=False)
    setup_mdns()
    # decision 2026-12-11: no waiting for the network at start
    run(["systemctl", f"--root={root()}", "disable", "NetworkManager-wait-online.service"], check=False)
    if is_minimal():
        return
    # GNOME: gdm, otherwise Plasma: plasmalogin, otherwise vyrnix-greeter
    code, _ = target("vyrnix-login", "auto", check=False)
    if code:    # systems without vyrnix-desktop-base have only the greeter
        run(["systemctl", f"--root={root()}", "enable", "greetd.service"], check=False)
    preselect_session()
    if gs("autoLoginUser"):
        autologin(gs("autoLoginUser"))


def setup_mdns():
    """Names like printer.local: without mdns_minimal in the hosts line CUPS
    sees a network printer but cannot reach it. nsswitch.conf has no drop-in
    folder, so this one word goes into the file of Arch, at the place the Arch
    wiki ("Avahi") names: before resolve and dns. Only with nss-mdns."""
    conf = path("/etc/nsswitch.conf")
    if not os.path.exists(path("/usr/lib/libnss_mdns_minimal.so.2")) or not os.path.exists(conf):
        return
    with open(conf, encoding="utf-8") as f:
        text = f.read()
    hosts = re.search(r"^hosts:.*$", text, flags=re.M)
    if hosts and "mdns" in hosts[0]:
        return
    line, n = re.subn(r"\s(resolve|dns)\b", r" mdns_minimal [NOTFOUND=return] \1", hosts[0], count=1) if hosts else ("", 0)
    if not n:
        log("vyrnix: warning: no known hosts line in /etc/nsswitch.conf, .local names will not work")
        return
    with open(conf, "w", encoding="utf-8") as f:
        f.write(text[:hosts.start()] + line + text[hosts.end():])


def preselect_session():
    """The login screen starts with the new user and the first chosen one of our
    four sessions instead of the first of a list without order. ReGreet keeps
    the last choice in this file itself from the first login on."""
    wm = next((d for d in choice("desktop") if d in FOUR), None)
    if not wm or not gs("username") or not os.path.isdir(path("/etc/greetd")):
        return
    user = gs("username")
    write("/var/lib/regreet/state.toml", f'last_user = "{user}"\n\n[user_to_last_sess]\n"{user}" = "{SESSION_NAME[wm]}"\n')
    target("chown", "-R", "greeter:greeter", "/var/lib/regreet", check=False)


def autologin(user):
    link = path("/etc/systemd/system/display-manager.service")
    dm = os.path.basename(os.readlink(link)) if os.path.islink(link) else ""
    note = "# Automatic login, written by the VyrnixOS installer. Delete this part to switch it off.\n"
    if dm == "gdm.service":
        conf = path("/etc/gdm/custom.conf")
        with open(conf, encoding="utf-8") as f:
            text = f.read()
        with open(conf, "w", encoding="utf-8") as f:
            f.write(text.replace("[daemon]", f"[daemon]\n{note}AutomaticLoginEnable=True\nAutomaticLogin={user}", 1))
    elif dm == "plasmalogin.service":
        write("/etc/plasmalogin.conf.d/10-vyrnix-autologin.conf", f"{note}[Autologin]\nUser={user}\nSession=plasma\n")
    elif dm == "greetd.service":
        wm = next((d for d in choice("desktop") if d in FOUR), None)
        if not wm:
            log("vyrnix: warning: automatic login only for sway, labwc, i3, Openbox, GNOME and Plasma")
            return
        x11 = wm in ("i3-wm", "openbox")
        cmd = f"vyrnix-session {SESSION[wm]}"
        if x11:
            cmd = f"startx /usr/bin/env {cmd}"
        with open(path("/etc/greetd/vyrnix.toml"), "a", encoding="utf-8") as f:
            f.write(f'\n{note}[initial_session]\ncommand = "{cmd}"\nuser = "{user}"\n')


# --- end -----------------------------------------------------------------
def step_finish():
    # The module networkcfg copies the link of the live system to
    # systemd-resolved, which does not run here (it would open port 5355).
    # A plain file belongs to NetworkManager, which fills it.
    link = path("/etc/resolv.conf")
    if os.path.islink(link):
        os.unlink(link)
        write("/etc/resolv.conf", "# filled by NetworkManager\n")
    # the downloaded packages are installed, the disk space belongs to the user
    for f in glob.glob(path("/var/cache/pacman/pkg/*.pkg.tar*")):
        os.unlink(f)
    # a first snapshot: the freshly installed system
    if on_btrfs():
        run([*NAMESPACE, "arch-chroot", root(), "snapper", "--no-dbus", "-c", "root", "create",
             "-d", "VyrnixOS installed", "-c", "number", "-u", "important=yes"], check=False)
        target("grub-mkconfig", "-o", "/boot/grub/grub.cfg", check=False)
    session = "/root/.cache/calamares/session.log"
    if os.path.exists(session):
        # passphrases never reach the log; only root may read it all the same
        with open(session, encoding="utf-8", errors="replace") as f:
            write("/var/log/vyrnix-installer.log", f.read(), 0o600)
    subprocess.run(["sync"], check=False)


def step(function):
    """Entry for the modules: errors as a message instead of a traceback."""
    try:
        return function()
    except StepError as e:
        return (f"The installation stopped: {e}", e.message())
