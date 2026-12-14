"""Bookword - a simple single-user reading list.

Flask + SQLite, with book search from the Open Library Search API.

Pages: Home, Search, My Books, Edit Entry
"""
import json
import os
import re
import sqlite3
import urllib.error
import urllib.parse
import urllib.request

from flask import Flask, abort, flash, g, redirect, render_template, request, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "bookword.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = "bookword-dev-key"

# Open Library asks apps to identify themselves in the User-Agent header.
# Put your own email address here before you submit.
OPEN_LIBRARY_USER_AGENT = "Bookword/1.0 (CSC 235 sara khan project; contact: khans39@southernct.edu)"
OPEN_LIBRARY_SEARCH_URL = "https://openlibrary.org/search.json"
SEARCH_LIMIT = 10
NOTE_MAX = 200
WORK_ID_PATTERN = re.compile(r"^OL\d+W$")


# ---------------------------------------------------------------- database
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, args=(), one=False):
    rows = get_db().execute(sql, args).fetchall()
    return (rows[0] if rows else None) if one else rows


def get_statuses():
    return query("SELECT status_id, name FROM reading_statuses ORDER BY sort_order")


ENTRY_SELECT = """
    SELECT e.entry_id, e.note, e.saved_at, e.status_id,
           s.name AS status,
           b.book_id, b.ol_work_id, b.title, b.author, b.first_publish_year, b.cover_id
    FROM reading_list_entries e
    JOIN books b            ON b.book_id = e.book_id
    JOIN reading_statuses s ON s.status_id = e.status_id
"""


# ------------------------------------------------------ Open Library API
class SearchError(Exception):
    """Raised when the Open Library request fails."""


def search_open_library(title):
    """Search Open Library by title. Returns a list of simple dicts.

    Each result's Open Library work ID (e.g. "OL27482W") is what Bookword
    uses to recognize the same book later.
    """
    params = urllib.parse.urlencode({
        "title": title,
        "fields": "key,title,author_name,first_publish_year,cover_i",
        "limit": SEARCH_LIMIT,
    })
    req = urllib.request.Request(
        f"{OPEN_LIBRARY_SEARCH_URL}?{params}",
        headers={"User-Agent": OPEN_LIBRARY_USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.load(resp)
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as e:
        raise SearchError(str(e)) from e

    results = []
    for doc in data.get("docs", []):
        key = doc.get("key", "")            # "/works/OL27482W"
        work_id = key.rsplit("/", 1)[-1]
        if not WORK_ID_PATTERN.match(work_id) or not doc.get("title"):
            continue
        results.append({
            "ol_work_id": work_id,
            "title": doc["title"],
            "author": ", ".join(doc.get("author_name", [])[:2]) or "Unknown author",
            "first_publish_year": doc.get("first_publish_year"),
            "cover_id": doc.get("cover_i"),
        })
    return results


# ----------------------------------------------------------------- pages
@app.route("/")
def index():
    counts = {s["name"]: 0 for s in get_statuses()}
    for row in query(
        """SELECT s.name, COUNT(e.entry_id) AS n
           FROM reading_statuses s
           LEFT JOIN reading_list_entries e ON e.status_id = s.status_id
           GROUP BY s.status_id"""
    ):
        counts[row["name"]] = row["n"]
    recent = query(ENTRY_SELECT + " ORDER BY e.saved_at DESC, e.entry_id DESC LIMIT 3")
    return render_template("index.html", counts=counts, recent=recent)


@app.route("/search")
def search():
    q = request.args.get("q")
    results, error = None, None

    if q is not None:                       # the Search button was pressed
        q = q.strip()
        if not q:
            error = "Please type a book title to search."
        else:
            try:
                results = search_open_library(q)
            except SearchError:
                error = ("Sorry, Open Library could not be reached right now. "
                         "Please check your connection and try again in a moment.")

    saved_ids = {r["ol_work_id"]: r["entry_id"] for r in query(
        "SELECT b.ol_work_id, e.entry_id FROM books b "
        "JOIN reading_list_entries e ON e.book_id = b.book_id")}
    return render_template("search.html", q=q or "", results=results, error=error, saved_ids=saved_ids)


@app.route("/save", methods=["POST"])
def save_book():
    f = request.form
    work_id = f.get("ol_work_id", "").strip()
    title = f.get("title", "").strip()
    author = f.get("author", "").strip() or "Unknown author"
    year = f.get("first_publish_year", "").strip()
    cover = f.get("cover_id", "").strip()
    back_q = f.get("q", "")

    if not WORK_ID_PATTERN.match(work_id) or not title:
        flash("That book could not be saved because some of its information is missing.", "danger")
        return redirect(url_for("search", q=back_q))

    db = get_db()
    book = query("SELECT book_id FROM books WHERE ol_work_id = ?", (work_id,), one=True)
    if book is None:
        book_id = db.execute(
            "INSERT INTO books (ol_work_id, title, author, first_publish_year, cover_id) "
            "VALUES (?, ?, ?, ?, ?)",
            (work_id, title, author, int(year) if year.isdigit() else None,
             int(cover) if cover.isdigit() else None),
        ).lastrowid
    else:
        book_id = book["book_id"]

    # Duplicate check: the same Open Library ID can only be on the list once.
    existing = query("SELECT entry_id FROM reading_list_entries WHERE book_id = ?", (book_id,), one=True)
    if existing:
        flash(f"“{title}” is already on your list, so it wasn't added again.", "warning")
        return redirect(url_for("my_books", _anchor=f"entry-{existing['entry_id']}"))

    want_to_read = query("SELECT status_id FROM reading_statuses WHERE name = 'Want to Read'", one=True)
    entry_id = db.execute(
        "INSERT INTO reading_list_entries (book_id, status_id) VALUES (?, ?)",
        (book_id, want_to_read["status_id"]),
    ).lastrowid
    db.commit()
    flash(f"Saved “{title}” to My Books as Want to Read.", "success")
    return redirect(url_for("my_books", _anchor=f"entry-{entry_id}"))


@app.route("/my-books")
def my_books():
    entries = query(ENTRY_SELECT + " ORDER BY s.sort_order, e.saved_at DESC")
    return render_template("my_books.html", entries=entries, statuses=get_statuses())


@app.route("/entries/<int:entry_id>/edit", methods=["GET", "POST"])
def edit_entry(entry_id):
    entry = query(ENTRY_SELECT + " WHERE e.entry_id = ?", (entry_id,), one=True)
    if entry is None:
        abort(404)
    statuses = get_statuses()

    if request.method == "POST":
        note = request.form.get("note", "").strip()
        try:
            status_id = int(request.form.get("status_id", ""))
        except ValueError:
            status_id = None

        errors = []
        if status_id not in {s["status_id"] for s in statuses}:
            errors.append("Please choose a reading status.")
        if len(note) > NOTE_MAX:
            errors.append(f"Your note can be at most {NOTE_MAX} characters.")
        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("edit_entry.html", entry=entry, statuses=statuses,
                                   note=note, status_id=status_id, note_max=NOTE_MAX), 400

        db = get_db()
        db.execute("UPDATE reading_list_entries SET status_id = ?, note = ? WHERE entry_id = ?",
                   (status_id, note, entry_id))
        db.commit()
        flash(f"Updated “{entry['title']}”.", "success")
        return redirect(url_for("my_books", _anchor=f"entry-{entry_id}"))

    return render_template("edit_entry.html", entry=entry, statuses=statuses,
                           note=entry["note"], status_id=entry["status_id"], note_max=NOTE_MAX)


@app.route("/entries/<int:entry_id>/delete", methods=["POST"])
def delete_entry(entry_id):
    entry = query(ENTRY_SELECT + " WHERE e.entry_id = ?", (entry_id,), one=True)
    if entry is None:
        abort(404)
    db = get_db()
    db.execute("DELETE FROM reading_list_entries WHERE entry_id = ?", (entry_id,))
    db.commit()
    flash(f"Removed “{entry['title']}” from your list.", "info")
    return redirect(url_for("my_books"))


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        from init_db import init_db
        init_db()
    app.run(debug=True)
