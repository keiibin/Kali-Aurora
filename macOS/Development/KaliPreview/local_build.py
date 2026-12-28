"""Only build ordinary files. No mounting, execution of guest code or installer."""
import hashlib
import json
from pathlib import Path
import tempfile

from archive_root import prepare, source, write_json
from diagnostic import generate
from filesystem import build_filesystems
from resolve import locked_profiles
from rootfs import CACHE
from verify_inputs import verify


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_metadata(data):
    for key, value in {"profile": "kali-minimal", "architecture": "arm64",
                       "board": "apple,j813", "model": "Mac17,3", "installable": False,
                       "configured": False, "type": "ext4-preparation"}.items():
        if data.get(key) != value or type(data.get(key)) is not type(value):
            raise ValueError(key)
    if not {"root.img", "boot.img", "initramfs.img", "package-manifest.json",
            "rootfs-preparation.tar", "diagnostic-aa64.efi"}.issubset(data["files"]):
        raise ValueError("Incomplete staging set")


def validate(out):
    meta = json.loads((out / "image.json").read_text())
    check_metadata(meta)
    for name, spec in meta["files"].items():
        if not isinstance(spec, dict) or type(spec.get("Size")) is not int or spec["Size"] <= 0:
            raise ValueError("Invalid file metadata")
        if Path(name).name != name or (out / name).is_symlink():
            raise ValueError(name)
        if not (out / name).is_file():
            raise ValueError("Missing file: " + name)
        verify(out / name, spec)
    manifest = json.loads((out / "package-manifest.json").read_text())
    if any(manifest[k] != meta[k] for k in ("profile", "architecture", "board", "configured", "installable")):
        raise ValueError("Inconsistent package manifest")
    if manifest["issues"] or not manifest["packages"]:
        raise ValueError("Incomplete dependency selection")


def main():
    out = Path(tempfile.mkdtemp(prefix="beta1-", dir=CACHE))
    print(out, flush=True)
    profiles = locked_profiles()
    for name, lock in profiles.items():
        if lock["issues"]:
            raise ValueError(lock["issues"])
        write_json(out / (name + "-lock.json"), lock)
    minimal = profiles["minimal"]
    write_json(out / "package-manifest.json", minimal)
    for p in minimal["packages"]:
        verify(source(p), p)
    print("Minimal archives verified", flush=True)
    report = prepare(minimal["packages"], out, "minimal")
    if report["collisions"] or report["missingLinks"]:
        raise ValueError(report)
    print(report, flush=True)
    write_json(out / "archive.json", report)
    write_json(out / "kernel.json", generate(out))
    print("Rebuilt EFI and checked kernel", flush=True)
    build_filesystems(out)
    finish(out, profiles)


def finish(out, profiles):
    stats = {}
    for name, lock in profiles.items():
        count = 0
        for pkg in lock["packages"]:
            if source(pkg).exists():
                verify(source(pkg), pkg)
                count += 1
        stats[lock["profile"]] = f"{count} / {len(lock['packages'])}"
    kernel = json.loads((out / "kernel.json").read_text())
    archive = json.loads((out / "archive.json").read_text())
    log = ["InRelease · Kali + Aurora · verified", "Package metadata · 3 profiles",
           f"Minimal · {archive['entries']} entries · {archive['postinst']} postinst scripts pending",
           f"ARM64 · {kernel['kernel']} · {kernel['pageKiB']} KiB",
           f"Diagnostic initramfs · {kernel['modules']} modules · EFI rebuilt identically",
           "ext4 · boot + root · e2fsck and sample readback passed",
           "J813 · DTB present · hardware untested"]
    write_json(out / "validation.json", {"packages": stats, "log": log, "build": out.name})
    files = {p.name: {"Size": p.stat().st_size, "SHA256": sha(p)}
             for p in sorted(out.iterdir()) if p.is_file() and p.name not in ("image.json", "SHA256SUMS")}
    meta = {"type": "ext4-preparation", "board": "apple,j813", "model": "Mac17,3",
            "profile": "kali-minimal", "architecture": "arm64", "installable": False,
            "configured": False, "files": files}
    write_json(out / "image.json", meta)
    validate(out)
    (out / "SHA256SUMS").write_text("".join(
        sha(p) + "  " + p.name + "\n" for p in sorted(out.iterdir()) if p.name != "SHA256SUMS"))
    print("Validated", out)


if __name__ == "__main__":
    main()
