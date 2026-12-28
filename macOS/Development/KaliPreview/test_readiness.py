"""Offline failure paths for the preparation audit."""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import cache_packages
from readiness import check_source_paths, check_sources, verify_sums
from system_config import apt_files


class AuditTests(unittest.TestCase):
    def test_extra_repository_is_rejected(self):
        paths = {"etc/apt/sources.list.d/kali.sources", "etc/apt/sources.list.d/aurora.sources"}
        check_source_paths(paths)
        for extra in ("etc/apt/sources.list", "etc/apt/sources.list.d/third.list"):
            with self.assertRaises(ValueError):
                check_source_paths(paths | {extra})

    def test_sources_reject_bypass_and_wrong_architecture(self):
        with patch("system_config.load_feed", return_value={"platform": {}, "other": {}}):
            files = apt_files([{"origin": "aurora", "Package": "platform"}])
        for name in ("kali", "aurora"):
            data = files[f"etc/apt/sources.list.d/{name}.sources"].encode()
            check_sources(name, data)
            for bad in (data + b"Trusted: yes\n", data.replace(b"arm64", b"amd64"),
                        data.replace(b"Signed-By:", b"Disabled:")):
                with self.assertRaises(ValueError):
                    check_sources(name, bad)

    def test_corrupt_missing_duplicate_and_outside_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            digest = hashlib.sha256(b"ok").hexdigest()
            line = digest + "  artifact\n"
            (folder / "artifact").write_bytes(b"ok")
            sums = folder / "SHA256SUMS"
            sums.write_text(line)
            self.assertEqual(verify_sums(folder, {"artifact"}), {"artifact": digest})
            for text in ("", line * 2, digest + "  ../artifact\n"):
                sums.write_text(text)
                with self.assertRaises(ValueError):
                    verify_sums(folder, {"artifact"})
            sums.write_text(line)
            (folder / "artifact").write_bytes(b"truncated")
            with self.assertRaises(ValueError):
                verify_sums(folder, {"artifact"})

    def test_failed_download_never_enters_cache(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(cache_packages, "CACHE", Path(tmp)):
            with patch("cache_packages.subprocess.run") as curl:
                curl.return_value.returncode = 28
                self.assertEqual(cache_packages.fetch({"Filename": "pool/test.deb",
                                                       "origin": "kali", "Package": "test"}), "test")
            self.assertEqual(list(Path(tmp).iterdir()), [])


class ConsoleTests(unittest.TestCase):
    def test_missing_login_cannot_pass(self):
        import io
        import tarfile
        from readiness import check_console

        with tarfile.open(fileobj=io.BytesIO(), mode="w") as archive:
            with self.assertRaises(KeyError):
                check_console(archive)

    def test_wrong_architecture_and_nonexecutable_login_rejected(self):
        import io
        import tarfile
        from readiness import check_console

        for mode, machine in ((0o644, 183), (0o755, 62)):
            stream = io.BytesIO()
            with tarfile.open(fileobj=stream, mode="w") as archive:
                entry = tarfile.TarInfo("usr/bin/login")
                entry.mode = mode
                entry.size = 20
                archive.addfile(entry, io.BytesIO(b"\x7fELF\x02\x01" + bytes(12) + bytes([machine, 0])))
            stream.seek(0)
            with tarfile.open(fileobj=stream) as archive:
                with self.assertRaises(ValueError):
                    check_console(archive)
