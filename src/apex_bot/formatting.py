from typing import Any


def _value(data: dict[str, Any], *keys: str, default: str = "未知") -> Any:
    current: Any = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current if current not in (None, "") else default


def format_map_rotation(data: dict[str, Any]) -> str:
    current_map = _value(data, "battle_royale", "current", "map")
    remaining = _value(data, "battle_royale", "current", "remainingTimer")
    next_map = _value(data, "battle_royale", "next", "map")
    return "\n".join(
        [
            "Apex 地图轮换",
            f"当前地图：{current_map}",
            f"剩余时间：{remaining}",
            f"下一张：{next_map}",
        ]
    )


def format_player_summary(data: dict[str, Any]) -> str:
    global_info = data.get("global", {})
    rank = global_info.get("rank", {})
    legend = _value(data, "legends", "selected", "LegendName")
    rank_name = rank.get("rankName") or "未知"
    rank_div = rank.get("rankDiv")
    rank_score = rank.get("rankScore")
    rank_text = rank_name
    if rank_div not in (None, "", "未知", 0, "0"):
        rank_text = f"{rank_text} {_roman_rank(rank_div)}"
    if rank_score not in (None, "", "未知"):
        rank_text = f"{rank_text} {rank_score}"

    return "\n".join(
        [
            "Apex 玩家信息",
            f"玩家：{global_info.get('name') or '未知'}",
            f"平台：{global_info.get('platform') or '未知'}",
            f"等级：{global_info.get('level') or '未知'}",
            f"段位：{rank_text}",
            f"当前传奇：{legend}",
        ]
    )


def format_predator(data: dict[str, Any]) -> str:
    rp = data.get("RP", {})
    lines = ["Apex 猎杀分数线"]
    for platform in ("PC", "PS4", "X1", "SWITCH"):
        info = rp.get(platform)
        if not isinstance(info, dict):
            continue
        score = info.get("val", "未知")
        count = info.get("totalMastersAndPreds", "未知")
        lines.append(f"{platform}：{score}（大师/猎杀：{count}）")
    if len(lines) == 1:
        lines.append("暂无可展示数据")
    return "\n".join(lines)


def format_servers(data: dict[str, Any]) -> str:
    lines = ["Apex 服务器状态"]
    for name, info in data.items():
        if not isinstance(info, dict):
            continue
        if "Status" in info or "status" in info:
            lines.append(_format_server_line(name, info))
            continue
        for region, region_info in info.items():
            if isinstance(region_info, dict):
                lines.append(_format_server_line(f"{name} {region}", region_info))
    if len(lines) == 1:
        lines.append("暂无可展示数据")
    return "\n".join(lines[:12])


def _format_server_line(name: str, info: dict[str, Any]) -> str:
    status = info.get("Status") or info.get("status") or "未知"
    code = info.get("HTTPCode")
    suffix = f" HTTP {code}" if code not in (None, "") else ""
    return f"{name}：{status}{suffix}"


def format_algs_events(data: Any) -> str:
    events = _as_list(data)
    lines = ["ALGS 赛事"]
    for event in events[:8]:
        if not isinstance(event, dict):
            continue
        event_id = _first_present(event, "id", "seriesId", "series_id", "eventId")
        name = _first_present(event, "name", "eventName", "title")
        region = _first_present(event, "region", "regionName", "division")
        status = _first_present(event, "status", "state")
        start = _first_present(event, "startsAt", "startDate", "startTime", "date")
        lines.append(f"- {name} [{event_id}] {region} {status} {start}".strip())
    if len(lines) == 1:
        lines.append("暂无可展示赛事")
    return "\n".join(lines)


def format_algs_scores(data: Any) -> str:
    standings = _extract_standings(data)
    lines = ["ALGS 积分/结果"]
    for index, team in enumerate(standings[:10], start=1):
        if not isinstance(team, dict):
            continue
        name = _first_present(team, "teamName", "team", "name", "team_name")
        points = _first_present(team, "totalScore", "points", "score", "totalPoints", "total")
        kills = _team_kills(team)
        lines.append(f"{index}. {name}：{points} 分，击杀 {kills}")
    if len(lines) == 1:
        lines.append("暂无可展示积分/结果")
    return "\n".join(lines)


def format_algs_event_candidates(events: list[dict[str, Any]]) -> str:
    lines = ["匹配到多个 ALGS 赛事，请补充关键词或使用 seriesId："]
    for event in events[:8]:
        event_id = _first_present(event, "id", "seriesId", "series_id", "eventId")
        name = _first_present(event, "name", "eventName", "title")
        region = _first_present(event, "region", "regionName", "division")
        status = _first_present(event, "status", "state")
        lines.append(f"- {name} [{event_id}] {region} {status}".strip())
    return "\n".join(lines)


def _roman_rank(value: Any) -> str:
    mapping = {1: "I", 2: "II", 3: "III", 4: "IV"}
    try:
        return mapping.get(int(value), str(value))
    except (TypeError, ValueError):
        return str(value)


def _as_list(data: Any) -> list[Any]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("events", "data", "items", "results"):
            value = data.get(key)
            if isinstance(value, list):
                return value
    return []


def _extract_standings(data: Any) -> list[Any]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("standings", "scores", "results", "teams", "data"):
            value = data.get(key)
            if isinstance(value, list):
                return value
            if isinstance(value, dict):
                nested = _extract_standings(value)
                if nested:
                    return nested
        for value in data.values():
            if isinstance(value, dict):
                nested = _extract_standings(value)
                if nested:
                    return nested
    return []


def _first_present(data: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        value = data.get(key)
        if value not in (None, ""):
            return value
    return "未知"


def _team_kills(team: dict[str, Any]) -> Any:
    direct = _first_present(team, "kills", "killPoints", "kp")
    if direct != "未知":
        return direct
    games = team.get("games")
    if not isinstance(games, list):
        return "未知"
    total = 0
    found = False
    for game in games:
        if not isinstance(game, dict):
            continue
        kills = game.get("kills")
        if isinstance(kills, int | float):
            total += int(kills)
            found = True
    return total if found else "未知"
