import os
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

from src.apex_bot.services.apex_status import (
    ApexStatusClient,
    ApexStatusConfig,
    ApexStatusError,
)


class ApexStatusClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_map_rotation_uses_auth_and_version(self) -> None:
        calls = []

        async def fake_get(path, params):
            calls.append((path, params))
            return {"battle_royale": {"current": {"map": "World's Edge"}}}

        client = ApexStatusClient(ApexStatusConfig(api_key="secret"), get_json=fake_get)

        result = await client.map_rotation()

        self.assertEqual(result["battle_royale"]["current"]["map"], "World's Edge")
        self.assertEqual(calls, [("/maprotation", {"auth": "secret", "version": "2"})])

    async def test_player_summary_accepts_name_and_platform(self) -> None:
        calls = []

        async def fake_get(path, params):
            calls.append((path, params))
            return {"global": {"name": "Player", "level": 500}}

        client = ApexStatusClient(ApexStatusConfig(api_key="secret"), get_json=fake_get)

        result = await client.player_summary("Player", "PC")

        self.assertEqual(result["global"]["level"], 500)
        self.assertEqual(calls, [("/bridge", {"auth": "secret", "player": "Player", "platform": "PC"})])

    async def test_player_summary_accepts_uid_and_platform(self) -> None:
        calls = []

        async def fake_get(path, params):
            calls.append((path, params))
            return {"global": {"uid": "1008114351642", "level": 500}}

        client = ApexStatusClient(ApexStatusConfig(api_key="secret"), get_json=fake_get)

        result = await client.player_summary_by_uid("1008114351642", "PC")

        self.assertEqual(result["global"]["uid"], "1008114351642")
        self.assertEqual(calls, [("/bridge", {"auth": "secret", "uid": "1008114351642", "platform": "PC"})])

    async def test_missing_api_key_raises_clear_error(self) -> None:
        client = ApexStatusClient(ApexStatusConfig(api_key=""))

        with self.assertRaisesRegex(ApexStatusError, "APEX_STATUS_API_KEY"):
            await client.predator()

    def test_http_429_raises_rate_limit_error(self) -> None:
        client = ApexStatusClient(ApexStatusConfig(api_key="secret"))

        with patch(
            "src.apex_bot.services.apex_status.urlopen",
            side_effect=HTTPError("url", 429, "Too Many Requests", {}, None),
        ):
            with self.assertRaisesRegex(ApexStatusError, "请求过于频繁"):
                client._sync_http_get_json("/maprotation", {"auth": "secret"})

    def test_http_404_raises_player_not_found_error(self) -> None:
        client = ApexStatusClient(ApexStatusConfig(api_key="secret"))

        with patch(
            "src.apex_bot.services.apex_status.urlopen",
            side_effect=HTTPError("url", 404, "Not Found", {}, None),
        ):
            with self.assertRaisesRegex(ApexStatusError, "未查询到该玩家"):
                client._sync_http_get_json("/bridge", {"auth": "secret", "player": "missing", "platform": "PC"})


class ApexStatusConfigTests(unittest.TestCase):
    def test_config_reads_environment(self) -> None:
        old_key = os.environ.get("APEX_STATUS_API_KEY")
        old_timeout = os.environ.get("HTTP_TIMEOUT_SECONDS")
        os.environ["APEX_STATUS_API_KEY"] = "from-env"
        os.environ["HTTP_TIMEOUT_SECONDS"] = "12"
        try:
            config = ApexStatusConfig.from_env()
        finally:
            if old_key is None:
                os.environ.pop("APEX_STATUS_API_KEY", None)
            else:
                os.environ["APEX_STATUS_API_KEY"] = old_key
            if old_timeout is None:
                os.environ.pop("HTTP_TIMEOUT_SECONDS", None)
            else:
                os.environ["HTTP_TIMEOUT_SECONDS"] = old_timeout

        self.assertEqual(config.api_key, "from-env")
        self.assertEqual(config.timeout_seconds, 12.0)

    def test_config_loads_dotenv_file(self) -> None:
        old_key = os.environ.pop("APEX_STATUS_API_KEY", None)
        old_timeout = os.environ.pop("HTTP_TIMEOUT_SECONDS", None)
        try:
            config = ApexStatusConfig.from_env("tests/fixtures/apex_status.env")
        finally:
            if old_key is None:
                os.environ.pop("APEX_STATUS_API_KEY", None)
            else:
                os.environ["APEX_STATUS_API_KEY"] = old_key
            if old_timeout is None:
                os.environ.pop("HTTP_TIMEOUT_SECONDS", None)
            else:
                os.environ["HTTP_TIMEOUT_SECONDS"] = old_timeout

        self.assertEqual(config.api_key, "from-dotenv")
        self.assertEqual(config.timeout_seconds, 9.0)
