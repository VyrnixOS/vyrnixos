# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Tests of the installation steps with a stand-in for Calamares; they run no
program and need no root."""
import os
import re
import sys
import tempfile
import types
import unittest

GS = {}
fake = types.ModuleType("libcalamares")
fake.utils = types.SimpleNamespace(debug=lambda s: None, warning=lambda s: None)
fake.globalstorage = types.SimpleNamespace(value=GS.get, insert=GS.__setitem__)
fake.job = types.SimpleNamespace(setprogress=lambda x: None, configuration={})
sys.modules["libcalamares"] = fake
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import vyrnix_installer as vi  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.calls = []
        self.real_run = vi.run
        vi.run = lambda cmd, on_line=None, check=True: (self.calls.append(cmd), (0, []))[1]
        GS.clear()
        GS.update(rootMountPoint=self.dir.name, username="ronny", firmwareType="efi", efiSystemPartition="/efi",
                  partitions=[{"mountPoint": "/", "fs": "btrfs"}, {"mountPoint": "/efi", "fs": "fat32"}],
                  packagechooser_desktop="sway", packagechooser_software="vyrnix-system,vyrnix-internet",
                  packagechooser_options="zsh")

    def tearDown(self):
        vi.run = self.real_run
        self.dir.cleanup()

    def file(self, p, text=None):
        p = vi.path(p)
        if text is not None:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
        with open(p, encoding="utf-8") as f:
            return f.read()


class Packages(Base):
    def test_standard(self):
        p = vi.packages()
        self.assertEqual(p[0], "pipewire-jack")     # before anything that needs JACK
        for x in ("vyrnix-desktop-common", "sway", "vyrnix-welcome", "snap-pac", "grub-btrfs", "btrfs-progs", "dosfstools"):
            self.assertIn(x, p)
        self.assertNotIn("sbctl", p)
        self.assertNotIn("linux", p)                # no second kernel
        self.assertEqual(len(p), len(set(p)))

    def test_desktop_environment_alone(self):
        GS["packagechooser_desktop"] = "vyrnix-de-gnome"
        p = vi.packages()
        self.assertIn("vyrnix-de-gnome", p)
        self.assertNotIn("vyrnix-desktop-common", p)

    def test_minimal(self):
        GS.update(packagechooser_desktop="minimal", packagechooser_software="vyrnix-cli,vyrnix-office,vyrnix-dev",
                  partitions=[{"mountPoint": "/", "fs": "ext4"}], packagechooser_options="bash,secureboot")
        p = vi.packages()
        for x in ("vyrnix-welcome", "vyrnix-office", "pipewire-jack", "snapper", "vyrnix-desktop-common"):
            self.assertNotIn(x, p)
        for x in ("vyrnix-cli", "vyrnix-dev", "sbctl", "e2fsprogs", "networkmanager"):
            self.assertIn(x, p)


class Steps(Base):
    def test_program_name_in_messages(self):
        self.assertEqual(vi.program([*vi.NAMESPACE, "arch-chroot", "/mnt", "grub-install", "-v"]), "grub-install")
        self.assertEqual(vi.program([*vi.NAMESPACE, "pacstrap", "-K"]), "pacstrap")
        self.assertEqual(vi.program(["vyrnix-hwdetect"]), "vyrnix-hwdetect")

    def test_fstab_lists_every_subvolume(self):
        GS["btrfsSubvolumes"] = [{"mountPoint": "/", "subvolume": "/@"}, {"mountPoint": "/home", "subvolume": "/@home"}]
        self.file("/etc/fstab", "# comment\nUUID=1 / btrfs subvol=/@,noatime 0 0\nUUID=1 /home btrfs subvol=/@home,noatime 0 0\n")
        vi.check_fstab()
        self.file("/etc/fstab", "UUID=1 / btrfs noatime 0 0\n")     # seen with KPMcore 26.12
        self.assertRaises(vi.StepError, vi.check_fstab)
        del GS["btrfsSubvolumes"]                                    # ext4
        vi.check_fstab()

    def test_mdns(self):
        arch = ("passwd: files systemd\n\n"
                "hosts: mymachines resolve [!UNAVAIL=return] files myhostname dns\nnetworks: files\n")
        self.file("/etc/nsswitch.conf", arch)
        vi.setup_mdns()                                              # nss-mdns not installed
        self.assertEqual(self.file("/etc/nsswitch.conf"), arch)
        self.file("/usr/lib/libnss_mdns_minimal.so.2", "")
        want = arch.replace("mymachines ", "mymachines mdns_minimal [NOTFOUND=return] ")
        for _ in range(2):                                           # the second run changes nothing
            vi.step_services()
            self.assertEqual(self.file("/etc/nsswitch.conf"), want)
        self.file("/etc/nsswitch.conf", "hosts: files dns\n")
        vi.setup_mdns()
        self.assertEqual(self.file("/etc/nsswitch.conf"), "hosts: files mdns_minimal [NOTFOUND=return] dns\n")
        for odd in ("hosts: files\n", "passwd: files\n"):            # unknown: leave it alone
            self.file("/etc/nsswitch.conf", odd)
            vi.setup_mdns()
            self.assertEqual(self.file("/etc/nsswitch.conf"), odd)

    def test_user(self):
        GS["packagechooser_options"] = "bash"
        os.makedirs(vi.path("/etc"))
        vi.step_user()
        self.assertTrue(any("/usr/bin/bash" in c for c in self.calls))
        # every group of the decision 2026-12-24, made before it is used
        with open(os.path.join(os.path.dirname(vi.__file__), "modules/users.conf"), encoding="utf-8") as f:
            groups = re.findall(r"^    - { name: (\w+),", f.read(), re.M)
        add = next(c for c in self.calls if "--append" in c)
        made = [c[-1] for c in self.calls[:self.calls.index(add)] if "groupadd" in c]
        self.assertEqual(made, add[-2].split(","))
        self.assertEqual(set(groups + made), set("games power rtkit seat realtime gamemode users video "
                                                 "storage render audio wheel".split()))
        self.assertIn("%wheel ALL=(ALL:ALL) ALL", self.file("/etc/sudoers.d/10-vyrnix-wheel"))
        self.assertEqual(os.stat(vi.path("/etc/sudoers.d/10-vyrnix-wheel")).st_mode & 0o777, 0o440)

    def test_preset(self):
        self.file("/etc/mkinitcpio.d/linux-vyrnix.preset",
                  "PRESETS=('default')\n#PRESETS=('default' 'fallback')\n#fallback_config=\"x\"\n"
                  "#fallback_image=\"/boot/initramfs-linux-vyrnix-fallback.img\"\n#fallback_uki=\"y\"\n#fallback_options=\"-S autodetect\"\n")
        self.file("/usr/share/snapper/config-templates/vyrnix", "SUBVOLUME=\"/\"\n")
        self.file("/etc/conf.d/snapper", "## x\nSNAPPER_CONFIGS=\"\"\n")
        self.file("/efi/EFI/VyrnixOS/grubx64.efi", "x")
        os.makedirs(vi.path("/.snapshots"))
        vi.step_bootloader()
        t = self.file("/etc/mkinitcpio.d/linux-vyrnix.preset").split("\n")
        self.assertIn("PRESETS=('default' 'fallback')", t)
        self.assertIn("#PRESETS=('default')", t)
        self.assertIn('fallback_options="-S autodetect"', t)
        self.assertIn('#fallback_uki="y"', t)
        self.assertIn('SNAPPER_CONFIGS="root"', self.file("/etc/conf.d/snapper"))
        self.assertEqual(self.file("/efi/EFI/BOOT/BOOTX64.EFI"), "x")

    def test_foreign_boot_file_stays(self):
        self.file("/efi/EFI/BOOT/BOOTX64.EFI", "windows")
        self.file("/efi/EFI/VyrnixOS/grubx64.efi", "x")
        self.file("/etc/mkinitcpio.d/linux-vyrnix.preset", "")
        GS["partitions"] = [{"mountPoint": "/", "fs": "ext4"}]
        vi.step_bootloader()
        self.assertEqual(self.file("/efi/EFI/BOOT/BOOTX64.EFI"), "windows")

    def test_autologin(self):
        self.file("/etc/greetd/vyrnix.toml", "[default_session]\nuser = \"greeter\"\n")
        os.makedirs(vi.path("/etc/systemd/system"))
        os.symlink("/usr/lib/systemd/system/greetd.service", vi.path("/etc/systemd/system/display-manager.service"))
        GS["packagechooser_desktop"] = "i3-wm"
        vi.autologin("ronny")
        t = self.file("/etc/greetd/vyrnix.toml")
        self.assertIn('command = "startx /usr/bin/env vyrnix-session i3"', t)
        self.assertIn('user = "ronny"', t)

    def test_session_is_preselected(self):
        os.makedirs(vi.path("/etc/greetd"))
        GS["packagechooser_desktop"] = "vyrnix-wm-hyprland,labwc"
        GS["username"] = "ronny"
        vi.preselect_session()
        self.assertIn('"ronny" = "labwc"', self.file("/var/lib/regreet/state.toml"))

    def test_error_becomes_message(self):
        def bad():
            raise vi.StepError("pacstrap", 1, ["error: failed"])
        title, text = vi.step(bad)
        self.assertIn("pacstrap", title)
        self.assertIn("error: failed", text)


if __name__ == "__main__":
    unittest.main()
