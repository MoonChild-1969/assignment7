# Assignment 7 — Side A Books (Steps 1–4)

## Visual design

Side A Books is a music bookstore with a record-inspired wordmark, a cream
background, dark blue text, forest green controls, serif headings and rounded
book cards. The homepage introduces the collection in original copy and
displays the four SQLite categories as linked image tiles.

Category/search pages, book details, the Add Book form, validation messages
and error pages share the same design. Layouts adapt at 1150px, 800px and 520px
for smaller screens. Covers preserve their full aspect ratio. Navigation and
forms include keyboard focus styles, a skip link and accessible labels.

To customize the appearance, edit `static/css/main.css`; its `:root` block
contains the main colour variables. Shared branding/navigation is in
`templates/base.html`, and homepage copy is in `templates/index.html`.

## Run

Keep `app.py`, `bookstore.db`, `templates/`, and `static/` together.
Install dependencies and start the application:

```bash
python3 -m pip install -r requirements.txt
python3 app.py
```

Open http://127.0.0.1:8080 in your browser. Stop the server with Ctrl+C.
If port 8080 is occupied, run `PORT=8081 python3 app.py` and use port 8081.

## Completed pages

- Home: displays all four categories from SQLite.
- Category: uses `categoryId` to query the books in the selected category.
- Search: submits a POST request and uses a parameterized SQL `LIKE` query
  to search titles, ignoring letter case. An empty search asks for a keyword.
- Book detail: uses `bookId` to load a book, its author, ISBN, category,
  price, and Read Now availability from SQLite.
- Navigation: home, category, search result, and book detail links work
  together. Invalid category or book IDs show a 404 page with a home link.

The existing Add Book page is also included. Cart, login, and online reading
are not implemented; the page displays Read Now availability as catalog data.

## Required additional feature: book sorting

Category pages and search results offer four SQL-based sort choices:

- Title: A–Z (default)
- Title: Z–A
- Price: Low to High
- Price: High to Low

Choose an option and click **Apply sort**. Category sorting preserves the
selected category; search sorting submits a POST request that retains the
search keyword. Book detail links retain the sort choice when returning to
the category. Equal prices are ordered by title and then book ID; equal
titles are ordered by book ID, keeping the results consistent.

The SQL ordering comes from a fixed list of allowed choices. Unknown sort
values fall back to Title: A–Z.

## Add Book validation

The server checks all fields before inserting a book:

- Title and author must contain non-whitespace text.
- ISBN must have ISBN-10 or ISBN-13 format. Spaces and hyphens are removed,
  and a final ISBN-10 X is normalized to uppercase. Duplicate ISBNs are rejected.
  This is a format check, not an ISBN check-digit verification.
- Price must be finite, non-negative and expressible to two decimal places.
  A zero price is accepted.
- Category must exist in the database.
- Image must be a JPG, PNG, GIF or WebP filename without a directory path.

Invalid submissions show field-specific messages on the form and preserve
the other entries. They do not insert a record. A successful submission
redirects to the new book's detail page, so refreshing does not repeat the insert.

## Search examples

- `Clapton`: one result.
- `Beatles`: two results.
- `zzzz-no-such-book`: no results, with a helpful message.

## Data and images

The database was restored from the Assignment 6 SQL scripts and contains
four categories and thirteen books. The original eight-book database was
backed up separately in the working project.

All thirteen original books have supplied cover files. Newly added books
whose cover files are missing use a clearly labeled placeholder until an image
is placed in `static/images/books/` using the filename stored in the database.

## Validation performed

Flask test-client checks cover all four sort choices, category and search
state, stable ordering, invalid sort values, form validation, successful
inserts, duplicate ISBNs, all thirteen cover images, and existing page routes.
Mutation checks run against a temporary database copy; the real catalog
remains at four categories and thirteen books.

The visual update passed template-rendering and functional regression checks
for every page, every sort option, search and Add Book, plus linked routes and
static resources. Responsive breakpoints and semantic markup were checked
in source. Browser screenshot inspection was unavailable because local HTML
previews were blocked by the browser URL policy; inspect the running site in
EdStem or a local browser before submission.
