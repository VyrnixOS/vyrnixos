<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# VyrnixOS hardware modules

Small packages that bring the drivers, firmware and settings for one kind of hardware. `vyrnix-hwdetect` finds out which of them a computer needs (`sudo vyrnix-hwdetect --install`). Mixed systems get several of them, for example an AMD processor with an NVIDIA graphics card gets `vyrnix-module-amd-cpu` and `vyrnix-module-nvidia`.

| Package | For | Brings |
|---|---|---|
| `vyrnix-module-amd-cpu` | every AMD processor | `amd-ucode` |
| `vyrnix-module-amd-mobile` | AMD notebook APUs (Ryzen with Radeon graphics) | `ryzenadj`, `ryzen_smu-dkms` (built against `linux-vyrnix-headers`), the unit `vyrnix-ryzenadj.service` |
| `vyrnix-module-amd-gpu` | AMD graphics | `linux-firmware-amdgpu`, `mesa` (OpenGL and VA-API video), `vulkan-radeon`, `vulkan-mesa-layers`, `xf86-video-amdgpu`, ROCm (`rocm-opencl-runtime`, `rocm-hip-runtime`), tools (`mesa-utils`, `vulkan-tools`, `clinfo`, `libva-utils`), Xorg drop-in `20-amdgpu.conf` |
| `vyrnix-module-intel-cpu` | every Intel processor | `intel-ucode`, `thermald` (enabled) |
| `vyrnix-module-intel-gpu` | Intel graphics | `linux-firmware-intel`, `mesa`, `vulkan-intel`, `intel-media-driver` |
| `vyrnix-module-nvidia` | NVIDIA graphics, Turing (GTX 16, RTX 20) and newer | `nvidia-open-dkms`, `nvidia-utils`, `linux-firmware-nvidia`, `linux-vyrnix-headers` |

`vyrnix-module-amd-gpu` replaces the former meta package `vyrnix-gpu-amd` on update.

32-bit drivers for games (`lib32-vulkan-radeon` and so on) come with `vyrnix-gaming`.

ONNX Runtime is in no module. Arch builds it per accelerator (`onnxruntime-cpu`, `-rocm`, `-cuda`), the builds conflict with each other, and a notebook with two GPUs gets two modules. `vyrnix-hwdetect` therefore installs exactly one build, for the strongest GPU: NVIDIA gets `onnxruntime-cuda`, AMD `onnxruntime-rocm`, everything else `onnxruntime-cpu`.

## Settings

| File | Package | What and why |
|---|---|---|
| `vyrnix-ryzenadj`, `vyrnix-ryzenadj.service` | amd-mobile | `ryzenadj --max-performance` at boot and after every wake-up, on mains and battery. It selects the firmware's maximum performance mode and changes no power or temperature limit. If ryzenadj cannot do it, it says so in the journal and the boot goes on. An enabled `ryzenadj.service` of the administrator takes precedence. |
| `ryzen_smu.conf` (`/usr/lib/modules-load.d/vyrnix-ryzen_smu.conf`) | amd-mobile | loads `ryzen_smu`, which ryzenadj prefers to `/dev/mem` |
| `20-amdgpu.conf` (`/usr/share/X11/xorg.conf.d/`) | amd-gpu | Xorg `TearFree`: no tearing, also without a compositor |
| link `multi-user.target.wants/thermald.service` | intel-cpu | starts Arch's `thermald.service` unchanged |

Not set, on purpose:

- **Intel and NVIDIA under Xorg:** Arch's `modesetting` driver (used for Intel) has no TearFree in xorg-server 21.1. NVIDIA's counterpart, `ForceFullCompositionPipeline`, slows some OpenGL programs and breaks some games. The VyrnixOS X11 sessions run `picom` with vsync instead.
- **NVIDIA kernel options:** `nvidia-utils` already blacklists `nouveau`, and `nvidia-drm` enables `modeset` and `fbdev` by default.
- **Environment variables:** none except the ROCm override from `vyrnix-hwdetect`. Mesa and the drivers pick the right video driver and shader cache themselves. Experimental switches (`RADV_PERFTEST`, forcing `mesa_glthread`, `AMD_DEBUG`, `__GL_THREADED_OPTIMIZATIONS`) can break programs and are not set.
- **Power limits:** STAPM, PPT and temperature limits stay as the firmware sets them. `power_dpm_force_performance_level` is never forced to `high`.

## Undo

- `pacman -R <package>` removes a module; drivers that other packages need stay.
- `sudo systemctl mask vyrnix-ryzenadj` switches the ryzenadj unit off; removing `ryzen_smu-dkms` unloads the module after a reboot.
- `sudo systemctl mask thermald` switches thermald off.

## License

MIT (see `LICENSE`). The packages pulled in keep their own licenses.
