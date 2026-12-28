import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import runpy
import unittest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from archive_root import clean, check_path
from build_ram import INIT, initramfs
from diagnostic import closure
from local_build import check_metadata
from resolve import audit, compare
from rootfs import CACHE, load_feed


class OfflineTests(unittest.TestCase):
    def test_versions(self):
        for a, b in [("1~rc1", "1"), ("1.2-9", "1.2-10"), ("12", "1:1"),
                     ("1a", "1+"), ("1~~", "1~")]:
            self.assertLess(compare(a, b), 0)
            self.assertGreater(compare(b, a), 0)
        self.assertEqual(compare("1.01", "1.1-0"), 0)

    def test_virtual_and_breaks(self):
        a = {"Package": "a", "Version": "2", "Pre-Depends": "c | virt (>= 3)",
             "Depends": "b:any", "Replaces": "b (<< 5)"}
        b = {"Package": "b", "Version": "4", "Provides": "virt (= 3)"}
        self.assertEqual(audit({"a": a, "b": b}), ([], ["a Replaces: b (<< 5) [b]"]))
        b.update({"Provides": "virt", "Conflicts": "a", "Breaks": "a (= 2)"})
        self.assertEqual(len(audit({"a": a, "b": b})[0]), 3)

    def test_archive_escape(self):
        for path in ("/tmp/external", "usr/../file", "../", "x\0name"):
            with self.assertRaises(ValueError):
                clean(path)
        link = tarfile.TarInfo("link")
        link.type = tarfile.SYMTYPE
        with self.assertRaises(ValueError):
            check_path("link/file", {"link": (link, "test")})

    def test_kernel_dependency_closure(self):
        deps = {"nvme-apple.ko": ["apple-sart.ko"], "apple-sart.ko": []}
        self.assertEqual(closure(deps, ["nvme-apple"]), sorted(deps))
        del deps["apple-sart.ko"]
        with self.assertRaises(KeyError):
            closure(deps, ["nvme-apple"])

    def test_noninteractive_rebuild(self):
        self.assertNotIn(b"sh -i", INIT)
        a = {"lib/modules/z.ko": b"x", "lib/modules/a.ko": b"y"}
        self.assertEqual(initramfs(b"a", b"b", a),
                         initramfs(b"a", b"b", dict(reversed(list(a.items())))))

    def test_fixture_signature_and_metadata(self):
        data = {"profile": "kali-minimal", "model": "Mac17,3", "board": "apple,j813",
                "architecture": "arm64", "installable": False, "configured": False,
                "type": "ext4-preparation", "files": dict.fromkeys([
                    "boot.img", "root.img", "initramfs.img", "diagnostic-aa64.efi",
                    "package-manifest.json", "rootfs-preparation.tar"])}
        check_metadata(data)
        key = Ed25519PrivateKey.generate()
        raw = json.dumps(data).encode()
        sig = key.sign(raw)
        key.public_key().verify(sig, raw)
        with self.assertRaises(InvalidSignature):
            key.public_key().verify(sig, raw + b" ")
        for field, value in (("profile", "debian-minimal"), ("architecture", "amd64"),
                             ("model", "Mac99,1"), ("board", "apple,j815"),
                             ("configured", True), ("files", {}), ("installable", 0)):
            with self.assertRaises(ValueError):
                check_metadata({**data, field: value})

    @unittest.skipUnless((CACHE / "aurora.InRelease").exists(), "requires local signed cache")
    def test_invalid_inrelease(self):
        with tempfile.TemporaryDirectory(dir=CACHE) as temp:
            path = Path(temp)
            for name in ("aurora.gpg", "aurora.xz"):
                (path / name).write_bytes((CACHE / name).read_bytes())
            signed = (CACHE / "aurora.InRelease").read_bytes()
            (path / "aurora.InRelease").write_bytes(signed.replace(b"Suite: aurora", b"Suite: forged"))
            with self.assertRaises(subprocess.CalledProcessError):
                load_feed(path, "aurora")

    def test_local_assembly_stays_out_of_live_installation_and_trust(self):
        # The explicit local assembly option must leave the production CLI closed.
        root = Path(__file__).resolve().parents[2]
        changes = subprocess.check_output([
            "git", "diff", "--relative", "--name-only", "HEAD", "--",
            "Sources", "Release", "Recovery", "Packaging", "Package.swift", "scripts",
        ], cwd=root, text=True).splitlines()
        presentation = {
            "Package.swift", "Packaging/build-aurora-preview.sh",
            "Sources/AuroraAppleInstallerApp/AuroraAppleInstallerApp.swift",
            "Sources/AuroraAppleInstallerApp/AuroraWelcomeView.swift",
            "Sources/AuroraAppleInstallerApp/Flow/ReadyToInstallView.swift",
            "Sources/AuroraAppleInstallerApp/OnePage/OnePageInstallerView.swift",
            "Sources/AuroraAppleInstallerApp/Playground/Playground.swift",
            "Sources/AuroraAppleInstallerApp/PlaygroundTargets.swift",
        }
        assembly = {"scripts/assemble-distribution-payload.py", "scripts/tests/test_distribution_payload.py"}
        self.assertFalse(set(changes) - presentation - assembly, changes)
        entry = runpy.run_path(str(root / "scripts/assemble-distribution-payload.py"))["assemble"]
        with tempfile.TemporaryDirectory() as folder:
            bundle = Path(folder)
            for desktop in ("minimal", "xfce", "gnome"):
                (bundle / "image.json").write_text(json.dumps({"installation_profile": "kali-" + desktop}))
                with self.assertRaisesRegex(ValueError, "unknown installation profile"):
                    entry(bundle, bundle, bundle / "output")
