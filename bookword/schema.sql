-- Bookword database schema
-- Three related tables:
--   books                 (Open Library metadata)
--   reading_statuses      (Want to Read / Reading / Finished)
--   reading_list_entries  (links a book to a status, plus the personal note and saved date)

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS reading_list_entries;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS reading_statuses;

CREATE TABLE books (
    book_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ol_work_id         TEXT    NOT NULL UNIQUE,   -- e.g. OL27482W; recognizes the same book later
    title              TEXT    NOT NULL,
    author             TEXT    NOT NULL,
    first_publish_year INTEGER,
    cover_id           INTEGER                    -- Open Library cover id (optional)
);

CREATE TABLE reading_statuses (
    status_id   INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    sort_order  INTEGER NOT NULL
);

CREATE TABLE reading_list_entries (
    entry_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id    INTEGER NOT NULL UNIQUE,           -- a book can be on the list only once
    status_id  INTEGER NOT NULL,
    note       TEXT    NOT NULL DEFAULT '',
    saved_at   TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (book_id)   REFERENCES books (book_id) ON DELETE CASCADE,
    FOREIGN KEY (status_id) REFERENCES reading_statuses (status_id)
);
