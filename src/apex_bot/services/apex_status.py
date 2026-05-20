import json
import os
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import anyio
from dotenv import load_dotenv

JsonGetter = Callable[[str, dict[str, str]], Awaitable[dict[str, Any]]]


class ApexStatusError(RuntimeError):
    pass


@dataclass(frozen=True)
class ApexStatusConfig:
    api_key: str
    timeout_seconds: float = 8.0
    base_url: str = "https://api.mozambiquehe.re"

    @classmethod
    def from_env(cls, dotenv_path: str | None = None) -> "ApexStatusConfig":
        load_dotenv(dotenv_path=dotenv_path)
        timeout = os.getenv("HTTP_TIMEOUT_SECONDS", "8")
        try:
            timeout_seconds = float(timeout)
        except ValueError:
            timeout_seconds = 8.0
        return cls(
            api_key=os.getenv("APEX_STATUS_API_KEY", "").strip(),
            timeout_seconds=timeout_seconds,
        )


class ApexStatusClient:
    _cache: dict[str, tuple[float, dict[str, Any]]] = {}

    def __init__(
        self,
        config: ApexStatusConfig | None = None,
        get_json: JsonGetter | None = None,
    ) -> None:
        self.config = config or ApexStatusConfig.from_env()
        self._get_json = get_json or self._http_get_json

    async def map_rotation(self) -> dict[str, Any]:
        return await self._request("/maprotation", {"version": "2"}, cache_ttl_seconds=60)

    async def player_summary(self, player: str, platform: str) -> dict[str, Any]:
        return await self._request("/bridge", {"player": player, "platform": platform})

    async def player_summary_by_uid(self, uid: str, platform: str) -> dict[str, Any]:
        return await self._request("/bridge", {"uid": uid, "platform": platform})

    async def name_to_uid(self, player: str, platform: str) -> dict[str, Any]:
        return await self._request("/nametouid", {"player": player, "platform": platform})

    async def predator(self) -> dict[str, Any]:
        return await self._request("/predator", {}, cache_ttl_seconds=300)

    async def servers(self) -> dict[str, Any]:
        return await self._request("/servers", {}, cache_ttl_seconds=60)

    async def news(self, lang: str = "zh-CN") -> dict[str, Any]:
        return await self._request("/news", {"lang": lang})

    async def _request(
        self,
        path: str,
        params: dict[str, str],
        cache_ttl_seconds: int = 0,
    ) -> dict[str, Any]:
        if not self.config.api_key:
            raise ApexStatusError("缺少 APEX_STATUS_API_KEY 配置")
        request_params = {"auth": self.config.api_key, **params}
        cache_key = self._cache_key(path, request_params)
        if cache_ttl_seconds > 0:
            cached = self._get_cached(cache_key, cache_ttl_seconds)
            if cached is not None:
                return cached
        data = await self._get_json(path, request_params)
        self._raise_for_api_error(data)
        if cache_ttl_seconds > 0:
            self._cache[cache_key] = (time.monotonic(), data)
        return data

    async def _http_get_json(self, path: str, params: dict[str, str]) -> dict[str, Any]:
        return await anyio.to_thread.run_sync(self._sync_http_get_json, path, params)

    def _sync_http_get_json(self, path: str, params: dict[str, str]) -> dict[str, Any]:
        url = f"{self.config.base_url}{path}?{urlencode(params)}"
        request = Request(url, headers={"User-Agent": "apex-bot/0.1"})
        try:
            with urlopen(request, timeout=self.config.timeout_seconds) as response:
                body = response.read().decode("utf-8")
        except HTTPError as exc:
            if exc.code == 404 and path == "/bridge":
                raise ApexStatusError("未查询到该玩家") from exc
            if exc.code == 429:
                raise ApexStatusError("Apex Status API 请求过于频繁，请稍后再试") from exc
            raise ApexStatusError(f"Apex Status API 请求失败：HTTP {exc.code}") from exc
        except URLError as exc:
            raise ApexStatusError(f"Apex Status API 暂时不可用：{exc.reason}") from exc
        except TimeoutError as exc:
            raise ApexStatusError("Apex Status API 请求超时") from exc

        try:
            data = json.loads(body)
        except json.JSONDecodeError as exc:
            raise ApexStatusError("Apex Status API 返回内容不是有效 JSON") from exc
        if not isinstance(data, dict):
            raise ApexStatusError("Apex Status API 返回结构不符合预期")
        return data

    @staticmethod
    def _raise_for_api_error(data: dict[str, Any]) -> None:
        error = data.get("Error") or data.get("error")
        if error:
            raise ApexStatusError(str(error))

    @classmethod
    def _get_cached(cls, cache_key: str, ttl_seconds: int) -> dict[str, Any] | None:
        cached = cls._cache.get(cache_key)
        if cached is None:
            return None
        created_at, data = cached
        if time.monotonic() - created_at > ttl_seconds:
            cls._cache.pop(cache_key, None)
            return None
        return data

    @staticmethod
    def _cache_key(path: str, params: dict[str, str]) -> str:
        public_params = {key: value for key, value in params.items() if key != "auth"}
        return f"{path}?{urlencode(sorted(public_params.items()))}"
