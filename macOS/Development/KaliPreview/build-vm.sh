#!/bin/bash
# Disposable guest only. Native J813 qualification remains separate.
set -euo pipefail
profiles=(minimal xfce gnome)
if (( $# )); then
  (( $# == 1 )) || exit 2
  case "$1" in
    minimal|xfce|gnome) profiles=("$1") ;;
    *) exit 2 ;;
  esac
fi
[[ $(uname -s) == "Linux" && $(uname -m) == "aarch64" ]]
(( EUID != 0 ))
[[ $(getconf PAGESIZE) == "16384" && $(dpkg --print-architecture) == "arm64" ]]
grep -qx 'ID=debian' /etc/os-release
case "$(systemd-detect-virt --vm)" in
  kvm|qemu) ;;
  *) echo "Disposable QEMU/KVM guest required" >&2; exit 2 ;;
esac
here=$(cd "$(dirname "$0")" && pwd -P)
(cd "$here" && sha256sum -c SHA256SUMS)
for profile in "${profiles[@]}"; do
  bash "$here/build-rootfs.sh" "$profile" "$here/indexes" --userspace-only
done
