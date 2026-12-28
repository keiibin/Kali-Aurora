"""Experimental ext4 containers, only in a new private build directory."""
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

from build_ram import KERNEL
from archive_root import clean

TOOLS = Path("/opt/homebrew/opt/e2fsprogs/sbin")


def quote(name):
    if '"' in name or any(ord(c) < 32 for c in name):
        raise ValueError("Unsupported debugfs path")
    return '"' + name + '"'


def create(out, name, size, commands, sample, expected):
    path = out / name
    with path.open("xb") as file:
        file.truncate(size)
    subprocess.run([TOOLS / "mke2fs", "-q", "-t", "ext4", "-b", "4096",
                    "-L", "KALI-STAGING", path], check=True)
    result = subprocess.run([TOOLS / "debugfs", "-w", "-f", "-", path],
                            text=True, input="\n".join(commands) + "\n", stdout=subprocess.DEVNULL,
                            stderr=subprocess.PIPE, check=True)
    errors = [line for line in result.stderr.splitlines() if not line.startswith("debugfs ")]
    if errors:
        raise ValueError(errors[:4])
    subprocess.run([TOOLS / "e2fsck", "-fn", path], check=True)
    data = subprocess.check_output([TOOLS / "debugfs", "-R", "cat " + sample, path])
    if data != expected:
        raise ValueError("ext4 readback differs: " + sample)


def build_filesystems(out):
    kernel = (out / "vmlinuz").read_bytes()
    boot = []
    for src, target in [("vmlinuz", "vmlinuz-" + KERNEL), ("initramfs.img", "initrd.img-" + KERNEL)]:
        boot.append(f"write {quote(str(out / src))} /{target}")
    create(out, "boot.img", 1024**3, boot, "/vmlinuz-" + KERNEL, kernel)
    with tempfile.TemporaryDirectory(dir=out) as folder, tarfile.open(out / "rootfs-preparation.tar") as t:
        commands, links, dirs = [], [], set()
        members = t.getmembers()
        for m in members:
            path = Path(clean(m.name))
            dirs.update(p for p in path.parents if str(p) != ".")
            if m.isdir():
                dirs.add(path)
        commands.extend("mkdir " + quote("/" + str(p)) for p in sorted(dirs))
        for i, m in enumerate(members):
            target = quote("/" + clean(m.name))
            if m.isreg():
                src = Path(folder) / str(i)
                with src.open("xb") as f:
                    shutil.copyfileobj(t.extractfile(m), f)
                commands.append(f"write {quote(str(src))} {target}")
            elif m.issym():
                commands.append(f"symlink {target} {quote(m.linkname)}")
            elif m.islnk():
                links.append((quote("/" + clean(m.linkname)), target))
                continue
            elif not m.isdir():
                raise ValueError(m.name)
            mode = (0o040000 if m.isdir() else 0o120000 if m.issym() else 0o100000) | m.mode
            commands.extend([f"sif {target} mode 0{mode:o}", f"sif {target} uid {m.uid}",
                             f"sif {target} gid {m.gid}"])
        for src, dst in links:
            commands.append(f"ln {src} {dst}")
            commands.append(f"sif {src} links_count {1 + sum(a == src for a, _ in links)}")
        create(out, "root.img", 2 * 1024**3, commands, "/usr/lib/os-release",
               t.extractfile("usr/lib/os-release").read())
