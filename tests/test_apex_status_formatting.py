import unittest

from src.apex_bot.formatting import (
    format_map_rotation,
    format_player_summary,
    format_predator,
    format_servers,
)


class ApexStatusFormattingTests(unittest.TestCase):
    def test_formats_map_rotation(self) -> None:
        message = format_map_rotation(
            {
                "battle_royale": {
                    "current": {"map": "Olympus", "remainingTimer": "00:12:00"},
                    "next": {"map": "Storm Point"},
                }
            }
        )

        self.assertIn("当前地图：Olympus", message)
        self.assertIn("剩余时间：00:12:00", message)
        self.assertIn("下一张：Storm Point", message)

    def test_formats_player_summary(self) -> None:
        message = format_player_summary(
            {
                "global": {
                    "name": "Player",
                    "platform": "PC",
                    "level": 500,
                    "rank": {"rankName": "Platinum", "rankDiv": 2, "rankScore": 9000},
                },
                "legends": {"selected": {"LegendName": "Wraith"}},
            }
        )

        self.assertIn("玩家：Player", message)
        self.assertIn("平台：PC", message)
        self.assertIn("等级：500", message)
        self.assertIn("段位：Platinum II 9000", message)
        self.assertIn("当前传奇：Wraith", message)

    def test_formats_predator(self) -> None:
        message = format_predator(
            {
                "RP": {
                    "PC": {"val": 65000, "totalMastersAndPreds": 750},
                    "PS4": {"val": 63000, "totalMastersAndPreds": 720},
                }
            }
        )

        self.assertIn("PC：65000", message)
        self.assertIn("PS4：63000", message)

    def test_formats_servers(self) -> None:
        message = format_servers(
            {
                "Origin_login": {"Status": "UP", "HTTPCode": 200},
                "EA_novafusion": {"Status": "DOWN", "HTTPCode": 503},
            }
        )

        self.assertIn("Origin_login：UP", message)
        self.assertIn("EA_novafusion：DOWN", message)

    def test_formats_nested_server_regions(self) -> None:
        message = format_servers(
            {
                "Origin_login": {
                    "EU-West": {"Status": "UP", "HTTPCode": 200},
                    "US-West": {"Status": "DOWN", "HTTPCode": 503},
                }
            }
        )

        self.assertIn("Origin_login EU-West：UP", message)
        self.assertIn("Origin_login US-West：DOWN", message)
