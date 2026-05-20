from nonebot import on_command
from nonebot.adapters.onebot.v11 import Message
from nonebot.params import CommandArg

from src.apex_bot.formatting import (
    format_map_rotation,
    format_player_summary,
    format_predator,
    format_servers,
)
from src.apex_bot.platforms import normalize_platform
from src.apex_bot.services.apex_status import ApexStatusClient, ApexStatusError

apex_map = on_command("apexmap", aliases={"地图"}, priority=10, block=True)
apex_pred = on_command("apexpred", aliases={"猎杀分"}, priority=10, block=True)
apex_server = on_command("apexserver", aliases={"服务器"}, priority=10, block=True)
apex_player = on_command("apex", priority=10, block=True)


@apex_map.handle()
async def handle_apex_map() -> None:
    client = ApexStatusClient()
    try:
        data = await client.map_rotation()
    except ApexStatusError as exc:
        await apex_map.finish(str(exc))
    await apex_map.finish(format_map_rotation(data))


@apex_pred.handle()
async def handle_apex_pred() -> None:
    client = ApexStatusClient()
    try:
        data = await client.predator()
    except ApexStatusError as exc:
        await apex_pred.finish(str(exc))
    await apex_pred.finish(format_predator(data))


@apex_server.handle()
async def handle_apex_server() -> None:
    client = ApexStatusClient()
    try:
        data = await client.servers()
    except ApexStatusError as exc:
        await apex_server.finish(str(exc))
    await apex_server.finish(format_servers(data))


@apex_player.handle()
async def handle_apex_player(args: Message = CommandArg()) -> None:
    text = args.extract_plain_text().strip()
    parts = text.split()
    if not parts:
        await apex_player.finish("用法：/apex 玩家名 平台，例如 /apex Player PC")

    player = parts[0]
    platform = normalize_platform(parts[1]) if len(parts) > 1 else "PC"
    client = ApexStatusClient()
    try:
        if player.isdigit():
            data = await client.player_summary_by_uid(player, platform)
        else:
            data = await client.player_summary(player, platform)
    except ApexStatusError as exc:
        await apex_player.finish(str(exc))
    await apex_player.finish(format_player_summary(data))
