import argparse
import sys

from src.apex_bot.formatting import (
    format_algs_event_candidates,
    format_algs_events,
    format_algs_scores,
    format_map_rotation,
    format_player_summary,
    format_predator,
    format_servers,
)
from src.apex_bot.services.algs import AlgsClient, AlgsError, event_id, find_event_matches
from src.apex_bot.services.apex_status import ApexStatusClient, ApexStatusError


async def run_cli(argv: list[str] | None = None) -> str:
    parser = argparse.ArgumentParser(prog="apex-bot")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("map")
    subparsers.add_parser("pred")
    subparsers.add_parser("server")

    player_parser = subparsers.add_parser("player")
    player_parser.add_argument("name", nargs="?")
    player_parser.add_argument("platform", nargs="?", default="PC")

    algs_parser = subparsers.add_parser("algs")
    algs_parser.add_argument("action", nargs="?", default="schedule")
    algs_parser.add_argument("query", nargs="*")

    args = parser.parse_args(argv)
    try:
        if args.command == "map":
            client = ApexStatusClient()
            return format_map_rotation(await client.map_rotation())
        if args.command == "pred":
            client = ApexStatusClient()
            return format_predator(await client.predator())
        if args.command == "server":
            client = ApexStatusClient()
            return format_servers(await client.servers())
        if args.command == "player":
            if not args.name:
                return "用法：python -m src.apex_bot.cli player 玩家名 平台"
            client = ApexStatusClient()
            return format_player_summary(await client.player_summary(args.name, args.platform.upper()))
        if args.command == "algs":
            client = AlgsClient()
            if args.action == "schedule":
                return format_algs_events(await client.events())
            if args.action in {"standings", "result"}:
                if not args.query:
                    return f"用法：python -m src.apex_bot.cli algs {args.action} 赛事关键词或 seriesId"
                series_id_or_query = " ".join(args.query)
                series_id = await _resolve_algs_series_id(client, series_id_or_query)
                if isinstance(series_id, list):
                    return format_algs_event_candidates(series_id)
                return format_algs_scores(await client.scores(series_id))
    except (ApexStatusError, AlgsError) as exc:
        return str(exc)

    return "用法：python -m src.apex_bot.cli {map|pred|server|player}"


async def _resolve_algs_series_id(client: AlgsClient, query: str) -> str | list[dict[str, object]]:
    if query.startswith("01"):
        return query
    matches = find_event_matches(await client.events(), query)
    if len(matches) == 1:
        return event_id(matches[0])
    if len(matches) > 1:
        return matches
    raise AlgsError("未找到匹配的 ALGS 赛事，请先使用 algs schedule 查看赛事列表")


def main() -> None:
    import anyio

    output = anyio.run(run_cli, sys.argv[1:])
    print(output)


if __name__ == "__main__":
    main()
