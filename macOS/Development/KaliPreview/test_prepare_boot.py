import tempfile
import unittest
from pathlib import Path

from export_finalizer import adapt
from prepare_boot import KERNEL, check_board, check_config, check_kernel, pinned


class BootTests(unittest.TestCase):
    def test_requires_identical_confined_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            folder = base / "esp/m1n1"
            folder.mkdir(parents=True)
            member = "esp/m1n1/boot-j813.bin"
            ctxr = "esp/m1n1/boot-ctxr-j813.bin"
            (base / member).write_bytes(b"stage")
            (base / ctxr).write_bytes(b"stage")
            boards = {"j813ap": member}
            check_board(base, boards, [ctxr], b"stage")
            with self.assertRaises(ValueError):
                check_board(base, boards, [], b"stage")
            (base / ctxr).write_bytes(b"changed")
            with self.assertRaises(ValueError):
                check_board(base, boards, [ctxr], b"stage")
            with self.assertRaises(ValueError):
                pinned(base / ctxr, "0" * 64)

    def test_unknown_finalizer_rejected(self):
        with self.assertRaises(ValueError):
            adapt("unexpected revision")

    def test_kernel_contract(self):
        name = "linux-image-" + KERNEL
        meta = {"Depends": name + " (= 7.4.0-aurora24-1)"}
        feed = {"linux-image-aurora": [meta], name: [{"Version": "7.4.0-aurora24-1"}]}
        check_kernel(feed)
        meta["Depends"] = name + " (= 2)"
        with self.assertRaises(ValueError):
            check_kernel(feed)
        options = b"CONFIG_ARM64_16K_PAGES=y CONFIG_APPLE_MAILBOX=y CONFIG_NVME_APPLE=m CONFIG_BTRFS_FS=m CONFIG_DM_CRYPT=m"
        check_config(b"\n".join(options.split()))
        for option in options.split():
            with self.subTest(option=option), self.assertRaises(ValueError):
                check_config(b"\n".join(options.replace(option, b"").split()))
