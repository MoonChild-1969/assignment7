# Assignment 7 — Side A Books
**Author:** Siyuan Liu

## Project overview
Side A Books is a music bookstore built with Python, Flask, SQLite and Jinja2.
It extends the Assignment 6 database into a website for browsing books,
searching the catalog and viewing individual book details.

The included catalog contains 13 books in four collections:

| Collection | Books |
| --- | ---: |
| Artists & Their Stories | 4 |
| The Practice Room | 3 |
| Inside the Music | 3 |
| Songs on the Stand | 3 |

## Setup and running
Python 3 and Flask are required. SQLite support is included with Python.

From the project directory, run:

```bash
python3 -m pip install -r requirements.txt
python3 app.py
```

In EdStem, use **Network** to open the running `0.0.0.0:8080` program.
For a local installation, open http://127.0.0.1:8080.
Keep the terminal running while using the website; press Ctrl+C to stop it.
The default port is 8080. If `PORT` is set, the app uses that port instead.

## Required functionality

| Page | Route | Behavior |
| --- | --- | --- |
| Home | `GET /` | Reads categories and their image filenames from SQLite. |
| Category | `GET /category?categoryId=1` | Queries books belonging to the selected category. |
| Search | `POST /search` | Searches book titles using a parameterized SQL `LIKE` query. |
| Book details | `GET /book?bookId=1` | Loads a book by ID and displays its title, author, ISBN, collection, price and Read Now status. |

Navigation connects the home page, collections, search results and book details.
Invalid category or book IDs return a 404 page with a link back to the home page.
Blank and unsuccessful searches display explanatory messages.

The application uses `get_db_connection()`, `sqlite3.Row` and foreign-key
enforcement. User-supplied query values are passed through SQL placeholders.

## Additional features

### Author search — continued from Assignment 6
Select **Author** beside the search box and enter an author's full name or a
keyword. Matching is case-insensitive. The selected search field and keyword
are retained when sorting the results.

### Book sorting
Category pages and search results offer four sort orders:

- Title: A–Z (default)
- Title: Z–A
- Price: Low to High
- Price: High to Low

Select an order and click **Apply sort**. Price ties are ordered by title and
book ID; title ties are ordered by book ID. The query uses a fixed list of
allowed sort expressions.

### Add Book
The **Add Book** page inserts a book into SQLite and redirects to its detail page.
It checks required text, ISBN-10/ISBN-13 format and uniqueness, a finite
non-negative price with at most two decimal places, an existing category,
and a supported image filename. ISBN spaces and hyphens are normalized.
ISBN validation checks format rather than verifying the ISBN check digit.

Invalid submissions display field-specific messages and preserve other entries.
A missing cover for a newly added book uses a placeholder until its image file
is added to `static/images/books/`.

## Design and images
The site uses an original record-inspired wordmark, music-focused introductory
copy, cream backgrounds, dark blue text, green controls, serif headings and
rounded image/book cards. Layouts adapt to smaller screens.

All 13 included books have cover images. The four collections have their own
category images. Image filenames in the database match the actual supplied
JPEG, GIF, WebP and AVIF files. Book covers preserve their aspect ratios, and
category images fill their cards with centered cropping.

## Files

| File or folder | Purpose |
| --- | --- |
| `app.py` | Flask routes, database access, search, sorting and form validation. |
| `bookstore.db` | Ready-to-use SQLite database. |
| `templates/` | Jinja2 page templates. |
| `static/` | CSS, book covers, category images and the missing-cover placeholder. |
| `requirements.txt` | Python dependencies. |
| `README.md` | Project description, setup and feature documentation. |
| `createTables.sql`, `insertRows.sql` | Optional scripts to rebuild the included database. |
| `CATALOG_SOURCES.md` | Book metadata sources and image filename information. |

The ready-to-use database is included, so rebuilding is not required to run the site.
To reset it to the supplied sample catalog, first back up any records you want
to keep, then run:

```bash
sqlite3 bookstore.db < createTables.sql
sqlite3 bookstore.db < insertRows.sql
```

Resetting removes the existing tables and their records.

## Quick checks

| Test | Expected result |
| --- | --- |
| Title search: `Born to Run` | One book |
| Title search: `Beatles` | Two books |
| Title search: `zzzz-no-such-book` | No-results message |
| Author search: `Joseph Alexander` | One book |
| Author search: `Barrett` | Two books |
| Apply sorting to author-search results | Same matching books in the selected order |
| Click a book cover or title | Correct detail page |
| Open `/book?bookId=999` | 404 page |
| Submit an invalid Add Book form | Validation messages; no inserted record |

## Scope
Read Now is stored and displayed as catalog information. The site does not
include checkout, user accounts or an online reading service.

## AI assistance
ChatGPT assisted with Flask/SQLite implementation, HTML/CSS revisions,
debugging, sample-catalog research, documentation and test development.
The project builds on the provided starter application and existing database.
