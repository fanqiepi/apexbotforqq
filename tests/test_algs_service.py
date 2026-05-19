import os
import unittest

from src.apex_bot.services.algs import AlgsClient, AlgsConfig, AlgsError


class AlgsClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_events_uses_api_key_header(self) -> None:
        calls = []

        async def fake_get(path, headers):
            calls.append((path, headers))
            return [{"id": "event-1", "name": "ALGS Pro League"}]

        client = AlgsClient(AlgsConfig(api_key="cito-key"), get_json=fake_get)

        result = await client.events()

        self.assertEqual(result, [{"id": "event-1", "name": "ALGS Pro League"}])
        self.assertEqual(calls, [("/apex/algs/events", {"x-api-key": "cito-key"})])

    async def test_scores_uses_series_id(self) -> None:
        calls = []

        async def fake_get(path, headers):
            calls.append((path, headers))
            return {"standings": [{"teamName": "TSM", "points": 42}]}

        client = AlgsClient(AlgsConfig(api_key="cito-key"), get_json=fake_get)

        result = await client.scores("series-1")

        self.assertEqual(result["standings"][0]["teamName"], "TSM")
        self.assertEqual(calls, [("/apex/algs/events/series-1/scores", {"x-api-key": "cito-key"})])

    async def test_missing_api_key_raises_clear_error(self) -> None:
        client = AlgsClient(AlgsConfig(api_key=""))

        with self.assertRaisesRegex(AlgsError, "CITO_API_KEY"):
            await client.events()


class AlgsConfigTests(unittest.TestCase):
    def test_config_reads_environment(self) -> None:
        old_key = os.environ.get("CITO_API_KEY")
        old_timeout = os.environ.get("HTTP_TIMEOUT_SECONDS")
        os.environ["CITO_API_KEY"] = "from-env"
        os.environ["HTTP_TIMEOUT_SECONDS"] = "15"
        try:
            config = AlgsConfig.from_env()
        finally:
            if old_key is None:
                os.environ.pop("CITO_API_KEY", None)
            else:
                os.environ["CITO_API_KEY"] = old_key
            if old_timeout is None:
                os.environ.pop("HTTP_TIMEOUT_SECONDS", None)
            else:
                os.environ["HTTP_TIMEOUT_SECONDS"] = old_timeout

        self.assertEqual(config.api_key, "from-env")
        self.assertEqual(config.timeout_seconds, 15.0)
