#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Drive a VyrnixOS ISO in QEMU/KVM, without root (work order 2026-12-17-iso-release).

Used for the short test before an ISO is uploaded and for the pictures of the
download page (tools/download-shots.sh). Every machine lives in its own folder
(default ~/vyrnix-vm/NAME): disk, UEFI variables, QMP socket, serial log.

  iso-vm.py start NAME --iso FILE [--bios] [--disk-gb 60] [--ram 6144]
                       [--res 1920x1080] [--no-cd] [--tpm] [--secboot]
                       [--cpu host|EPYC|…]
  iso-vm.py shot NAME FILE.png           screen to PNG (QEMU screendump)
  iso-vm.py key NAME ctrl-alt-t [ret …]  key combinations (QEMU qcodes, '-' joins)
  iso-vm.py type NAME 'text' [--layout de]   type text; give the layout the
                                         guest uses (default us)
  iso-vm.py click NAME X Y [--right] [--double]   pixel position on the screen
  iso-vm.py stop NAME                    power off (quit QEMU)
  iso-vm.py running NAME                 exit 0 if the machine runs

The display is a virtio VGA card with a fixed preferred mode (--res), the mouse
an absolute USB tablet, the network QEMU's user mode (no open port on the host).
"""
import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import time

BASE = os.path.expanduser(os.environ.get("VYRNIX_VM_DIR", "~/vyrnix-vm"))
OVMF = "/usr/share/edk2/x64"


def vmdir(name):
    return os.path.join(BASE, name)


class QMP:
    def __init__(self, name):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.connect(os.path.join(vmdir(name), "qmp.sock"))
        self.f = self.s.makefile("rw")
        json.loads(self.f.readline())          # greeting
        self.cmd("qmp_capabilities")

    def cmd(self, name, **args):
        self.f.write(json.dumps({"execute": name, "arguments": args}) + "\n")
        self.f.flush()
        while True:
            r = json.loads(self.f.readline())
            if "return" in r:
                return r["return"]
            if "error" in r:
                raise SystemExit(f"iso-vm: {name}: {r['error']['desc']}")


def start(a):
    d = vmdir(a.name)
    os.makedirs(d, exist_ok=True)
    disk = os.path.join(d, "disk.qcow2")
    if not os.path.exists(disk):
        subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", disk, f"{a.disk_gb}G"], check=True)
    w, h = a.res.split("x")
    q = ["qemu-system-x86_64", "-name", a.name, "-enable-kvm", "-cpu", a.cpu,
         "-smp", "4", "-m", str(a.ram), "-machine", "q35" + (",smm=on" if a.secboot else ""),
         "-device", f"virtio-vga,xres={w},yres={h}", "-display", "none",
         "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "usb-kbd",
         "-nic", "user,model=virtio-net-pci",
         "-drive", f"file={disk},if=virtio,format=qcow2",
         "-qmp", f"unix:{d}/qmp.sock,server=on,wait=off",
         "-serial", f"file:{d}/serial.log", "-daemonize", "-pidfile", f"{d}/qemu.pid",
         "-audiodev", "none,id=snd"]
    if not a.no_cd:
        q += ["-drive", f"file={os.path.realpath(a.iso)},media=cdrom,readonly=on", "-boot", "once=d"]
    if not a.bios:
        code = "OVMF_CODE.secboot.4m.fd" if a.secboot else "OVMF_CODE.4m.fd"
        vars_ = os.path.join(d, "OVMF_VARS.4m.fd")
        if not os.path.exists(vars_):
            shutil.copy(os.path.join(OVMF, "OVMF_VARS.4m.fd"), vars_)
        q += ["-drive", f"if=pflash,format=raw,readonly=on,file={OVMF}/{code}",
              "-drive", f"if=pflash,format=raw,file={vars_}"]
        if a.secboot:
            q += ["-global", "driver=cfi.pflash01,property=secure,value=on"]
    if a.tpm:
        tpm = os.path.join(d, "tpm")
        os.makedirs(tpm, exist_ok=True)
        subprocess.run(["swtpm", "socket", "--tpm2", "--tpmstate", f"dir={tpm}",
                        "--ctrl", f"type=unixio,path={tpm}/sock", "--daemon"], check=True)
        q += ["-chardev", f"socket,id=tpm,path={tpm}/sock", "-tpmdev", "emulator,id=tpm0,chardev=tpm",
              "-device", "tpm-tis,tpmdev=tpm0"]
    subprocess.run(q, check=True)
    print(f"iso-vm: {a.name} runs ({'BIOS' if a.bios else 'UEFI'}), folder {d}")


def shot(a):
    path = os.path.realpath(a.file)
    QMP(a.name).cmd("screendump", filename=path, format="png")
    print(path)


KEYS = {" ": "spc", "\n": "ret", "\t": "tab", "-": "minus", "=": "equal", "[": "bracket_left",
        "]": "bracket_right", ";": "semicolon", "'": "apostrophe", "`": "grave_accent",
        "\\": "backslash", ",": "comma", ".": "dot", "/": "slash"}
SHIFTED = {"!": "1", "@": "2", "#": "3", "$": "4", "%": "5", "^": "6", "&": "7", "*": "8",
           "(": "9", ")": "0", "_": "minus", "+": "equal", "{": "bracket_left", "}": "bracket_right",
           ":": "semicolon", '"': "apostrophe", "~": "grave_accent", "|": "backslash",
           "<": "comma", ">": "dot", "?": "slash"}


def send(q, keys, hold=80):
    q.cmd("send-key", keys=[{"type": "qcode", "data": k} for k in keys], **{"hold-time": hold})
    time.sleep(0.12)


def key(a):
    q = QMP(a.name)
    for combo in a.keys:
        send(q, combo.split("-") if combo != "minus" else ["minus"])
        time.sleep(a.delay)


# German layout (the guest decides what a key means): character -> keys
DE = {"y": ["z"], "z": ["y"], "Y": ["shift", "z"], "Z": ["shift", "y"], "-": ["slash"],
      "_": ["shift", "slash"], "/": ["shift", "7"], "(": ["shift", "8"], ")": ["shift", "9"],
      "=": ["shift", "0"], "?": ["shift", "minus"], "+": ["bracket_right"], "*": ["shift", "bracket_right"],
      "~": ["alt_r", "bracket_right"], "#": ["backslash"], "'": ["shift", "backslash"],
      "<": ["less"], ">": ["shift", "less"], "|": ["alt_r", "less"], ";": ["shift", "comma"],
      ":": ["shift", "dot"], '"': ["shift", "2"], "&": ["shift", "6"], "$": ["shift", "4"],
      "@": ["alt_r", "q"], "!": ["shift", "1"], "%": ["shift", "5"], "{": ["alt_r", "7"],
      "}": ["alt_r", "0"], "[": ["alt_r", "8"], "]": ["alt_r", "9"], "\\": ["alt_r", "minus"]}


def type_(a):
    q = QMP(a.name)
    for ch in a.text:
        if a.layout == "de" and ch in DE:
            send(q, DE[ch])
        elif ch.isalpha() and ch.isupper():
            send(q, ["shift", ch.lower()])
        elif ch.isalnum():
            send(q, [ch])
        elif ch in KEYS:
            send(q, [KEYS[ch]])
        elif ch in SHIFTED:
            send(q, ["shift", SHIFTED[ch]])
        else:
            raise SystemExit(f"iso-vm: cannot type {ch!r}")


def click(a):
    q = QMP(a.name)
    w, h = (int(x) for x in a.res.split("x"))
    pos = [{"type": "abs", "data": {"axis": "x", "value": a.x * 32767 // (w - 1)}},
           {"type": "abs", "data": {"axis": "y", "value": a.y * 32767 // (h - 1)}}]
    q.cmd("input-send-event", events=pos)
    time.sleep(0.15)
    btn = "right" if a.right else "left"
    for _ in range(2 if a.double else 1):
        for down in (True, False):
            q.cmd("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": btn}}])
            time.sleep(0.06)


def stop(a):
    try:
        QMP(a.name).cmd("quit")
    except (FileNotFoundError, ConnectionRefusedError):
        pass
    tpm = os.path.join(vmdir(a.name), "tpm", "sock")
    if os.path.exists(tpm):   # swtpm ends when QEMU closes the socket; this is only a fallback
        subprocess.run(["swtpm_ioctl", "--unix", tpm, "-s"], capture_output=True)


def running(a):
    try:
        QMP(a.name).cmd("query-status")
    except (FileNotFoundError, ConnectionRefusedError):
        sys.exit(1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("start"); x.add_argument("name"); x.add_argument("--iso", default="")
    x.add_argument("--bios", action="store_true"); x.add_argument("--disk-gb", type=int, default=60)
    x.add_argument("--ram", type=int, default=6144); x.add_argument("--res", default="1920x1080")
    x.add_argument("--no-cd", action="store_true"); x.add_argument("--tpm", action="store_true")
    x.add_argument("--secboot", action="store_true")
    x.add_argument("--cpu", default="host", help="QEMU CPU model; EPYC for pictures without the host's CPU name")
    x.set_defaults(f=start)
    x = s.add_parser("shot"); x.add_argument("name"); x.add_argument("file"); x.set_defaults(f=shot)
    x = s.add_parser("key"); x.add_argument("name"); x.add_argument("keys", nargs="+")
    x.add_argument("--delay", type=float, default=0.3); x.set_defaults(f=key)
    x = s.add_parser("type"); x.add_argument("name"); x.add_argument("text")
    x.add_argument("--layout", choices=["us", "de"], default="us"); x.set_defaults(f=type_)
    x = s.add_parser("click"); x.add_argument("name"); x.add_argument("x", type=int); x.add_argument("y", type=int)
    x.add_argument("--right", action="store_true"); x.add_argument("--double", action="store_true")
    x.add_argument("--res", default="1920x1080"); x.set_defaults(f=click)
    x = s.add_parser("stop"); x.add_argument("name"); x.set_defaults(f=stop)
    x = s.add_parser("running"); x.add_argument("name"); x.set_defaults(f=running)
    a = p.parse_args()
    if a.cmd == "start" and not a.no_cd and not a.iso:
        p.error("start needs --iso or --no-cd")
    a.f(a)


if __name__ == "__main__":
    main()
