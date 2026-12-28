#!/bin/bash
# Runs only inside the disposable mmdebstrap userspace.
set -euo pipefail
[[ "$0" == "/tmp/check-rootfs.sh" && $EUID -eq 0 ]]
# Never regenerate the host initrd. Require an unprivileged user namespace.
read -r inside outside count < /proc/self/uid_map
(( inside == 0 && outside != 0 && count > 0 ))
[[ $(dpkg --print-architecture) == "arm64" ]]
grep -qx 'ID=kali' /etc/os-release
DEBIAN_FRONTEND=noninteractive dpkg --configure -a
audit=$(dpkg --audit)
[[ -z "$audit" ]]
apt-get check
for program in login agetty bash passwd useradd usermod chpasswd keyctl; do
  command -v "$program" >/dev/null
done
for config in login common-auth common-session common-account common-password; do
  [[ -s "/etc/pam.d/$config" ]]
done
getent passwd root >/dev/null
getent group sudo >/dev/null
[[ -s /etc/shadow && -x /usr/lib/aurora/aurora-firstboot ]]
manager=
target=graphical.target
case "$1" in
  minimal) target=multi-user.target ;;
  xfce)
    [[ -x /usr/bin/xfce4-session && -x /usr/bin/Xorg ]]
    manager=lightdm.service
    ;;
  gnome)
    [[ -s /usr/share/gnome-session/sessions/gnome-initial-setup.session ]]
    manager=gdm.service
    ;;
  *) exit 2 ;;
esac
if [[ $1 != "gnome" ]]; then
  [[ ! -e /etc/aurora/desktop-account-setup ]]
fi
if [[ -n ${manager:-} ]]; then
  [[ -s /usr/lib/systemd/system/$manager ]]
  ln -sfn "/usr/lib/systemd/system/$manager" /etc/systemd/system/display-manager.service
fi
for service in aurora-firstboot aurora-peripherals NetworkManager bluetooth systemd-timesyncd systemd-resolved; do
  systemctl --root=/ enable "$service.service"
  [[ $(systemctl --root=/ is-enabled "$service.service") == "enabled" ]]
done
systemctl --root=/ set-default "$target"
[[ $(systemctl --root=/ get-default) == "$target" ]]
install -d -m 0755 /var/lib/aurora/firstboot
touch /var/lib/aurora/firstboot/pending
[[ -s /usr/lib/systemd/system/getty@.service ]]
[[ -s /usr/lib/systemd/system/aurora-firstboot.service ]]
[[ -s /etc/apt/preferences.d/aurora.pref ]]
shopt -s nullglob
kernels=(/boot/vmlinuz-*-aurora)
(( ${#kernels[@]} == 1 ))
version=${kernels[0]#/boot/vmlinuz-}
[[ $version == "7.4.0-aurora24" ]]
grep -qx CONFIG_ARM64_16K_PAGES=y "/boot/config-$version"
grep -qx CONFIG_APPLE_MAILBOX=y "/boot/config-$version"
dtb="/usr/lib/modules/$version/dtb/apple/t8142-j813.dtb"
[[ -n "$dtb" && -s "$dtb" ]]
if [[ ${2:-} == "userspace" ]]; then
  echo "Userspace checks only. Persistent boot has not been validated." >&2
  exit 0
fi
image="/boot/initrd.img-$version"
# This archive is still a userspace candidate. Never invent a layout for dracut.
if [[ ! -s /etc/aurora/image-layout ]]; then
  echo "Userspace only. No approved Aurora layout for persistent boot." >&2
  exit 2
fi
dracut --no-hostonly --add "aurora-root" --force --add-drivers "nvme-apple btrfs dm-crypt" "$image" "$version"
listing=$(lsinitrd "$image")
for required in etc/aurora/image-layout usr/lib/aurora/aurora-initrd-root; do
  grep -Fq " $required" <<< "$listing"
done
for driver in 'nvme[-_]apple' 'btrfs' 'dm[-_]crypt'; do
  grep -Eq "/$driver[.]ko([.](xz|gz|zst))?$" <<< "$listing"
done
for module in aurora-root aurora-display aurora-early-kms aurora-usb4; do
  grep -Eq "^[[:space:]]*$module[[:space:]]*$" <<< "$listing"
done
