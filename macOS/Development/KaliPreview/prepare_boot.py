"""Build and inspect common Aurora boot files offline. Never touch an ESP."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tarfile
import tempfile

from archive_root import clean, member, source
from rootfs import CACHE, KERNEL_PACKAGE, load_feed
from verify_inputs import ROOT, verify

PLATFORM = "230e393eb5855a1ab0a426e3ebe236a9d977087c"
PLATFORM_SHA = "e82725c62ca452f06b539eddd2314acac1c580090cceb686887428c535c16b52"
CTXR_SHA = "18c00c9b087813d7851ac808e588d89d1b8cca52322e31a8f6e1caec255bccb3"
KERNEL = "7.4.0-aurora24"
STAGE1 = {
    "aura-raw.bin": "stage1.bin",
    "aura-boot.macho": "stage1.macho",
    "aura-secure-boot.macho": "stage1-secure.macho",
}


def pinned(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected source revision: " + str(path))
    return data


def check_kernel(feed):
    name = "linux-image-" + KERNEL
    meta, = feed["linux-image-aurora"]
    kernel, = feed[name]
    if kernel["Version"] != KERNEL_PACKAGE:
        raise ValueError("Unexpected kernel package revision")
    if meta.get("Depends") != f"{name} (= {kernel['Version']})":
        raise ValueError("Unexpected Aurora kernel dependency")


def check_config(data):
    required = {b"CONFIG_ARM64_16K_PAGES=y", b"CONFIG_APPLE_MAILBOX=y",
                b"CONFIG_NVME_APPLE=m", b"CONFIG_BTRFS_FS=m", b"CONFIG_DM_CRYPT=m"}
    if not required.issubset(data.splitlines()):
        raise ValueError("Missing J813 kernel options")


def inputs():
    feed = load_feed(CACHE, "aurora")
    check_kernel(feed)
    files = {}
    for name in ("aura", "uboot-aurora", "linux-image-" + KERNEL):
        package, = feed[name]
        path = source(package)
        verify(path, package)
        with tarfile.open(fileobj=io.BytesIO(member(path, "data"))) as archive:
            for entry in archive:
                key = clean(entry.name)
                if not entry.isfile():
                    continue
                if (key == f"boot/config-{KERNEL}" or key in ("usr/lib/aurora-boot/aura.bin", "usr/lib/aurora-boot/u-boot-nodtb.bin")
                        or key.startswith("usr/share/aura/stage1/")
                        or key.startswith(f"usr/lib/modules/{KERNEL}/dtb/apple/") and key.endswith(".dtb")):
                    if key in files:
                        raise ValueError("Duplicate boot input")
                    files[key] = archive.extractfile(entry).read()
    check_config(files[f"boot/config-{KERNEL}"])
    return files


def check_board(out, members, confined, expected):
    member_path = members["j813ap"]
    ctxr = "esp/m1n1/boot-ctxr-j813.bin"
    if ctxr not in confined or not expected or len(expected) > 16 * 1024 * 1024:
        raise ValueError("Missing or oversized J813 boot files")
    for name in (member_path, ctxr):
        if (out / name).read_bytes() != expected:
            raise ValueError("J813 Stage 2 readback failed")


def main(ctxr_path):
    platform = pinned(CACHE / "platform-230e393.tar.gz", PLATFORM_SHA)
    ctxr = pinned(ctxr_path, CTXR_SHA)
    files = inputs()
    aura = files["usr/lib/aurora-boot/aura.bin"]
    trailer = gzip.compress(files["usr/lib/aurora-boot/u-boot-nodtb.bin"], mtime=0)
    trees = [files[key] for key in sorted(files) if key.endswith(".dtb")]
    j813 = files[f"usr/lib/modules/{KERNEL}/dtb/apple/t8142-j813.dtb"]
    out = Path(tempfile.mkdtemp(prefix="boot-review-", dir=CACHE))
    stage1 = out / "esp/aurora"
    stage2 = out / "esp/m1n1"
    stage1.mkdir(parents=True)
    stage2.mkdir()
    for name, target in STAGE1.items():
        (stage1 / target).write_bytes(files["usr/share/aura/stage1/" + name])
    combined = stage2 / "boot.bin"
    combined.write_bytes(aura + b"".join(trees) + trailer)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "aura.bin").write_bytes(aura)
        with tarfile.open(fileobj=io.BytesIO(platform)) as archive:
            script = archive.extractfile(f"aurora-platform-{PLATFORM}/images/prepare-stage2.py")
            (work / "split.py").write_bytes(script.read())
        (work / "ctxr.py").write_bytes(ctxr)
        subprocess.run([sys.executable, "-I", work / "split.py", "--combined", combined,
                        "--aura", work / "aura.bin", "--output", stage2,
                        "--manifest", out / "stage2.json"], check=True)
        subprocess.run([sys.executable, "-I", work / "ctxr.py", stage2], check=True)
    assembler = runpy.run_path(str(ROOT.parents[1] / "scripts/assemble-distribution-payload.py"))
    members, confined, _ = assembler["boot_chain"](out, complete_oled=False)
    check_board(out, members, confined, aura + j813 + trailer)
    report = {"kernel": KERNEL, "boards": len(members), "confined": confined,
              "bootTested": False, "installable": False, "decision": "BLOCKED",
              "sha256": {str(p.relative_to(out)): hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in sorted(out.rglob("*")) if p.is_file()}}
    (out / "review.json").write_text(json.dumps(report, indent=2) + "\n")
    print(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ctxr", type=Path)
    main(parser.parse_args().ctxr)
