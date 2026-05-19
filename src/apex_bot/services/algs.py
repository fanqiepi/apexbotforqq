import json
import os
import re
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import anyio
from dotenv import load_dotenv

JsonGetter = Callable[[str, dict[str, str]], Awaitable[Any]]


class AlgsError(RuntimeError):
    pass


@dataclass(frozen=True)
class AlgsConfig:
    api_key: str
    timeout_seconds: float = 8.0
    base_url: str = "https://api.citoapi.com/api/v1"

    @classmethod
    def from_env(cls, dotenv_path: str | None = None) -> "AlgsConfig":
        load_dotenv(dotenv_path=dotenv_path)
        timeout = os.getenv("HTTP_TIMEOUT_SECONDS", "8")
        try:
            timeout_seconds = float(timeout)
        except ValueError:
            timeout_seconds = 8.0
        return cls(
            api_key=os.getenv("CITO_API_KEY", "").strip(),
            timeout_seconds=timeout_seconds,
        )


class AlgsClient:
    _events_cache: tuple[float, Any] | None = None

    def __init__(
        self,
        config: AlgsConfig | None = None,
        get_json: JsonGetter | None = None,
    ) -> None:
        self.config = config or AlgsConfig.from_env()
        self._get_json = get_json or self._http_get_json

    async def events(self) -> Any:
        if not self.config.api_key:
            raise AlgsError("缺少 CITO_API_KEY 配置")
        if self._events_cache is not None:
            created_at, data = self._events_cache
            if time.monotonic() - created_at <= 300:
                return data
        data = await self._request("/apex/algs/events")
        self.__class__._events_cache = (time.monotonic(), data)
        return data

    async def scores(self, series_id: str) -> Any:
        return await self._request(f"/apex/algs/events/{series_id}/scores")

    async def _request(self, path: str) -> Any:
        if not self.config.api_key:
            raise AlgsError("缺少 CITO_API_KEY 配置")
        data = await self._get_json(path, {"x-api-key": self.config.api_key})
        self._raise_for_api_error(data)
        return data

    async def _http_get_json(self, path: str, headers: dict[str, str]) -> Any:
        return await anyio.to_thread.run_sync(self._sync_http_get_json, path, headers)

    def _sync_http_get_json(self, path: str, headers: dict[str, str]) -> Any:
        request = Request(
            f"{self.config.base_url}{path}",
            headers={"User-Agent": "apex-bot/0.1", **headers},
        )
        try:
            with urlopen(request, timeout=self.config.timeout_seconds) as response:
                body = response.read().decode("utf-8")
        except HTTPError as exc:
            if exc.code == 401:
                raise AlgsError("Cito API 认证失败，请检查 CITO_API_KEY") from exc
            if exc.code == 429:
                raise AlgsError("Cito API 请求过于频繁，请稍后再试") from exc
            raise AlgsError(f"Cito API 请求失败：HTTP {exc.code}") from exc
        except URLError as exc:
            raise AlgsError(f"Cito API 暂时不可用：{exc.reason}") from exc
        except TimeoutError as exc:
            raise AlgsError("Cito API 请求超时") from exc

        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise AlgsError("Cito API 返回内容不是有效 JSON") from exc

    @staticmethod
    def _raise_for_api_error(data: Any) -> None:
        if isinstance(data, dict):
            error = data.get("error") or data.get("Error") or data.get("message")
            if error:
                raise AlgsError(str(error))


def find_event_matches(events_data: Any, query: str) -> list[dict[str, Any]]:
    events = _extract_events(events_data)
    terms = _normalize_query(query)
    group_phrase = _extract_group_phrase(query)
    if not terms:
        return []

    matches: list[dict[str, Any]] = []
    for event in events:
        if not isinstance(event, dict):
            continue
        haystack = _event_search_text(event)
        event_name = str(event.get("name") or "").lower()
        if group_phrase and group_phrase not in event_name:
            continue
        if all(term in haystack for term in terms):
            matches.append(event)
    return matches


def event_id(event: dict[str, Any]) -> str:
    for key in ("id", "seriesId", "series_id", "eventId"):
        value = event.get(key)
        if isinstance(value, str) and value:
            return value
    return ""


def _extract_events(data: Any) -> list[Any]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("data", "events", "items", "results"):
            value = data.get(key)
            if isinstance(value, list):
                return value
    return []


def _normalize_query(query: str) -> list[str]:
    aliases = {
        "apac": "asia pacific",
        "south": "south",
        "north": "north",
        "emea": "europe middle east and africa",
        "na": "americas",
        "america": "americas",
    }
    normalized = query.lower().replace("_", " ").replace("-", " ")
    terms: list[str] = []
    for raw in normalized.split():
        if len(raw) == 1:
            continue
        replacement = aliases.get(raw, raw)
        terms.extend(term for term in replacement.split() if len(term) > 1)
    return terms


def _extract_group_phrase(query: str) -> str:
    normalized = query.lower().replace("_", " ").replace("-", " ")
    match = re.search(r"group\s+([abc])\s+vs\s+([abc])", normalized)
    if not match:
        return ""
    left, right = match.groups()
    return f"group {left} vs {right}"


def _event_search_text(event: dict[str, Any]) -> str:
    values = []
    for key in ("name", "eventName", "region", "status", "state", "startsAt"):
        value = event.get(key)
        if value is not None:
            values.append(str(value))
    return " ".join(values).lower().replace("_", " ").replace("-", " ")
