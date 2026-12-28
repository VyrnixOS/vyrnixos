<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-hwdetect

Detects the CPU and the graphics cards of a computer and names the VyrnixOS hardware module packages that fit. It is a plain Bash program that needs only Arch's `base` (no `pciutils`), so it also runs in the live system and in a chroot.

## Use

| Command | What it does |
|---|---|
| `vyrnix-hwdetect` | shows CPU, GPUs, ROCm override, the modules and the ONNX Runtime build (installed or missing) |
| `vyrnix-hwdetect --json` | the same as JSON, for the installer |
| `sudo vyrnix-hwdetect --install` | installs the missing modules and ONNX Runtime with `pacman -S --needed` and writes the ROCm override file |
| `vyrnix-hwdetect --hint` | prints only missing modules (used by the pacman hook) |
| `--root DIR` | reads `DIR/proc`, `DIR/sys` and `DIR/var/lib/pacman`, writes into `DIR/etc` (tests, installer target) |

It runs in three ways:

1. as a command (above);
2. once on the first boot with a network: `vyrnix-hwdetect-firstboot.service` installs the missing modules and then writes `/var/lib/vyrnix/hwdetect-firstboot.done`. When that fails, for example because the network is not up yet, it tries again after 30 seconds, then at growing intervals up to one hour, and at the next boot. Log: `journalctl -u vyrnix-hwdetect-firstboot`. To run it again, delete the marker; to switch it off, `systemctl mask vyrnix-hwdetect-firstboot`;
3. after every install or update of `linux-vyrnix`, a pacman hook names missing modules. A hook cannot install packages.

## What it detects

| Hardware | How | Module |
|---|---|---|
| AMD CPU | `vendor_id AuthenticAMD` in `/proc/cpuinfo` | `vyrnix-module-amd-cpu` |
| AMD mobile APU | AMD CPU, model name contains "Radeon" (APU with integrated graphics) and a system battery (`/sys/class/power_supply`, type `Battery`, scope not `Device`) | `vyrnix-module-amd-mobile` in addition |
| Intel CPU | `vendor_id GenuineIntel` | `vyrnix-module-intel-cpu` |
| AMD GPU | PCI class `03xxxx`, vendor `1002` | `vyrnix-module-amd-gpu` |
| Intel GPU | vendor `8086` | `vyrnix-module-intel-gpu` |
| NVIDIA GPU, Turing or newer | vendor `10de`, device ID from `1e00` (NVIDIA driver 620 and `nvidia-open` support only these, NVIDIA README, appendix A) | `vyrnix-module-nvidia` |

Computers with several GPUs get several modules (for example an Intel notebook with an NVIDIA GPU). An unknown GPU gets no module and no error.

## ROCm override

Arch builds its ROCm libraries for a fixed list of GPUs (`rocm-supported-gfx` in the package `rocm-toolchain`; rocBLAS only for `gfx900`, `gfx906`, `gfx908`, `gfx90a` among the gfx9 GPUs). For the GPUs below there is a GPU with the same instruction set whose code they can run (LLVM AMDGPU documentation, generic targets `gfx9-generic` and `gfx10-3-generic`). `vyrnix-hwdetect --install` then writes `HSA_OVERRIDE_GFX_VERSION` to `/etc/environment.d/50-vyrnix-rocm.conf`. Systemd user sessions read that file (`environment.d(5)`), and so does `vyrnix-session`.

| GPU (gfx target) | Examples | Override |
|---|---|---|
| `gfx902`, `gfx909` | Raven Ridge, Picasso (APU) | `9.0.0` |
| `gfx90c` | Renoir, Lucienne, Cezanne, Barcelo (APU) | `9.0.0` |
| `gfx1032` | Navi 23 (RX 6600 series) | `10.3.0` |
| `gfx1033` | Van Gogh (APU) | `10.3.0` |
| `gfx1034` | Navi 24 (RX 6400, 6500) | `10.3.0` |

The gfx target comes from the kernel (`/sys/class/kfd/kfd/topology/nodes/*/properties`, `gfx_target_version`), so the `amdgpu` driver must be loaded. GPUs that Arch's ROCm supports never get an override. If two AMD GPUs need different values, none is set (the variable applies to all GPUs of a program). GPUs older than gfx9 (for example Polaris, RX 400/500) have no ROCm at all; they get no override.

The file is generated and not owned by any package. When no override is needed anymore, `--install` removes it again.

## ONNX Runtime

Arch builds ONNX Runtime once per accelerator: `onnxruntime-cpu`, `onnxruntime-rocm`, `onnxruntime-cuda` and the AVX2 builds `-opt-rocm`, `-opt-cuda`. All of them provide and conflict with `onnxruntime`, so a system has exactly one. A package cannot choose by hardware, and a notebook with two GPUs gets two modules, so `vyrnix-hwdetect` chooses (decision 2026-12-11): the strongest GPU wins.

| Hardware | Build |
|---|---|
| NVIDIA GPU with `vyrnix-module-nvidia` (also next to an AMD or Intel GPU) | `onnxruntime-cuda` |
| otherwise an AMD GPU | `onnxruntime-rocm` |
| everything else | `onnxruntime-cpu` |

An installed `-opt-` build counts as the same as the plain one. If a different build is installed, `sudo vyrnix-hwdetect --install` swaps it: pacman asks whether the old one may be removed. Without questions (`--firstboot`, `--yes`) nothing is swapped, because pacman would answer that question with no and fail; the output says how to swap it by hand.

## Tests

`tests/run-tests.sh` builds fake computers (`/proc/cpuinfo`, `/sys/bus/pci`, `/sys/class/kfd`, `/sys/class/power_supply`) under a temporary directory and checks the JSON output: Ryzen notebook APU, Renoir notebook (override), Ryzen desktop with AMD GPU, desktop APU with only a mouse battery, AMD CPU with NVIDIA GPU, Intel with Intel GPU, Intel notebook with NVIDIA, old AMD GPU (override 10.3.0), Polaris without ROCm, two different AMD GPUs, Pascal NVIDIA, unknown GPU, empty machine, Ryzen APU with NVIDIA (one ONNX build: CUDA). Several cases also check the ONNX Runtime choice, including a wrong build that is already installed. No root and no real hardware needed.

## Undo

- `pacman -R <module>` removes a module package.
- `sudo rm /etc/environment.d/50-vyrnix-rocm.conf` removes the ROCm override (effective at the next login).
- `sudo systemctl mask vyrnix-hwdetect-firstboot` switches the first-boot run off.

## License

MIT (see `LICENSE`).
