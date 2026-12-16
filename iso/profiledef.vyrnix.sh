# shellcheck shell=bash disable=SC2034,SC2154
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
#
# VyrnixOS values on top of Arch's releng profile; tools/build-iso.sh appends
# this file to profiledef.sh. Not set here = as in releng (boot modes
# bios.syslinux and uefi.systemd-boot, squashfs).
iso_name="vyrnixos"
iso_label="VYRNIX_$(date --utc --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y%m)"
iso_publisher="VyrnixOS <https://vyrnixos.org>"
iso_application="VyrnixOS live system and installer"
install_dir="vyrnix"
# files of releng we leave out must not keep their entry
unset 'file_permissions[/root/.automated_script.sh]' 'file_permissions[/usr/local/bin/choose-mirror]' \
      'file_permissions[/usr/local/bin/Installation_guide]'
# zstd instead of Arch's xz: the ISO is 5 % larger, but unpacking with one
# thread took 21 s instead of 56 s
airootfs_image_tool_options=('-comp' 'zstd' '-Xcompression-level' '19' '-b' '1M')
