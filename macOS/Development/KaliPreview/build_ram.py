"""Offline macOS builder for a diagnostic AArch64 UKI. No disk device access."""
import gzip
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from verify_inputs import ROOT, verify

CACHE = ROOT.parents[1] / ".build/kali-beta1"
KERNEL = "7.3.0-11-aurora"
INIT = b"""#!/bin/sh
export PATH=/bin
busybox mount -t devtmpfs devtmpfs /dev
exec </dev/console >/dev/console 2>&1
busybox mount -t proc proc /proc
busybox mount -t sysfs -o ro sysfs /sys
busybox --install -s /bin
echo 'Kali Aurora ARM64 Beta 1 | RAM diagnostics only'
cat /etc/os-release
uname -a
echo 'Device tree:'
cat /proc/device-tree/model
echo
echo 'No installation. No persistent root or network configured.'
while true; do
    busybox sleep 3600
done
"""


def package_files(record, names):
    source = CACHE / "inputs" / Path(record["Filename"]).name
    verify(source, record)
    archive = subprocess.check_output(["/usr/bin/tar", "-xOf", source, "data.tar.xz"])
    return [subprocess.check_output(
        ["/usr/bin/tar", "-xOf", "-", "./" + name], input=archive
    ) for name in names]


def initramfs(busybox, release, modules=None):
    # Linux newc records have four-byte alignment and zero timestamps.
    output = bytearray()
    entries = [(d, 0o40755, b"") for d in ("bin", "etc", "dev", "proc", "sys", "tmp")]
    parents = {str(d) for name in modules or {} for d in Path(name).parents if str(d) != "."}
    entries.extend((d, 0o40755, b"") for d in sorted(parents))
    for name, data in sorted((modules or {}).items()):
        entries.append((name, 0o100644, data))
    entries.extend([
        ("dev/console", 0o20600, b""),
        ("bin/busybox", 0o100755, busybox),
        ("bin/sh", 0o120777, b"busybox"),
        ("etc/os-release", 0o100644, release),
        ("init", 0o100755, INIT),
        ("TRAILER!!!", 0, b""),
    ])
    for ino, (name, mode, content) in enumerate(entries, 1):
        major, minor = (5, 1) if name == "dev/console" else (0, 0)
        fields = (ino, mode, 0, 0, 1, 0, len(content), 0, 0, major, minor, len(name) + 1, 0)
        output.extend(b"070701" + "".join(f"{n:08x}" for n in fields).encode())
        for value in (name.encode() + b"\0", content):
            output.extend(value)
            output.extend(bytes(-len(output) % 4))
    return gzip.compress(output, mtime=0)


def pe_offset(data):
    pe = struct.unpack_from("<I", data, 60)[0]
    if data[:2] != b"MZ" or data[pe:pe+6] != b"PE\0\0\x64\xaa":
        raise ValueError("Expected ARM64 PE")
    if struct.unpack_from("<H", data, pe+92)[0] != 10:
        raise ValueError("Expected EFI application")
    return pe


def assemble(stub, sections):
    # Only extend the pinned, unsigned systemd stub. Keep the kernel byte-exact.
    image = bytearray(stub)
    pe = pe_offset(image)
    opt = pe + 24
    count = struct.unpack_from("<H", image, pe+6)[0]
    table = opt + struct.unpack_from("<H", image, pe+20)[0]
    v_align, f_align = struct.unpack_from("<II", image, opt+32)
    rva, headers = struct.unpack_from("<II", image, opt+56)
    initialized = struct.unpack_from("<I", image, opt+8)[0]
    if (v_align, f_align) != (4096, 512) or len(image) % f_align or rva % v_align:
        raise ValueError("Unexpected stub alignment")
    start, end = table + count*40, table + (count+len(sections))*40
    if end > headers or any(image[start:end]) or any(image[opt+144:opt+152]):
        raise ValueError("Occupied section headers or signed stub")
    for name, data in sections.items():
        padded = len(data) + (-len(data) % f_align)
        struct.pack_into("<8sIIIIIIHHI", image, table+40*count, name, len(data),
                         rva, padded, len(image), 0, 0, 0, 0, 0x40000040)
        image.extend(data)
        image.extend(bytes(padded-len(data)))
        initialized += padded
        count += 1
        rva += len(data) + (-len(data) % v_align)
    struct.pack_into("<H", image, pe+6, count)
    struct.pack_into("<I", image, opt+8, initialized)
    struct.pack_into("<I", image, opt+56, rva)
    struct.pack_into("<I", image, opt+64, 0)
    return image


def build(modules=None):
    packages = {p["Package"]: p for p in json.loads((ROOT / "beta1-inputs.json").read_text())["packages"]}
    kernel, dtb = package_files(packages["linux-image-" + KERNEL], [
        "boot/vmlinuz-" + KERNEL, f"usr/lib/modules/{KERNEL}/dtb/apple/t8142-j813.dtb"])
    pe_offset(kernel)
    if b"apple,j813\0" not in dtb:
        raise ValueError("Missing J813 support")
    stub, = package_files(packages["systemd-boot-efi"], ["usr/lib/systemd/boot/efi/linuxaa64.efi.stub"])
    busybox, = package_files(packages["busybox-static"], ["usr/bin/busybox"])
    release, = package_files(packages["base-files"], ["usr/lib/os-release"])
    if busybox[:6] != b"\x7fELF\x02\x01" or busybox[18:20] != b"\xb7\x00" or b"ID=kali\n" not in release:
        raise ValueError("Expected Kali ARM64 userspace")
    # Aurora must supply a live, board-specific device tree with firmware fixups.
    return assemble(stub, {
        b".osrel": release + b"\0",
        b".cmdline": b"console=tty0 rdinit=/init ro panic=0\0",
        b".uname": KERNEL.encode() + b"\0",
        b".initrd": initramfs(busybox, release, modules),
        b".linux": kernel,
    })


if __name__ == "__main__":
    image = build()
    directory = Path(tempfile.mkdtemp(prefix="ram-", dir=CACHE))
    target = directory / "Kali-Aurora-Beta1-RAM-aa64.efi"
    target.write_bytes(image)
    target.with_suffix(".sha256").write_text(f"{hashlib.sha256(image).hexdigest()}  {target.name}\n")
    print(target)
