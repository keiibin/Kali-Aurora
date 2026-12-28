"""Offline J813 composition for inspection only. Never install or sign this file."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import tarfile
import tempfile

from readiness import CACHE, audit

AURA = "usr/lib/aurora-boot/aura.bin"
UBOOT = "usr/lib/aurora-boot/u-boot-nodtb.bin"


def compose(aura, tree, uboot):
    if not aura or not uboot or tree[:4] != bytes.fromhex("d00dfeed"):
        raise ValueError("Invalid Stage 2 components")
    if int.from_bytes(tree[4:8], "big") != len(tree) or b"apple,j813\0" not in tree:
        raise ValueError("Expected a complete J813 tree")
    result = aura + tree + gzip.compress(uboot, mtime=0)
    if len(result) > 16 * 1024 * 1024:
        raise ValueError("Stage 2 candidate exceeds 16 MiB")
    return result


def main(build):
    folder = CACHE / build
    evidence = audit(folder, console=True)
    with tarfile.open(folder / "rootfs-preparation.tar") as archive:
        aura, uboot = (archive.extractfile(name).read() for name in (AURA, UBOOT))
    tree = (folder / "t8142-j813.dtb").read_bytes()
    payload = compose(aura, tree, uboot)
    output = tempfile.mkdtemp(prefix="j813-review-", dir=CACHE)
    target = Path(output) / "stage2.unsigned.candidate"
    target.write_bytes(payload)
    data = target.read_bytes()
    if data != payload or gzip.decompress(data[len(aura) + len(tree):]) != uboot:
        raise ValueError("Readback mismatch")
    report = {"build": build, "installable": False, "signed": False, "decision": "BLOCKED",
              "sourceFiles": evidence["files"], "sha256": hashlib.sha256(data).hexdigest(),
              "size": len(data), "abiValidated": False, "bootTested": False}
    (target.parent / "review.json").write_text(json.dumps(report, indent=2) + "\n")
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build")
    main(parser.parse_args().build)
