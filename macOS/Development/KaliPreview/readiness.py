"""Read-only audit of the local preparation set. Never authorizes installation."""
import argparse
import json
import re
import tarfile

from contract import inspect
from local_build import sha
from rootfs import CACHE, FEEDS
from staging_config import verify_ring
from system_config import MANAGERS, SERVICES
from verify_inputs import SOURCES


def verify_sums(folder, required):
    sums = {}
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if not re.fullmatch(r"[0-9a-f]{64}", digest) or not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
            raise ValueError("Invalid checksum line")
        if name in sums or (folder / name).is_symlink() or not (folder / name).is_file():
            raise ValueError("Invalid artifact: " + name)
        if sha(folder / name) != digest:
            raise ValueError("Checksum mismatch: " + name)
        sums[name] = digest
    if not required.issubset(sums):
        raise ValueError("Incomplete preparation set")
    return sums


def check_sources(name, data):
    _, _, suite, fingerprint = FEEDS[name]
    expected = {
        "Types": "deb", "URIs": SOURCES[name], "Suites": suite,
        "Components": "main", "Architectures": "arm64",
        "Signed-By": f"/usr/share/keyrings/{name}-archive-keyring.gpg {fingerprint}",
    }
    lines = data.decode().splitlines()
    if len(lines) != len(expected) or dict(line.split(": ", 1) for line in lines) != expected:
        raise ValueError("Unexpected APT policy for " + name)


def check_source_paths(names):
    expected = {"etc/apt/sources.list.d/" + name + ".sources" for name in FEEDS}
    actual = {path for path in names if path == "etc/apt/sources.list" or (
        path.startswith("etc/apt/sources.list.d/") and path.endswith((".list", ".sources")))}
    if actual != expected:
        raise ValueError("Unexpected APT source files")


CONSOLE_PROGRAMS = ("usr/bin/login", "usr/bin/bash", "usr/bin/passwd", "usr/sbin/agetty",
                    "usr/bin/keyctl", "usr/sbin/useradd")
CONSOLE_FILES = {"etc/pam.d/login", "usr/lib/systemd/system/getty@.service",
                 "usr/lib/systemd/system/aurora-firstboot.service", "usr/lib/aurora/aurora-initrd-root"}


def check_console(tar):
    for path in CONSOLE_PROGRAMS:
        member = tar.getmember(path)
        if not member.isfile() or not member.mode & 0o111:
            raise ValueError("Missing executable " + path)
        header = tar.extractfile(member).read(20)
        if header[:6] != b"\x7fELF\x02\x01" or header[18:20] != b"\xb7\0":
            raise ValueError("Expected AArch64 " + path)
    for path in CONSOLE_FILES:
        member = tar.getmember(path)
        if not member.isfile() or not member.size:
            raise ValueError("Empty console dependency " + path)


def check_profile(out, desktop, console=False):
    folder = out if desktop == "minimal" else out.with_name(out.name + "-" + desktop)
    if folder.is_symlink():
        raise ValueError("Invalid artifact folder")
    sums = verify_sums(folder, {"archive.json", "configuration.json",
                                "package-manifest.json", "rootfs-preparation.tar"})
    if sums["package-manifest.json"] != sha(out / (desktop + "-lock.json")):
        raise ValueError("Unexpected lock for " + desktop)
    report = json.loads((folder / "archive.json").read_text())
    if report["system"]["desktop"] != desktop or report["collisions"] or report["missingLinks"]:
        raise ValueError("Archive inconsistency")
    with tarfile.open(folder / "rootfs-preparation.tar") as tar:
        names = set(tar.getnames())
        check_source_paths(names)
        if len(names) != report["entries"] or len(names) != len(tar.getmembers()):
            raise ValueError("Archive entry count mismatch")
        for name in FEEDS:
            verify_ring(tar, name)
            check_sources(name, tar.extractfile("etc/apt/sources.list.d/" + name + ".sources").read())
        for path in ("usr/bin/apt", "usr/bin/dpkg", "usr/lib/systemd/systemd"):
            data = tar.extractfile(path).read(20)
            if data[:6] != b"\x7fELF\x02\x01" or data[18:20] != b"\xb7\0":
                raise ValueError("Expected AArch64 " + path)
        manager = MANAGERS[desktop]
        default = "graphical.target" if manager else "multi-user.target"
        if tar.getmember("etc/systemd/system/default.target").linkname != "/usr/lib/systemd/system/" + default:
            raise ValueError("Incorrect systemd target")
        if manager and tar.getmember("etc/systemd/system/display-manager.service").linkname != (
                "/usr/lib/systemd/system/" + manager):
            raise ValueError("Incorrect display manager")
        for service in SERVICES:
            unit = "usr/lib/systemd/system/" + service + ".service"
            if unit not in names or not any(
                    path.startswith("etc/systemd/system/") and path.endswith(".wants/" + service + ".service")
                    and tar.getmember(path).linkname == "/" + unit for path in names):
                raise ValueError("Missing service " + service)
        missing = sorted({"var/lib/dpkg/status", "etc/passwd", "etc/group",
                          "etc/fstab", "boot/grub/grub.cfg"} - names)
        if console:
            check_console(tar)
            missing = sorted(set(missing) | ({"etc/aurora/image-layout", "etc/pam.d/common-auth",
                                               "etc/shadow", "etc/pam.d/common-session"} - names))
        return {"postinstPending": report["postinst"], "missing": missing,
                "target": default, "rootArchiveSHA256": sums["rootfs-preparation.tar"]}


def audit(out, console=False):
    if not re.fullmatch(r"beta1-[a-z0-9_]+", out.name) or out.parent != CACHE or out.is_symlink():
        raise ValueError("Expected a local build ID")
    evidence = inspect(out)
    profiles = ("minimal",) if console else MANAGERS
    evidence["profiles"] = {d: check_profile(out, d, console) for d in profiles}
    if console:
        evidence["consoleProgramsVerified"] = list(CONSOLE_PROGRAMS)
    evidence["decision"] = "BLOCKED"
    evidence["reasons"] = [
        "Preparation only. No Linux package configuration or first-boot qualification.",
        "Diagnostic initrd only. No complete Aurora ESP, Stage 2 or bootable root contract.",
        "No admitted Kali release profile or matching signed catalog.",
        "No verified device recovery path or physical Kali qualification.",
    ]
    return evidence


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build")
    parser.add_argument("--console", action="store_true", help="Audit only the terminal preparation")
    args = parser.parse_args()
    print(json.dumps(audit(CACHE / args.build, args.console), indent=2))
    raise SystemExit(2)
