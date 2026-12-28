import tempfile
import unittest
from pathlib import Path

from verify_inputs import verify


class InputTests(unittest.TestCase):
    def test_integrity(self):
        record = {
            "Size": "3",
            "SHA256": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture"
            path.write_bytes(b"abc")
            verify(path, record)
            for data in (b"ab", b"abd", b"abcd"):
                with self.subTest(data=data), self.assertRaises(ValueError):
                    path.write_bytes(data)
                    verify(path, record)
