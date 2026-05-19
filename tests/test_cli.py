import unittest
from unittest.mock import AsyncMock, patch

from src.apex_bot.cli import run_cli


class CliTests(unittest.IsolatedAsyncioTestCase):
    async def test_map_command_prints_map_rotation(self) -> None:
        client = AsyncMock()
        client.map_rotation.return_value = {
            "battle_royale": {
                "current": {"map": "Olympus", "remainingTimer": "00:10:00"},
                "next": {"map": "Storm Point"},
            }
        }

        with patch("src.apex_bot.cli.ApexStatusClient", return_value=client):
            output = await run_cli(["map"])

        self.assertIn("当前地图：Olympus", output)

    async def test_player_command_requires_name(self) -> None:
        output = await run_cli(["player"])

        self.assertIn("用法", output)
