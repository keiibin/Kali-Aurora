import datetime
import unittest

import rootfs


class RootPlanTests(unittest.TestCase):
    def test_release_binding(self):
        now = datetime.datetime(2026, 12, 24, 13, tzinfo=datetime.UTC)
        release = ("Suite: aurora\nDate: Thu, 24 Dec 2026 11:56:45 +0000\n"
                   "Valid-Until: Fri, 25 Dec 2026 11:56:45 +0000\n"
                   + "a" * 64 + " 123 main/binary-arm64/Packages.xz\n")
        self.assertEqual(rootfs.check_release(release, "aurora", "xz", now)["Size"], "123")
        for text in (release.replace("arm64", "amd64"), release.replace("aurora", "other"),
                     release + release, release.replace("25 Dec", "24 Dec")):
            with self.assertRaises(ValueError):
                rootfs.check_release(text, "aurora", "xz", now)

    def test_platform_and_desktop(self):
        row = [{"Version": "1", "SHA256": "a" * 64}]
        feeds = {
            "kali": dict.fromkeys(rootfs.BASE + sum(rootfs.DESKTOPS.values(), []), row),
            "aurora": dict.fromkeys(rootfs.PLATFORM + rootfs.MESA, row),
        }
        feeds["kali"]["kali-system-core"] = [dict(row[0], Version=rootfs.KALI_CORE)]
        feeds["aurora"]["linux-image-aurora"] = [dict(row[0], Version=rootfs.KERNEL_PACKAGE)]
        for desktop in rootfs.DESKTOPS:
            result = rootfs.plan(feeds, desktop)
            self.assertFalse(result["bootable"])
            self.assertEqual(result["seeds"]["aurora-boot"]["origin"], "aurora")
            self.assertEqual("xfce4" in result["seeds"], desktop == "xfce")
            self.assertEqual("gnome-core" in result["seeds"], desktop == "gnome")
        feeds["aurora"]["libgbm1"] = [{"Version": "2", "SHA256": "b" * 64}]
        with self.assertRaises(ValueError):
            rootfs.plan(feeds, "xfce")
        del feeds["aurora"]["aurora-boot"]
        with self.assertRaises(ValueError):
            rootfs.plan(feeds, "minimal")

    def test_userspace_profile_binding(self):
        from check_userspace import validate_plan

        row = [{"Version": "1", "SHA256": "a" * 64}]
        feeds = {
            "kali": dict.fromkeys(rootfs.BASE + sum(rootfs.DESKTOPS.values(), []), row),
            "aurora": dict.fromkeys(rootfs.PLATFORM + rootfs.MESA, row),
        }
        feeds["kali"]["kali-system-core"] = [dict(row[0], Version=rootfs.KALI_CORE)]
        feeds["aurora"]["linux-image-aurora"] = [dict(row[0], Version=rootfs.KERNEL_PACKAGE)]
        for desktop in rootfs.DESKTOPS:
            result = rootfs.plan(feeds, desktop)
            self.assertEqual(validate_plan(result), desktop)
            result["seeds"]["aurora-boot"]["origin"] = "kali"
            with self.assertRaises(ValueError):
                validate_plan(result)
            result = rootfs.plan(feeds, desktop)
            result["profile"] = "kali-minimal" if desktop != "minimal" else "kali-gnome"
            with self.assertRaises(ValueError):
                validate_plan(result)

    def test_beta2_rejects_drift(self):
        from check_userspace import validate_plan

        row = [{"Version": "1", "SHA256": "a" * 64}]
        feeds = {
            "kali": dict.fromkeys(rootfs.BASE, row),
            "aurora": dict.fromkeys(rootfs.PLATFORM, row),
        }
        feeds["kali"]["kali-system-core"] = [dict(row[0], Version="2026.4.6")]
        feeds["aurora"]["linux-image-aurora"] = [dict(row[0], Version="7.4.0-aurora24-1")]
        for origin, name in (("kali", "kali-system-core"), ("aurora", "linux-image-aurora")):
            result = rootfs.plan(feeds, "minimal")
            result["seeds"][name]["version"] = "other"
            with self.assertRaises(ValueError):
                validate_plan(result)
            original = feeds[origin][name]
            feeds[origin][name] = row
            with self.assertRaises(ValueError):
                rootfs.plan(feeds, "minimal")
            feeds[origin][name] = original
