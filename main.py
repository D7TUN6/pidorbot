import logging
import os
import sys
from datetime import datetime
from pathlib import Path

import aiosqlite
from telegram import BotCommand
from telegram.ext import (
    Application,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import db, handlers  # noqa: E402


async def scheduler_tick(context):
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    hour = now.hour
    weekday = now.weekday()

    last_day = context.bot_data.get("last_day")
    last_hour = context.bot_data.get("last_hour")

    if last_day != today:
        logging.info(f"daily cache reset for {today}")
        await handlers.scheduled_daily_reset(context)
        context.bot_data["last_day"] = today

    if hour == 0 and last_hour != 0:
        if weekday == 1:
            await handlers.scheduled_funny_tuesday(context)
        if weekday == 4:
            await handlers.scheduled_femboy_friday(context)

    context.bot_data["last_hour"] = hour


async def _post_init(application):
    db_path = os.environ.get("DB_PATH", "pidorbot.db")
    await db.init_schema(db_path)
    db_conn = await aiosqlite.connect(db_path)
    application.bot_data["db"] = db_conn

    bot = application.bot
    bot_info = await bot.get_me()
    bot_username = bot_info.username or ""
    logging.info(f"bot: @{bot_username} (id {bot_info.id})")

    handlers.set_bot_username(bot_username)

    await bot.set_my_commands([
        BotCommand("start", "start"),
        BotCommand("help", "help"),
        BotCommand("pidor", "random user"),
        BotCommand("pidortop", "top"),
        BotCommand("pidorjoin", "join"),
        BotCommand("pidorleave", "leave"),
        BotCommand("lang", "language"),
        BotCommand("force", "все боты пишут мяу"),
        BotCommand("stats", "статистика бота"),
    ])


async def _post_shutdown(application):
    db_conn = application.bot_data.get("db")
    if db_conn:
        await db_conn.close()


def main():
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
    )

    bot_api_url = os.environ.get("BOT_API_URL")

    builder = Application.builder()
    builder.token(os.environ["BOT_TOKEN"])

    if bot_api_url:
        logging.info(f"using local bot api server: {bot_api_url}")
        builder.base_url(bot_api_url + "/bot")

    builder.post_init(_post_init)
    builder.post_shutdown(_post_shutdown)

    application = builder.build()

    application.add_handler(MessageHandler(filters.TEXT | filters.COMMAND, handlers.handle_message))
    application.add_handler(CallbackQueryHandler(handlers.handle_callback))

    application.job_queue.run_repeating(
        scheduler_tick,
        interval=60,
        first=10,
    )

    logging.info("starting polling")
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
