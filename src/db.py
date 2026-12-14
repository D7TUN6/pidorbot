import aiosqlite
from datetime import datetime


async def init_schema(db_path):
    async with aiosqlite.connect(db_path) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS participants (
                chat_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                username TEXT NOT NULL,
                PRIMARY KEY (chat_id, user_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS chat_settings (
                chat_id INTEGER PRIMARY KEY,
                lang TEXT NOT NULL DEFAULT 'ru'
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS daily_cache (
                chat_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                username TEXT NOT NULL,
                PRIMARY KEY (chat_id, date)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS selection_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                username TEXT NOT NULL,
                selected_at TEXT NOT NULL
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS scheduled_sent (
                date TEXT NOT NULL,
                key TEXT NOT NULL,
                PRIMARY KEY (date, key)
            )
        """)
        await db.commit()


async def claim_scheduled_send(db, date, key):
    cursor = await db.execute(
        "INSERT OR IGNORE INTO scheduled_sent (date, key) VALUES (?, ?)",
        (date, key)
    )
    await db.commit()
    return cursor.rowcount > 0


async def join(db, chat_id, user_id, username):
    cursor = await db.execute(
        "SELECT COUNT(*) FROM participants WHERE chat_id = ? AND user_id = ?",
        (chat_id, user_id)
    )
    row = await cursor.fetchone()
    if row[0] > 0:
        return False
    await db.execute(
        "INSERT INTO participants (chat_id, user_id, username) VALUES (?, ?, ?)",
        (chat_id, user_id, username)
    )
    await db.commit()
    return True


async def leave(db, chat_id, user_id):
    cursor = await db.execute(
        "DELETE FROM participants WHERE chat_id = ? AND user_id = ?",
        (chat_id, user_id)
    )
    await db.commit()
    return cursor.rowcount > 0


async def get_participants(db, chat_id):
    cursor = await db.execute(
        "SELECT user_id, username FROM participants WHERE chat_id = ?",
        (chat_id,)
    )
    return await cursor.fetchall()


async def get_cached(db, chat_id, date):
    cursor = await db.execute(
        "SELECT user_id, username FROM daily_cache WHERE chat_id = ? AND date = ?",
        (chat_id, date)
    )
    return await cursor.fetchone()


async def set_cached(db, chat_id, date, user_id, username):
    await db.execute(
        "INSERT OR REPLACE INTO daily_cache (chat_id, date, user_id, username) VALUES (?, ?, ?, ?)",
        (chat_id, date, user_id, username)
    )
    await db.commit()


async def record_selection(db, chat_id, user_id, username):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    await db.execute(
        "INSERT INTO selection_history (chat_id, user_id, username, selected_at) VALUES (?, ?, ?, ?)",
        (chat_id, user_id, username, now)
    )
    await db.commit()


async def get_top(db, chat_id, limit=10):
    cursor = await db.execute(
        "SELECT username, COUNT(*) as cnt FROM selection_history WHERE chat_id = ? GROUP BY user_id ORDER BY cnt DESC LIMIT ?",
        (chat_id, limit)
    )
    return await cursor.fetchall()


async def clear_daily_cache(db, chat_id):
    await db.execute("DELETE FROM daily_cache WHERE chat_id = ?", (chat_id,))
    await db.commit()


async def get_lang(db, chat_id):
    cursor = await db.execute(
        "SELECT lang FROM chat_settings WHERE chat_id = ?",
        (chat_id,)
    )
    row = await cursor.fetchone()
    return row[0] if row else "ru"


async def set_lang(db, chat_id, lang):
    await db.execute(
        "INSERT OR REPLACE INTO chat_settings (chat_id, lang) VALUES (?, ?)",
        (chat_id, lang)
    )
    await db.commit()


async def get_all_chats(db):
    cursor = await db.execute("SELECT DISTINCT chat_id FROM participants")
    rows = await cursor.fetchall()
    chats = [r[0] for r in rows]
    cursor = await db.execute("SELECT chat_id FROM chat_settings")
    rows = await cursor.fetchall()
    for r in rows:
        if r[0] not in chats:
            chats.append(r[0])
    return chats
