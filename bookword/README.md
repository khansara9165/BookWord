# Bookword: A Simple Reading List

**CSC 235: Web & Database Development, Final Project (Sara Khan)**

Bookword is a single-user reading list. You search for a book by title using the Open Library Search API and save it to **My Books** as *Want to Read*. Later you can change its status to *Reading* or *Finished* and add a short personal note. Everything is stored in SQLite, so your list is still there when you come back.

## Setup

Requires **Python 3.9+** and an internet connection (for Open Library and the Bootstrap CDN).

```bash
cd bookword

# optional: virtual environment
python -m venv venv
# Windows:      venv\Scripts\activate
# macOS/Linux:  source venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in a browser.

`bookword.db` is included and already seeded with one book (*The Hobbit*, status *Reading*, note "Started this weekend."). To reset the database to that seed data:

```bash
python init_db.py
```

If `bookword.db` is missing, `app.py` creates it automatically on first run.

## Design

The theme is a soft "blossom library": cream paper, burgundy and blush pink, serif headings (Cormorant Garamond) and rounded body text (Nunito, both from Google Fonts).

- **SK monogram** (top-left of the navbar and the browser-tab icon): an inline SVG with a blurred heart, a small bow and twinkling sparkles. It's in `templates/base.html` and `static/img/monogram.svg`.
- **Home hero:** a night-time library with an arched window full of cherry blossoms, drawn entirely in CSS (no image files).
- **Falling petals** (`static/js/petals.js`): created with JavaScript, with an on/off switch in the footer that's remembered with `localStorage`. Petals are switched off automatically for users who prefer reduced motion.
- Glowing heart icons on the stat cards, book-style cover placeholders and a status badge color for each status.

## Pages

| Page | Route | What it does |
|---|---|---|
| Home | `/` | Counts for each status, recently saved books, quick search box |
| Search | `/search?q=...` | Searches Open Library by title and shows title, author, year, cover and Open Library ID, with a **Save Book** button |
| My Books | `/my-books` | Every saved book with its status and note, a JavaScript status filter, plus **Edit** and **Remove** on each row |
| Edit Entry | `/entries/<id>/edit` | Form to change the reading status and personal note |

A Bootstrap navbar links Home, Search and My Books. Edit Entry opens from the **Edit** button on each saved book (and from "On your list" in search results).

## Database design (3 related tables)

```
books  1 ──── 1  reading_list_entries  * ──── 1  reading_statuses
```

| Table | Primary key | Foreign keys | Purpose |
|---|---|---|---|
| `books` | `book_id` | none | Open Library metadata: `ol_work_id` (UNIQUE), title, author, first publish year, cover id |
| `reading_statuses` | `status_id` | none | The three choices: Want to Read, Reading, Finished |
| `reading_list_entries` | `entry_id` | `book_id` → books, `status_id` → reading_statuses | Links a book to a status and stores the personal note and saved date |

Foreign keys are enforced (`PRAGMA foreign_keys = ON`). Removing an entry deletes only the reading-list entry. The book's metadata stays in `books`, so saving it again later reuses the same row.

### Recognizing the same book: duplicate saves

The app uses the Open Library **work ID** (for example `OL27482W` from `/works/OL27482W`) to identify a book.

- `books.ol_work_id` is `UNIQUE`, so each Open Library book is stored only once.
- `reading_list_entries.book_id` is `UNIQUE`, so a book can be on the list only once.
- If you try to save a book that's already on your list, nothing is added. You go to My Books with a message saying *"…is already on your list, so it wasn't added again,"* and that book is highlighted.
- Search results that are already saved show an **On your list** button (linking to Edit Entry) instead of **Save Book**.

## External Web API: Open Library Search

- Docs: https://openlibrary.org/dev/docs/api/search
- Request: `GET https://openlibrary.org/search.json?title=<title>&fields=key,title,author_name,first_publish_year,cover_i&limit=10`
- Requests come from the Flask server (`search_open_library()` in `app.py`). The search runs only when the user presses **Search**, and the button is disabled while waiting, so double clicks don't send extra requests.
- Requests send a `User-Agent` that identifies the app, as Open Library asks. **Put your own contact email in `OPEN_LIBRARY_USER_AGENT` at the top of `app.py`.**
- Cover images come from the Open Library Covers API (`covers.openlibrary.org`).

Error handling:

| Situation | What the user sees |
|---|---|
| Empty search | "Please type a book title to search." |
| No matches | "No books matched '…'. Please try another title." |
| API down / no internet / timeout | "Sorry, Open Library could not be reached right now…" (the page still works) |

## JavaScript

- **Status filter** (`static/js/my_books.js`): All / Want to Read / Reading / Finished buttons with live counts. Links from the Home page cards open My Books already filtered.
- A just-saved or just-edited book is highlighted and scrolled into view.
- A confirmation appears before removing a book.
- A loading spinner shows on Search, and the button is disabled to prevent repeat requests (`static/js/search.js`).
- A live character counter tracks the note on Edit Entry.
- **Falling petals** with an on/off switch in the footer, remembered with `localStorage` (`static/js/petals.js`).

## Project structure

```
bookword/
├── app.py              Flask routes, database helpers, Open Library search
├── init_db.py          Builds bookword.db from schema.sql and adds the seed data
├── schema.sql          The three tables with PKs, FKs and UNIQUE constraints
├── bookword.db         SQLite database (seeded)
├── requirements.txt
├── static/
│   ├── css/style.css
│   ├── img/monogram.svg   SK monogram (favicon)
│   └── js/my_books.js, search.js, petals.js
└── templates/
    ├── base.html       Layout + Bootstrap navbar
    ├── macros.html     Cover image and status badge macros
    ├── index.html      Home
    ├── search.html     Search
    ├── my_books.html   My Books
    ├── edit_entry.html Edit Entry
    └── 404.html
```

## Requirements checklist

| Requirement | Where |
|---|---|
| Python + Flask | `app.py` |
| SQLite, 3 related tables, PKs and FKs | `schema.sql`, `bookword.db` |
| HTML5, CSS, Bootstrap | `templates/`, `static/css/style.css`, Bootstrap 5.3 CDN |
| Jinja templates | inheritance (`extends`/`block`), macros, loops, conditionals, filters |
| JavaScript | status filter, falling petals + toggle, highlight, delete confirmation, search spinner, note counter |
| External Web API | Open Library Search API (+ Covers) |
| 4+ pages with navigation | Home, Search, My Books, Edit Entry + navbar |
| Form → database | Save Book (search results) and the Edit Entry form |
| Dynamic page from the database | Home and My Books |
