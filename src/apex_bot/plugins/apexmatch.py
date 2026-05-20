from nonebot import on_command

from src.apex_bot.match_summary import build_latest_match_summary
from src.apex_bot.services.algs import AlgsError

apexmatch = on_command("apexmatch", priority=10, block=True)


@apexmatch.handle()
async def handle_apexmatch() -> None:
    try:
        await apexmatch.finish(await build_latest_match_summary())
    except AlgsError as exc:
        await apexmatch.finish(str(exc))
