import unittest

from src.apex_bot.services.algs import find_event_matches


class AlgsMatchingTests(unittest.TestCase):
    def test_matches_event_by_region_and_name(self) -> None:
        events = [
            {"id": "apac-s", "name": "Group A vs B", "region": "Asia Pacific South"},
            {"id": "emea", "name": "Group A vs B", "region": "Europe Middle East and Africa"},
        ]

        matches = find_event_matches(events, "apac south a b")

        self.assertEqual([event["id"] for event in matches], ["apac-s"])

    def test_returns_multiple_candidates_for_ambiguous_keyword(self) -> None:
        events = [
            {"id": "apac-s", "name": "Group A vs B", "region": "Asia Pacific South"},
            {"id": "apac-n", "name": "Group A vs B", "region": "Asia Pacific North"},
        ]

        matches = find_event_matches(events, "Group A vs B")

        self.assertEqual(len(matches), 2)

    def test_does_not_match_series_id_characters(self) -> None:
        events = [
            {"id": "contains-b", "name": "Group A vs C", "region": "Asia Pacific South"},
            {"id": "target", "name": "Group A vs B", "region": "Asia Pacific South"},
        ]

        matches = find_event_matches(events, "Group A vs B")

        self.assertEqual([event["id"] for event in matches], ["target"])

    def test_group_phrase_must_match_event_name(self) -> None:
        events = [
            {"id": "ab", "name": "Group A vs B", "region": "Asia Pacific South"},
            {"id": "bc", "name": "Group B vs C", "region": "Asia Pacific South"},
        ]

        matches = find_event_matches(events, "Asia Pacific South Group A vs B")

        self.assertEqual([event["id"] for event in matches], ["ab"])
