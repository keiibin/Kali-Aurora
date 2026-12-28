#!/bin/bash
# Only in a disposable ARM64 VM without physical disk passthrough.
set -euo pipefail
[[ $(uname -s) == "Linux" && $(uname -m) == "aarch64" && $EUID -eq 0 ]]
case "$(systemd-detect-virt --vm)" in
  kvm|qemu) ;;
  *) echo "Disposable QEMU/KVM guest required" >&2; exit 2 ;;
esac
[[ $# -eq 2 && $1 =~ ^(minimal|xfce|gnome)$ ]]
profile=$1
here=$(cd "$(dirname "$0")" && pwd -P)
input=$(cd "$2" && pwd -P)
(cd "$here" && sha256sum -c SHA256SUMS)
(
  cd "$input"
  for file in seeds.json userspace.json userspace-only.tar SHA256SUMS; do
    [[ -f $file && ! -L $file ]]
  done
  sha256sum userspace-only.tar seeds.json userspace.json | cmp - SHA256SUMS
  python3 -B "$here/check_userspace.py" userspace-only.tar seeds.json | cmp - userspace.json
  python3 -c 'import json,sys; sys.exit(json.load(open("userspace.json"))["profile"] != "kali-" + sys.argv[1])' "$profile"
)
work=$(mktemp -d "$PWD/kali-$profile-image.XXXXXXXX")
echo "Temporary VM workspace: $work"
image=$work/aurora.raw
root=$work/root
out=$work/kali-$profile
mkdir "$root"
truncate -s 16G "$image"
[[ -f $image && ! -L $image ]]
printf 'label: gpt\nsector-size: 4096\n\nstart=2048,size=131072,type=U\nsize=262144,type=BC13C2FF-59E6-4262-A352-B275FD6F7172\ntype=B921B045-1DF0-41C3-AF44-4C6F280D3FAE\n' | sfdisk --sector-size 4096 "$image"
loop=$(losetup --find --show --partscan --sector-size 4096 "$image")
[[ $loop =~ ^/dev/loop[0-9]+$ ]]
detach() {
  if mountpoint -q "$root"; then
    umount -R "$root" || return 1
  fi
  losetup -d "$loop"
}
trap detach EXIT
udevadm settle
[[ $(losetup --noheadings --output BACK-FILE "$loop") == "$image" ]]
for number in 1 2 3; do
  [[ -b ${loop}p$number && $(lsblk -ndo PKNAME "${loop}p$number") == "${loop##*/}" ]]
done
mkfs.vfat -F32 -n AURORA_EFI "${loop}p1"
mkfs.ext4 -L AURORA_BOOT -O metadata_csum_seed "${loop}p2"
mkfs.btrfs -L AURORA_ROOT -s 4096 -n 16384 "${loop}p3"
mount "${loop}p3" "$root"
btrfs subvolume create "$root/root"
btrfs subvolume create "$root/home"
umount "$root"
mount -o subvol=root,compress=zstd:1 "${loop}p3" "$root"
mount --make-private "$root"
mkdir "$root/boot"
mount "${loop}p2" "$root/boot"
tar --numeric-owner --xattrs -xpf "$input/userspace-only.tar" -C "$root"
for path in boot/efi dev proc sys run; do
  [[ ! -L $root/$path ]]
  mkdir -p "$root/$path"
done
mount "${loop}p1" "$root/boot/efi"
mount --rbind /dev "$root/dev"
mount --make-rslave "$root/dev"
mount -t proc proc "$root/proc"
mount -t sysfs sysfs "$root/sys"
mount -t tmpfs tmpfs "$root/run"
root_id=$(blkid -s UUID -o value "${loop}p3")
boot_id=$(blkid -s UUID -o value "${loop}p2")
efi_id=$(blkid -s UUID -o value "${loop}p1")
printf 'UUID=%s / btrfs subvol=root,compress=zstd:1 0 0\nUUID=%s /home btrfs subvol=home,compress=zstd:1 0 0\nUUID=%s /boot ext4 defaults 0 2\nUUID=%s /boot/efi vfat umask=0077 0 2\n' "$root_id" "$root_id" "$boot_id" "$efi_id" > "$root/etc/fstab"
KALI_DESKTOP="$profile" LC_ALL=C chroot "$root" /bin/bash -eu <<'GUEST'
grep -qx 'ID=kali' /etc/os-release
getent group wheel >/dev/null || groupadd --system wheel
[[ -e /usr/share/aura/monitor-free ]]
[[ -f /etc/default/grub ]] || cp /usr/share/grub/default/grub /etc/default/grub
printf '\nGRUB_DISABLE_OS_PROBER=true\nGRUB_CMDLINE_LINUX_DEFAULT="quiet loglevel=3 console=tty0"\n' >> /etc/default/grub
kernels=(/usr/lib/modules/*)
(( ${#kernels[@]} == 1 ))
version=${kernels[0]##*/}
[[ $version == "7.4.0-aurora24" ]]
dracut --force "/boot/initrd.img-$version" "$version"
grub-install --target=arm64-efi --efi-directory=/boot/efi --removable --no-nvram
update-grub
grep -Eq '^\s*linux\s.*\suser4k=on(\s|$)' /boot/grub/grub.cfg
mkdir -p /boot/efi/m1n1
update-aura /boot/efi/m1n1/boot.bin
rm -f /etc/ssh/ssh_host_* /var/lib/systemd/random-seed /etc/hostname /etc/brlapi.key \
  /etc/ssl/private/ssl-cert-snakeoil.key /etc/ssl/certs/ssl-cert-snakeoil.pem
find /etc/ssl/certs -maxdepth 1 -lname ssl-cert-snakeoil.pem -delete
printf 'uninitialized\n' > /etc/machine-id
mkdir -p /var/lib/dbus
ln -sfn /etc/machine-id /var/lib/dbus/machine-id
if [[ $KALI_DESKTOP == "xfce" ]]; then
  mkdir -p /etc/systemd/system-preset
  printf 'enable lightdm.service\n' > /etc/systemd/system-preset/79-kali-lightdm.preset
fi
systemctl preset-all --preset-mode=full
systemctl enable NetworkManager bluetooth aurora-peripherals systemd-resolved aurora-firstboot
install -d /etc/NetworkManager/conf.d
printf '[main]\ndns=systemd-resolved\n' > /etc/NetworkManager/conf.d/20-aurora-dns.conf
ln -sfn /run/systemd/resolve/stub-resolv.conf /etc/resolv.conf
if [[ $KALI_DESKTOP == "minimal" ]]; then
  systemctl set-default multi-user.target
else
  manager=lightdm
  if [[ $KALI_DESKTOP == "gnome" ]]; then
    manager=gdm
    printf 'aurora\n' > /etc/hostname
  fi
  ln -sfn "/usr/lib/systemd/system/$manager.service" /etc/systemd/system/display-manager.service
  systemctl set-default graphical.target
fi
apt-get clean
GUEST
detach
trap - EXIT
bash "$here/finalize-image" "$image" "kali-$profile" "$out"
python3 "$here/prepare-ctxr-stage2.py" "$out/esp/m1n1"
cmp "$out/esp/m1n1/boot-j813.bin" "$out/esp/m1n1/boot-ctxr-j813.bin"
python3 -c 'import json,sys; sys.exit(json.load(open(sys.argv[1]))["install_ids"] != 1)' "$out/image.json"
if grep -q -- ' -> busybox$' "$out/initramfs-inventory.txt"; then exit 1; fi
for module in appledrm mux-apple-display-crossbar i2c-pasemi-platform tps6598x sn201202x phy-apple-atc phy-apple-t6040-usb2 atc-t6050-dp phy-apple-dptx; do
  grep -Eq "/$module[.]ko([.](gz|xz|zst))?$" "$out/initramfs-inventory.txt"
done
btrfs check --readonly "$out/root.img"
e2fsck -fn "$out/boot.img"
printf 'Review only: %s\n' "$out"
