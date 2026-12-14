import logging
import random
from datetime import datetime

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from src import db, i18n

from botcommon import FORCE_REPLY, stats_message

BOT_USERNAME = ""


def set_bot_username(name):
    global BOT_USERNAME
    BOT_USERNAME = name


def get_bot_username():
    return BOT_USERNAME


def strip_bot_suffix(text, bot_username):
    trimmed = text.strip()
    if not trimmed.startswith('/'):
        return trimmed, True

    at_pos = trimmed.find('@')
    if at_pos != -1:
        after_at = trimmed[at_pos + 1:]
        space_pos = after_at.find(' ')
        if space_pos == -1:
            username = after_at
            rest = ""
        else:
            username = after_at[:space_pos]
            rest = after_at[space_pos:].strip()

        if username.lower() == bot_username.lower():
            cmd_part = trimmed[:at_pos]
            if not rest:
                return cmd_part, True
            return f"{cmd_part} {rest}", True
        return trimmed, False

    return trimmed, True


class Reply:
    def __init__(self, text, keyboard=None):
        self.text = text
        self.keyboard = keyboard

    @classmethod
    def new(cls, text):
        return cls(text)

    @classmethod
    def with_keyboard(cls, text, kb):
        return cls(text, kb)


def lang_keyboard():
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("english", callback_data="lang:en"),
        InlineKeyboardButton("русский", callback_data="lang:ru"),
    ]])


async def handle_start(db_conn, chat_id):
    lang = await db.get_lang(db_conn, chat_id)
    text = i18n.t("welcome", lang)
    return Reply.with_keyboard(text, lang_keyboard())


async def handle_join(db_conn, chat_id, user_id, username, lang):
    if not username:
        return Reply.new(i18n.t("no_username", lang))
    joined = await db.join(db_conn, chat_id, user_id, username)
    if joined:
        return Reply.new(i18n.t("pidor_joined", lang))
    else:
        return Reply.new(i18n.t("pidor_already_joined", lang))


async def handle_leave(db_conn, chat_id, user_id, lang):
    removed = await db.leave(db_conn, chat_id, user_id)
    if removed:
        return Reply.new(i18n.t("pidor_left", lang))
    else:
        return Reply.new(i18n.t("pidor_not_in_list", lang))


async def handle_pidor(db_conn, chat_id, lang):
    today = datetime.now().strftime("%Y-%m-%d")

    cached = await db.get_cached(db_conn, chat_id, today)
    if cached:
        _, username = cached
        return Reply.new(i18n.t_fmt("pidor_cached", lang, {"{username}": username}))

    participants = await db.get_participants(db_conn, chat_id)
    if not participants:
        return Reply.new(i18n.t("pidor_no_participants", lang))

    user_id, username = random.choice(participants)

    await db.set_cached(db_conn, chat_id, today, user_id, username)
    await db.record_selection(db_conn, chat_id, user_id, username)

    return Reply.new(i18n.t_fmt("pidor_result", lang, {"{username}": username}))


async def handle_top(db_conn, chat_id, lang):
    top = await db.get_top(db_conn, chat_id, 10)
    if not top:
        return Reply.new(i18n.t("pidortop_empty", lang))

    result = f"{i18n.t('pidortop_title', lang)}\n\n"
    for i, (username, count) in enumerate(top):
        result += i18n.t_fmt(
            "pidortop_entry",
            lang,
            {
                "{rank}": str(i + 1),
                "{username}": username,
                "{count}": str(count),
            }
        )
        result += "\n"

    return Reply.new(result.strip())


async def handle_lang_set(db_conn, chat_id, new_lang):
    if new_lang in ("en", "ru"):
        await db.set_lang(db_conn, chat_id, new_lang)
        return Reply.new(i18n.t("lang_set", new_lang))
    else:
        return Reply.new(i18n.t("lang_invalid", "ru"))


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    if not msg or not msg.text:
        return

    chat_id = msg.chat.id
    user = msg.from_user
    if not user:
        return

    user_id = user.id
    username = user.username or ""

    clean_text, is_targeted = strip_bot_suffix(msg.text, get_bot_username())
    if not is_targeted:
        return

    db_conn = context.bot_data.get("db")

    reply = None
    first_word = clean_text.split()[0].lower() if clean_text.split() else ""
    if first_word == "/force":
        reply = Reply.new(FORCE_REPLY)
    elif first_word == "/stats":
        reply = Reply.new(stats_message("pidorbot"))
    elif clean_text == "/start":
        reply = await handle_start(db_conn, chat_id)
    elif clean_text == "/help":
        lang = await db.get_lang(db_conn, chat_id)
        reply = Reply.new(i18n.t("help", lang))
    elif clean_text == "/pidorjoin":
        lang = await db.get_lang(db_conn, chat_id)
        reply = await handle_join(db_conn, chat_id, user_id, username, lang)
    elif clean_text == "/pidorleave":
        lang = await db.get_lang(db_conn, chat_id)
        reply = await handle_leave(db_conn, chat_id, user_id, lang)
    elif clean_text == "/pidor":
        lang = await db.get_lang(db_conn, chat_id)
        reply = await handle_pidor(db_conn, chat_id, lang)
    elif clean_text == "/pidortop":
        lang = await db.get_lang(db_conn, chat_id)
        reply = await handle_top(db_conn, chat_id, lang)
    elif clean_text == "/lang":
        lang = await db.get_lang(db_conn, chat_id)
        reply = Reply.new(i18n.t("lang_invalid", lang))
    elif clean_text.startswith("/lang "):
        new_lang = clean_text[len("/lang "):].strip().lower()
        reply = await handle_lang_set(db_conn, chat_id, new_lang)

    if reply:
        kwargs = {"reply_to_message_id": msg.message_id}
        if reply.keyboard:
            kwargs["reply_markup"] = reply.keyboard
        await msg.reply_text(reply.text, **kwargs)


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query or not query.data:
        return

    data = query.data
    chat_id = query.message.chat.id if query.message else 0

    if data.startswith("lang:"):
        lang = data[len("lang:"):]
        if lang in ("en", "ru"):
            db_conn = context.bot_data.get("db")
            await db.set_lang(db_conn, chat_id, lang)
            if query.message:
                await query.edit_message_text(i18n.t("lang_chosen", lang))
            await query.answer()


async def send_scheduled(context: ContextTypes.DEFAULT_TYPE, key):
    db_conn = context.bot_data.get("db")
    today = datetime.now().strftime("%Y-%m-%d")
    if not await db.claim_scheduled_send(db_conn, today, key):
        logging.info(f"scheduled message '{key}' already sent for {today}")
        return
    chats = await db.get_all_chats(db_conn)
    bot = context.bot
    for chat_id in chats:
        lang = await db.get_lang(db_conn, chat_id)
        text = i18n.t(key, lang)
        try:
            await bot.send_message(chat_id, text)
        except Exception as e:
            logging.error(f"failed to send scheduled message to {chat_id}: {e}")


async def scheduled_funny_tuesday(context: ContextTypes.DEFAULT_TYPE):
    now = datetime.now()
    if now.weekday() != 1:
        return
    await send_scheduled(context, "furry_tuesday")


async def scheduled_femboy_friday(context: ContextTypes.DEFAULT_TYPE):
    now = datetime.now()
    if now.weekday() != 4:
        return
    await send_scheduled(context, "femboy_friday")


async def scheduled_daily_reset(context: ContextTypes.DEFAULT_TYPE):
    db_conn = context.bot_data.get("db")
    chats = await db.get_all_chats(db_conn)
    for chat_id in chats:
        try:
            await db.clear_daily_cache(db_conn, chat_id)
        except Exception as e:
            logging.error(f"failed to clear cache for {chat_id}: {e}")
