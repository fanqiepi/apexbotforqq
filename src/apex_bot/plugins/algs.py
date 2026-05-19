from nonebot import on_command
from nonebot.adapters.onebot.v11 import Message
from nonebot.params import CommandArg

from src.apex_bot.formatting import (
    format_algs_event_candidates,
    format_algs_events,
    format_algs_scores,
)
from src.apex_bot.services.algs import AlgsClient, AlgsError, event_id, find_event_matches

algs = on_command("algs", priority=10, block=True)


@algs.handle()
async def handle_algs(args: Message = CommandArg()) -> None:
    text = args.extract_plain_text().strip()
    parts = text.split()
    command = parts[0].lower() if parts else "schedule"

    client = AlgsClient()
    try:
        if command == "schedule":
            await algs.finish(format_algs_events(await client.events()))
        if command in {"standings", "result"}:
            if len(parts) < 2:
                await algs.finish(f"用法：/algs {command} 赛事关键词或 seriesId")
            query = " ".join(parts[1:])
            series_id = await _resolve_series_id(client, query)
            await algs.finish(format_algs_scores(await client.scores(series_id)))
    except AlgsError as exc:
        await algs.finish(str(exc))

    await algs.finish("用法：/algs schedule 或 /algs standings seriesId")


async def _resolve_series_id(client: AlgsClient, query: str) -> str:
    if query.startswith("01"):
        return query
    matches = find_event_matches(await client.events(), query)
    if len(matches) == 1:
        return event_id(matches[0])
    if len(matches) > 1:
        await algs.finish(format_algs_event_candidates(matches))
    await algs.finish("未找到匹配的 ALGS 赛事，请先使用 /algs schedule 查看赛事列表")
    return ""
