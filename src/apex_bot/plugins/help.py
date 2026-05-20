from nonebot import on_command

from src.apex_bot.help_text import build_help_text

help_command = on_command("help", aliases={"apexhelp", "帮助"}, priority=5, block=True)


@help_command.handle()
async def handle_help() -> None:
    await help_command.finish(build_help_text())
