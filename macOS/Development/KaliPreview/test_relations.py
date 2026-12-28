import unittest

from resolve import audit


class RelationTests(unittest.TestCase):
    def test_foreign_alternatives(self):
        app = {"Package": "app", "Version": "1"}
        native = {"Package": "browser", "Version": "1"}
        selected = {"app": app, "browser": native}
        app["Depends"] = "browser:armhf | browser:arm64 (>= 1)"
        self.assertEqual(audit(selected), ([], []))
        app["Depends"] = "browser:armhf"
        self.assertEqual(audit(selected)[0], ["app Depends: browser:armhf"])
        app["Depends"] = "browser:unknown"
        with self.assertRaises(ValueError):
            audit(selected)
