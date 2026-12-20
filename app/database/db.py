import sqlite3
from pathlib import Path

# Project root
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Database folder
DATA_DIR = BASE_DIR / "data"

# Create data folder if it doesn't exist
DATA_DIR.mkdir(exist_ok=True)

# Database file
DB_PATH = DATA_DIR / "businesses.db"

# Columns added after the first version of the table. Each is added
# automatically to older databases, so nothing ever needs to be
# deleted or re-scraped when the schema grows.
#
# status values: new, contacted, replied, interested, demo_sent,
#                closed, not_interested, call_only
NEW_COLUMNS = {
    "whatsapp_failed": "INTEGER DEFAULT 0",
    "status": "TEXT DEFAULT 'new'",
    "follow_up_date": "TEXT",
    "last_contacted_at": "TIMESTAMP",
    "lead_score": "REAL",
    "notes": "TEXT",
}


def get_connection():
    """
    Returns a SQLite connection.
    """
    return sqlite3.connect(DB_PATH)


def create_tables():
    """
    Creates the businesses table if it doesn't exist, then adds any
    columns an older database is missing.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS businesses (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            category TEXT,

            phone TEXT,

            website TEXT,

            rating REAL,

            reviews INTEGER,

            address TEXT,

            maps_url TEXT UNIQUE,

            contacted INTEGER DEFAULT 0,

            interested INTEGER DEFAULT 0,

            website_delivered INTEGER DEFAULT 0,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)

    cursor.execute("PRAGMA table_info(businesses)")
    existing_columns = {row[1] for row in cursor.fetchall()}

    for column, definition in NEW_COLUMNS.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE businesses ADD COLUMN {column} {definition}"
            )

    # Bring status in line with the older yes/no flags. Safe to run
    # every time: it only touches rows still at 'new'.
    cursor.execute("""
        UPDATE businesses SET status = 'contacted'
        WHERE contacted = 1 AND status = 'new'
    """)
    cursor.execute("""
        UPDATE businesses SET status = 'call_only'
        WHERE whatsapp_failed = 1 AND status = 'new'
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("✅ Database created successfully.")
