#!/bin/bash
set -euo pipefail
[[ $(uname -s) == "Linux" && $(uname -m) == "aarch64" && $EUID -ne 0 ]]
[[ $(getconf PAGESIZE) == "16384" && $(dpkg --print-architecture) == "arm64" ]]
grep -qx 'ID=debian' /etc/os-release
grep -Fzxq 'apple,j813' /proc/device-tree/compatible
here=$(cd "$(dirname "$0")" && pwd)
(cd "$here" && sha256sum -c SHA256SUMS)
for profile in minimal xfce gnome; do
  bash "$here/build-rootfs.sh" "$profile" "$here/indexes" --userspace-only
done
