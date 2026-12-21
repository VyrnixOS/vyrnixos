#!/bin/bash
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# Graphics card for the VyrnixOS panels (package vyrnix-skel): icon and,
# where the driver reports it, the load; the maker goes to the tooltip
# only, so the pill stays short. AMD: gpu_busy_percent of amdgpu;
# NVIDIA: nvidia-smi (comes with nvidia-utils); Intel: maker only. With
# several GPUs the first one that reports a load is shown, else the first.
# Prints nothing without a GPU.
#   gpu.sh          JSON for waybar
#   gpu.sh --plain  text only, for polybar
SYS=${VYRNIX_SYS:-/sys}
first="" best="" firstname="" bestname=""
for d in "$SYS"/class/drm/card[0-9]*/device; do
    [ -r "$d/vendor" ] || continue
    case $(cat "$d/vendor") in
        0x1002) name=AMD; busy=$(cat "$d/gpu_busy_percent" 2>/dev/null) ;;
        0x8086) name=Intel; busy="" ;;
        0x10de) name=NVIDIA
                busy=$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits 2>/dev/null | head -n 1) ;;
        *) continue ;;
    esac
    # Only a plain number counts as a load: nvidia-smi prints its error
    # message on stdout when nvidia-utils is installed but no NVIDIA
    # driver is loaded (e.g. pulled in as a vulkan-driver provider).
    case $busy in *[!0-9]*) busy="" ;; esac
    text="󰢮${busy:+  ${busy}%}"
    [ -n "$first" ] || { first=$text; firstname=$name; }
    if [ -n "$busy" ]; then best=$text; bestname=$name; break; fi
done
text=${best:-$first} name=${bestname:-$firstname}
[ -n "$text" ] || exit 0
if [ "${1:-}" = --plain ]; then
    printf '%s\n' "$text"
else
    printf '{"text":"%s","tooltip":"%s"}\n' "$text" "$name"
fi
