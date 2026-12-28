import gzip
import unittest

from stage2_candidate import compose


class Stage2Tests(unittest.TestCase):
    def test_reject_wrong_board_or_size(self):
        header = bytes.fromhex("d00dfeed00000013")
        for tree in (header + b"apple,j812\0", header + b"apple,j813\0extra", b""):
            with self.assertRaises(ValueError):
                compose(b"a", tree, b"u")

    def test_order_and_reproducibility(self):
        tree = bytes.fromhex("d00dfeed00000013") + b"apple,j813\0"
        data = compose(b"a", tree, b"u")
        self.assertEqual(data, compose(b"a", tree, b"u"))
        self.assertTrue(data.startswith(b"a" + tree))
        self.assertEqual(gzip.decompress(data[1 + len(tree):]), b"u")
