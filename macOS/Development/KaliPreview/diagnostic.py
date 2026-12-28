"""Inspect the pinned kernel, module closure and noninteractive diagnostic."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import struct
import subprocess
import tarfile

from archive_root import member, source
from build_ram import KERNEL, INIT, build, pe_offset
from verify_inputs import ROOT, verify

PREFIX = "usr/lib/modules/" + KERNEL + "/"
DRIVERS = """nvme-apple btrfs dm-crypt dwc3-apple xhci-plat-hcd usbhid spi-apple
spi-hid-apple spi-hid-apple-of dockchannel-hid hid-apple hid-magicmouse
hid-apple-mtp-haptic hid-apple-mtp-kiwi""".split()


def closure(dep, drivers):
    by_name = {Path(path).stem: path for path in dep}
    pending = [by_name[name] for name in drivers]
    found = set()
    while pending:
        path = pending.pop()
        if path not in found:
            found.add(path)
            pending.extend(dep[path])
    return sorted(found)


def inspect_kernel():
    records = json.loads((ROOT / "beta1-inputs.json").read_text())["packages"]
    p, = [r for r in records if r["Package"] == "linux-image-" + KERNEL]
    verify(source(p), p)
    with tarfile.open(fileobj=io.BytesIO(member(source(p), "data"))) as archive:
        def read(name):
            return archive.extractfile("./" + name).read()

        config = read("boot/config-" + KERNEL).decode().splitlines()
        for option in ("ARM64=y", "ARM64_16K_PAGES=y", "APPLE_MAILBOX=y", "APPLE_DART=y",
                       "NVME_APPLE=m", "BTRFS_FS=m", "EXT4_FS=y", "DM_CRYPT=m",
                       "USB_XHCI_HCD=y", "USB_DWC3_APPLE=m", "HID_APPLE=m"):
            if "CONFIG_" + option not in config:
                raise ValueError(option)
        kernel = read("boot/vmlinuz-" + KERNEL)
        pe_offset(kernel)
        dtb = read(PREFIX + "dtb/apple/t8142-j813.dtb")
        if dtb[:4] != bytes.fromhex("d00dfeed") or b"apple,j813\0apple,t8142\0" not in dtb:
            raise ValueError("J813 DTB")
        dep = {line.split(":")[0]: line.split(":")[1].split()
               for line in read(PREFIX + "modules.dep").decode().splitlines()}
        modules = {}
        paths = closure(dep, DRIVERS)
        for path in paths:
            data = read(PREFIX + path)
            if data[:6] != b"\x7fELF\x02\x01" or data[18:20] != b"\xb7\0" or (
                    b"vermagic=" + KERNEL.encode() + b" ") not in data:
                raise ValueError(path)
            modules["lib/modules/" + KERNEL + "/" + path] = data
        modules["lib/modules/" + KERNEL + "/modules.dep"] = "".join(
            k + ": " + " ".join(dep[k]) + "\n" for k in paths).encode()
        return kernel, dtb, modules


def sections(image):
    pe = pe_offset(image)
    table = pe + 24 + struct.unpack_from("<H", image, pe + 20)[0]
    result = {}
    for i in range(struct.unpack_from("<H", image, pe + 6)[0]):
        name, size, _, padded, pos = struct.unpack_from("<8sIIII", image, table + 40*i)
        name = name.rstrip(b"\0")
        if name in result or pos + padded > len(image):
            raise ValueError("Invalid section")
        result[name] = image[pos:pos+size]
    return result


def generate(out):
    kernel, dtb, modules = inspect_kernel()
    image = build(modules)
    parsed = sections(image)
    if parsed[b".linux"] != kernel or parsed[b".uname"] != KERNEL.encode() + b"\0":
        raise ValueError("Kernel mismatch")
    initrd = parsed[b".initrd"]
    cpio = gzip.decompress(initrd)
    names = subprocess.check_output(["/usr/bin/tar", "-tf", "-"], input=cpio).decode().splitlines()
    init = subprocess.check_output(["/usr/bin/tar", "-xOf", "-", "init"], input=cpio)
    if init != INIT or b"sh -i" in init or not set(modules).issubset(names):
        raise ValueError("Diagnostic initramfs mismatch")
    if build(modules) != image:
        raise ValueError("Non-reproducible EFI")
    for name, data in [("diagnostic-aa64.efi", image), ("initramfs.img", initrd),
                       ("vmlinuz", kernel), ("t8142-j813.dtb", dtb)]:
        (out / name).write_bytes(data)
    return {"kernel": KERNEL, "modules": len(modules)-1, "pageKiB": 16,
            "reproducibleEFI": True, "interactiveShell": False,
            "moduleSHA256": {n: hashlib.sha256(v).hexdigest() for n, v in modules.items()}}
