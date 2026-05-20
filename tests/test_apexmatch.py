import unittest
from unittest.mock import AsyncMock, patch

from src.apex_bot.match_summary import build_latest_match_summary


class ApexMatchTests(unittest.IsolatedAsyncioTestCase):
    async def test_builds_latest_match_summary(self) -> None:
        client = AsyncMock()
        client.events.return_value = [
            {
                "id": "old",
                "name": "Group A vs B",
                "eventName": "Split 1",
                "region": "Americas",
                "startsAt": "2026-04-01T00:00:00.000Z",
            },
            {
                "id": "latest",
                "name": "Group A vs C",
                "eventName": "Split 1",
                "region": "Asia Pacific North",
                "startsAt": "2026-05-01T00:00:00.000Z",
            },
        ]
        client.scores.return_value = {
            "data": {
                "scores": [
                    {"teamName": f"Team {index}", "totalScore": 100 - index, "games": [{"kills": index}]}
                    for index in range(1, 12)
                ]
            }
        }

        summary = await build_latest_match_summary(client)

        self.assertIn("Split 1 Group A vs C", summary)
        self.assertIn("1. Team 1：99 分，击杀 1", summary)
        self.assertIn("10. Team 10：90 分，击杀 10", summary)
        self.assertNotIn("11. Team 11", summary)
        client.scores.assert_awaited_once_with("latest")

    async def test_raises_when_latest_completed_event_has_no_scores(self) -> None:
        client = AsyncMock()
        client.events.return_value = [
            {"id": "with-score", "name": "Group A vs B", "eventName": "Split 1", "startsAt": "2026-05-01"},
            {
                "id": "empty",
                "name": "Round 1",
                "eventName": "Qualifier Winners",
                "startsAt": "2026-06-01",
                "status": "completed",
            },
        ]
        client.scores.return_value = {"data": {"scores": []}}

        with self.assertRaisesRegex(Exception, "未查询到该赛事"):
            await build_latest_match_summary(client)
        client.scores.assert_awaited_once_with("empty")


class ApexMatchCliTests(unittest.IsolatedAsyncioTestCase):
    async def test_cli_apexmatch_uses_summary(self) -> None:
        with patch("src.apex_bot.cli.build_latest_match_summary", return_value="match summary"):
            output = await __import__("src.apex_bot.cli", fromlist=["run_cli"]).run_cli(["apexmatch"])

        self.assertEqual(output, "match summary")
