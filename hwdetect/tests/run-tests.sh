#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Tests for vyrnix-hwdetect without root and without real hardware: every
# case builds a fake /proc and /sys under a temporary root and compares
# the JSON output (python3 parses it) with the expected modules and ROCm
# override. Run: hwdetect/tests/run-tests.sh
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
BIN=$HERE/../vyrnix-hwdetect
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FAIL=0 N=0

# machine <name> <cpu vendor_id> <model name>
machine() {
    R=$T/$1; mkdir -p "$R/proc" "$R/sys/bus/pci/devices" "$R/sys/class/power_supply"
    printf 'processor\t: 0\nvendor_id\t: %s\nmodel name\t: %s\n' "$2" "$3" > "$R/proc/cpuinfo"
}
# battery: system battery
battery() { local d=$R/sys/class/power_supply/BAT0; mkdir -p "$d"; echo Battery > "$d/type"; echo System > "$d/scope"; }
peripheral_battery() { local d=$R/sys/class/power_supply/hidpp_battery_0; mkdir -p "$d"; echo Battery > "$d/type"; echo Device > "$d/scope"; }
# gpu <address> <vendor> <device> [gfx_target_version] [class]
gpu() {
    local d=$R/sys/bus/pci/devices/$1; mkdir -p "$d"
    echo "${5:-0x030000}" > "$d/class"; echo "0x$2" > "$d/vendor"; echo "0x$3" > "$d/device"
    if [ -n "${4:-}" ]; then
        local bus=$((16#${1:5:2})) dev=$((16#${1:8:2})) fn=${1:11:1}
        mkdir -p "$R/sys/class/kfd/kfd/topology/nodes"; local n; n=$(find "$R/sys/class/kfd/kfd/topology/nodes" -mindepth 1 -maxdepth 1 | wc -l)
        mkdir -p "$R/sys/class/kfd/kfd/topology/nodes/$n"
        printf 'gfx_target_version %s\nlocation_id %d\ndomain 0\n' "$4" $(((bus << 8) | (dev << 3) | fn)) \
            > "$R/sys/class/kfd/kfd/topology/nodes/$n/properties"
    fi
}
# installed <package>: fake pacman database entry
installed() { mkdir -p "$R/var/lib/pacman/local/$1-1.0-1"; printf '%%NAME%%\n%s\n' "$1" > "$R/var/lib/pacman/local/$1-1.0-1/desc"; }

# expect <name> <modules, space separated> <rocm override or null> [missing modules]
# (the environment variable ONNX="<package> <state> [other]" also checks the ONNX Runtime choice)
expect() {
    N=$((N + 1))
    local out; out=$("$BIN" --root "$R" --json)
    if python3 -I -c '
import json, sys
d = json.loads(sys.argv[1])
mods = [m["name"] for m in d["modules"]]
want = sys.argv[2].split()
rocm = None if sys.argv[3] == "null" else sys.argv[3]
missing = sorted(m["name"] for m in d["modules"] if not m["installed"])
args = [a for a in sys.argv[4:] if not a.startswith("onnx=")]
want_missing = sorted(args[0].split()) if args else sorted(want)
ok = mods == want and d["rocm_override"] == rocm and missing == want_missing
o = d["onnxruntime"]
if sys.argv[-1].startswith("onnx="):
    w = sys.argv[-1][5:].split()
    ok = ok and [o["package"], o["state"]] == w[:2] and o["other"] == (w[2] if len(w) > 2 else None)
if not ok:
    print("   got modules", mods, "rocm", d["rocm_override"], "missing", missing, "onnx", o, "notes", d["notes"])
sys.exit(0 if ok else 1)
' "$out" "$2" "$3" "${@:4}" ${ONNX:+"onnx=$ONNX"}; then
        echo "ok   $1"
    else
        echo "FAIL $1"; FAIL=$((FAIL + 1))
    fi
}

machine ryzen-notebook AuthenticAMD "AMD Ryzen 7 7840U w/ Radeon 780M Graphics"
battery; gpu 0000:c4:00.0 1002 15bf 110300
ONNX="onnxruntime-rocm missing" expect "Ryzen notebook APU (Phoenix, gfx1103 supported)" "vyrnix-module-amd-cpu vyrnix-module-amd-mobile vyrnix-module-amd-gpu" null

machine renoir-notebook AuthenticAMD "AMD Ryzen 5 PRO 4650U with Radeon Graphics"
battery; gpu 0000:06:00.0 1002 1636 90012; installed vyrnix-module-amd-cpu
expect "Renoir notebook (gfx90c, override 9.0.0, one module installed)" "vyrnix-module-amd-cpu vyrnix-module-amd-mobile vyrnix-module-amd-gpu" 9.0.0 "vyrnix-module-amd-mobile vyrnix-module-amd-gpu"

machine ryzen-desktop AuthenticAMD "AMD Ryzen 7 7700X 8-Core Processor"
gpu 0000:03:00.0 1002 744c 110000
expect "Ryzen desktop with AMD GPU (RX 7900, gfx1100)" "vyrnix-module-amd-cpu vyrnix-module-amd-gpu" null

machine desktop-apu-no-battery AuthenticAMD "AMD Ryzen 5 5600G with Radeon Graphics"
peripheral_battery; gpu 0000:30:00.0 1002 1638 90012
expect "Desktop APU, only a mouse battery (not mobile, override 9.0.0)" "vyrnix-module-amd-cpu vyrnix-module-amd-gpu" 9.0.0

machine amd-nvidia AuthenticAMD "AMD Ryzen 9 7950X 16-Core Processor"
gpu 0000:01:00.0 10de 2684
ONNX="onnxruntime-cuda missing" expect "AMD CPU with NVIDIA GPU (RTX 4090)" "vyrnix-module-amd-cpu vyrnix-module-nvidia" null

machine intel-intel GenuineIntel "13th Gen Intel(R) Core(TM) i5-1335U"
battery; gpu 0000:00:02.0 8086 a7a1; installed onnxruntime-opt-cuda
ONNX="onnxruntime-cpu other onnxruntime-opt-cuda" expect "Intel with Intel GPU (notebook), wrong ONNX build installed" "vyrnix-module-intel-cpu vyrnix-module-intel-gpu" null

machine intel-nvidia-optimus GenuineIntel "12th Gen Intel(R) Core(TM) i7-12700H"
battery; gpu 0000:00:02.0 8086 46a6; gpu 0000:01:00.0 10de 25a0 "" 0x030200
ONNX="onnxruntime-cuda missing" expect "Intel with NVIDIA, notebook with two GPUs (3D controller)" "vyrnix-module-intel-cpu vyrnix-module-intel-gpu vyrnix-module-nvidia" null

machine old-amd-gpu AuthenticAMD "AMD Ryzen 5 3600 6-Core Processor"
gpu 0000:0a:00.0 1002 73ff 100302
expect "Old AMD GPU without official ROCm (RX 6600, gfx1032, override 10.3.0)" "vyrnix-module-amd-cpu vyrnix-module-amd-gpu" 10.3.0

machine polaris AuthenticAMD "AMD Ryzen 5 2600 Six-Core Processor"
gpu 0000:08:00.0 1002 67df
expect "AMD GPU without ROCm at all (RX 580, no KFD node)" "vyrnix-module-amd-cpu vyrnix-module-amd-gpu" null

machine mixed-amd AuthenticAMD "AMD Ryzen 7 5700G with Radeon Graphics"
gpu 0000:30:00.0 1002 1638 90012; gpu 0000:03:00.0 1002 744c 110000
expect "Two AMD GPUs, one supported: no override" "vyrnix-module-amd-cpu vyrnix-module-amd-gpu" null

machine old-nvidia GenuineIntel "Intel(R) Core(TM) i7-8700K CPU @ 3.70GHz"
gpu 0000:01:00.0 10de 1b80
ONNX="onnxruntime-cpu missing" expect "Pascal NVIDIA (GTX 1080): no module, ONNX on the CPU" "vyrnix-module-intel-cpu" null

machine unknown-gpu GenuineIntel "Intel(R) Xeon(R) CPU"
gpu 0000:00:01.0 1af4 1050
expect "Unknown GPU (virtio): no GPU module, no error" "vyrnix-module-intel-cpu" null

machine empty other ""
expect "Nothing known (no CPU vendor, no GPU)" "" null

machine ryzen-nvidia-notebook AuthenticAMD "AMD Ryzen 9 7940HS w/ Radeon 780M Graphics"
battery; gpu 0000:c4:00.0 1002 15bf 110300; gpu 0000:01:00.0 10de 2820 "" 0x030200; installed onnxruntime-opt-cuda
ONNX="onnxruntime-cuda installed" expect "Ryzen APU with NVIDIA (two GPU modules, one ONNX build: CUDA, -opt- twin counts)" "vyrnix-module-amd-cpu vyrnix-module-amd-mobile vyrnix-module-nvidia vyrnix-module-amd-gpu" null

# --hint prints nothing when all modules and ONNX Runtime are installed
N=$((N + 1))
machine all-installed GenuineIntel "Intel(R) Core(TM) i5"
gpu 0000:00:02.0 8086 a7a1; installed vyrnix-module-intel-cpu; installed vyrnix-module-intel-gpu; installed onnxruntime-cpu
if [ -z "$("$BIN" --root "$R" --hint)" ]; then echo "ok   --hint silent when nothing is missing"; else echo "FAIL --hint"; FAIL=$((FAIL + 1)); fi

echo "$((N - FAIL))/$N passed"
[ $FAIL -eq 0 ]
