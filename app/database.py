"""SQLite storage for StockScan's local lookup history.

Product information is retrieved from Open Food Facts. SQLite is used only
to keep a small history of searches on this computer.
"""
import sqlite3
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_DIR = PROJECT_ROOT / "instance"
DATABASE_PATH = DATABASE_DIR / "stockscan.db"


def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS lookup_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                barcode TEXT NOT NULL,
                product_name TEXT,
                source TEXT NOT NULL,
                found INTEGER NOT NULL DEFAULT 0,
                looked_up_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_lookup_history_date
            ON lookup_history(looked_up_at DESC)
        """)


def save_lookup_history(barcode, product_name, source, found):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO lookup_history
                (barcode, product_name, source, found, looked_up_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            barcode,
            product_name,
            source,
            1 if found else 0,
            datetime.now().astimezone().isoformat(timespec="seconds")
        ))


def get_recent_history(limit=10):
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT id, barcode, product_name, source, found, looked_up_at
            FROM lookup_history
            ORDER BY id DESC
            LIMIT ?
        """, (max(1, min(int(limit), 100)),)).fetchall()

    results = []
    for row in rows:
        try:
            looked_up = datetime.fromisoformat(row["looked_up_at"])
            formatted_time = looked_up.strftime("%d %b %Y, %H:%M")
        except (TypeError, ValueError):
            formatted_time = row["looked_up_at"]

        results.append({
            "id": row["id"],
            "barcode": row["barcode"],
            "name": row["product_name"] or "Unknown product",
            "source": row["source"],
            "found": bool(row["found"]),
            "looked_up_at": formatted_time
        })
    return results


def clear_lookup_history():
    with get_connection() as connection:
        connection.execute("DELETE FROM lookup_history")
