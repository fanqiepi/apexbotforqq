import unittest

from src.apex_bot.platforms import normalize_platform


class PlatformTests(unittest.TestCase):
    def test_normalizes_common_platform_aliases(self) -> None:
        self.assertEqual(normalize_platform("pc"), "PC")
        self.assertEqual(normalize_platform("steam"), "PC")
        self.assertEqual(normalize_platform("ps5"), "PS4")
        self.assertEqual(normalize_platform("xbox"), "X1")

    def test_unknown_platform_returns_uppercase_value(self) -> None:
        self.assertEqual(normalize_platform("switch"), "SWITCH")
