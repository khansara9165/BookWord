"""Create (or reset) bookword.db from schema.sql and add the seed data.

Run:  python init_db.py
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "bookword.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

STATUSES = [(1, "Want to Read", 1), (2, "Reading", 2), (3, "Finished", 3)]


def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        conn.executescript(f.read())

    conn.executemany(
        "INSERT INTO reading_statuses (status_id, name, sort_order) VALUES (?, ?, ?)", STATUSES
    )

    # Seed one book and one reading-list entry (the example record from the proposal)
    cur = conn.execute(
        "INSERT INTO books (ol_work_id, title, author, first_publish_year, cover_id) "
        "VALUES (?, ?, ?, ?, ?)",
        ("OL27482W", "The Hobbit", "J.R.R. Tolkien", 1937, 14627509),
    )
    conn.execute(
        "INSERT INTO reading_list_entries (book_id, status_id, note) VALUES (?, ?, ?)",
        (cur.lastrowid, 2, "Started this weekend."),
    )

    conn.commit()
    conn.close()
    print(f"Database created at {DB_PATH}")


if __name__ == "__main__":
    init_db()
