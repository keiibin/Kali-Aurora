import unittest

from check_userspace import verify_status


class UserspaceTests(unittest.TestCase):
    record = "Package: login\nArchitecture: arm64\nVersion: 1\nStatus: install ok installed\n"
    seeds = {"login": {"version": "1"}}

    def test_not_a_boot_approval(self):
        result = verify_status(self.record, self.seeds)
        self.assertEqual(result["decision"], "BLOCKED")
        self.assertFalse(result["installable"])

    def test_reject_incomplete_or_unexpected_packages(self):
        for data in ("", self.record.replace("installed", "unpacked"),
                     self.record.replace("arm64", "amd64"), self.record.replace("Version: 1", "Version: 2"),
                     self.record + "\n" + self.record):
            with self.subTest(data=data), self.assertRaises(ValueError):
                verify_status(data, self.seeds)
