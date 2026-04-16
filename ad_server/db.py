import aiosqlite
import json
import datetime

DB_PATH = "auction_logs.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS auction_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                auction_id TEXT,
                imp_id TEXT,
                winner_seat TEXT,
                winner_price REAL,
                all_bids_json TEXT,
                adm TEXT,
                confirmed INTEGER DEFAULT 0,
                timestamp TEXT
            )
        ''')
        await db.commit()

async def log_auction(auction_id: str, imp_id: str, winner_seat: str, winner_price: float, all_bids: list, adm: str):
    timestamp = datetime.datetime.utcnow().isoformat()
    all_bids_json = json.dumps(all_bids)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO auction_logs (auction_id, imp_id, winner_seat, winner_price, all_bids_json, adm, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (auction_id, imp_id, winner_seat, winner_price, all_bids_json, adm, timestamp))
        await db.commit()

async def confirm_win(auction_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            UPDATE auction_logs SET confirmed = 1 WHERE auction_id = ?
        ''', (auction_id,))
        await db.commit()

async def get_recent_logs(limit: int = 50):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute('SELECT * FROM auction_logs ORDER BY id DESC LIMIT ?', (limit,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
