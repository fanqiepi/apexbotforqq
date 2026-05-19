import unittest

from src.apex_bot.formatting import format_algs_events, format_algs_scores


class AlgsFormattingTests(unittest.TestCase):
    def test_formats_events_list(self) -> None:
        message = format_algs_events(
            [
                {
                    "id": "event-1",
                    "name": "ALGS Pro League",
                    "region": "APAC North",
                    "status": "upcoming",
                    "startDate": "2026-06-01",
                }
            ]
        )

        self.assertIn("ALGS 赛事", message)
        self.assertIn("ALGS Pro League", message)
        self.assertIn("APAC North", message)
        self.assertIn("event-1", message)

    def test_formats_scores(self) -> None:
        message = format_algs_scores(
            {
                "data": {
                    "scores": [
                        {"teamName": "TSM", "totalScore": 78, "games": [{"kills": 20}, {"kills": 22}]},
                        {"teamName": "Alliance", "totalScore": 64, "games": [{"kills": 35}]},
                    ]
                }
            }
        )

        self.assertIn("ALGS 积分/结果", message)
        self.assertIn("1. TSM", message)
        self.assertIn("78", message)
        self.assertIn("42", message)
