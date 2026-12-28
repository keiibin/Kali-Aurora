import gzip
import struct
import subprocess
import unittest

from build_ram import assemble, initramfs, pe_offset


class RamTests(unittest.TestCase):
    def test_refuse_wrong_architecture(self):
        with self.assertRaises(ValueError):
            pe_offset(bytes(128))

    def test_refuse_signed_stub(self):
        stub = bytearray(1024)
        stub[:2] = b"MZ"
        struct.pack_into("<I", stub, 60, 64)
        stub[64:70] = b"PE\0\0\x64\xaa"
        struct.pack_into("<H", stub, 64+92, 10)
        struct.pack_into("<II", stub, 88+32, 4096, 512)
        struct.pack_into("<II", stub, 88+56, 4096, 1024)
        stub[88+144] = 1
        with self.assertRaisesRegex(ValueError, "signed stub"):
            assemble(stub, {b".linux": b"kernel"})

    def test_cpio_with_system_reader(self):
        data = gzip.decompress(initramfs(b"example", b"ID=kali\n"))
        names = subprocess.check_output(["/usr/bin/tar", "-tf", "-"], input=data).splitlines()
        self.assertIn(b"init", names)
        self.assertIn(b"bin/sh", names)
        self.assertNotIn(b"dev/nvme0n1", names)
        init = subprocess.check_output(["/usr/bin/tar", "-xOf", "-", "init"], input=data)
        subprocess.run(["/bin/sh", "-n"], input=init, check=True)
