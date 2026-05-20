import unittest
from unittest.mock import AsyncMock

from src.apex_bot.cli import run_cli


class AlgsErrorMessageTests(unittest.IsolatedAsyncioTestCase):
    async def test_unknown_event_returns_friendly_message(self) -> None:
        client = AsyncMock()
        client.events.return_value = [
            {"id": "event-1", "name": "Group A vs B", "region": "Asia Pacific South"}
        ]

        from unittest.mock import patch

        with patch("src.apex_bot.cli.AlgsClient", return_value=client):
            output = await run_cli(["algs", "standings", "no-such-event"])

        self.assertEqual(output, "未查询到该赛事")
