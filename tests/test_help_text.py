import unittest

from src.apex_bot.help_text import build_help_text


class HelpTextTests(unittest.TestCase):
    def test_help_text_contains_core_commands(self) -> None:
        text = build_help_text()

        self.assertIn("/apexmap", text)
        self.assertIn("/apex 玩家名或UID 平台名 - 查询玩家信息", text)
        self.assertIn("/algs schedule", text)
        self.assertIn("/algs standings", text)
