from typing import Any

from src.apex_bot.formatting import format_algs_scores
from src.apex_bot.services.algs import AlgsClient, AlgsError, event_id


async def build_latest_match_summary(client: AlgsClient | None = None) -> str:
    algs_client = client or AlgsClient()
    events_data = await algs_client.events()
    events = _extract_events(events_data)
    if not events:
        raise AlgsError("未查询到该赛事")

    latest_event = _latest_event(events)
    latest_id = event_id(latest_event)
    if not latest_id:
        raise AlgsError("未查询到该赛事")
    scores = await algs_client.scores(latest_id)
    if not _has_scores(scores):
        raise AlgsError("未查询到该赛事")
    title = _match_title(latest_event)
    return f"{title}\n{format_algs_scores(scores)}"


def _extract_events(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict):
        value = data.get("data") or data.get("events") or data.get("items") or data.get("results")
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
    return []


def _event_sort_key(event: dict[str, Any]) -> str:
    return str(event.get("startsAt") or event.get("startDate") or event.get("startTime") or "")


def _latest_event(events: list[dict[str, Any]]) -> dict[str, Any]:
    completed = [
        event
        for event in events
        if str(event.get("status") or event.get("state") or "").lower() == "completed"
    ]
    source = completed or events
    return max(source, key=_event_sort_key)


def _match_title(event: dict[str, Any]) -> str:
    event_name = str(event.get("eventName") or "").strip()
    group_name = str(event.get("name") or "").strip()
    if event_name and group_name:
        return f"{event_name} {group_name}"
    return event_name or group_name or "ALGS Match"


def _has_scores(data: Any) -> bool:
    if isinstance(data, dict):
        payload = data.get("data", data)
        if isinstance(payload, dict):
            scores = payload.get("scores") or payload.get("standings") or payload.get("results")
            return isinstance(scores, list) and len(scores) > 0
    if isinstance(data, list):
        return len(data) > 0
    return False
