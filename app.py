from contextlib import closing
from decimal import Decimal, InvalidOperation
from flask import Flask, abort, render_template, request, redirect, url_for
from werkzeug.exceptions import HTTPException
import math
import os
import re
import sqlite3

app = Flask(__name__)
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bookstore.db")
SORT_OPTIONS = {
    "title_asc": ("Title: A-Z", "title COLLATE NOCASE ASC, bookId ASC"),
    "title_desc": ("Title: Z-A", "title COLLATE NOCASE DESC, bookId ASC"),
    "price_asc": ("Price: Low to High", "price ASC, title COLLATE NOCASE ASC, bookId ASC"),
    "price_desc": ("Price: High to Low", "price DESC, title COLLATE NOCASE ASC, bookId ASC"),
}
SEARCH_FIELDS = {"title": "title", "author": "author"}


def get_sort(value):
    return value if value in SORT_OPTIONS else "title_asc"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def get_categories(conn):
    return conn.execute("SELECT * FROM category ORDER BY categoryName").fetchall()


@app.template_global()
def image_url(filename):
    if not os.path.isfile(os.path.join(app.static_folder, filename)):
        filename = "images/misc/image-unavailable.svg"
    return url_for("static", filename=filename)


@app.route("/", methods=["GET"])
def home():
    with closing(get_db_connection()) as conn:
        categories = get_categories(conn)

    return render_template("index.html", categories=categories)


@app.route("/category", methods=["GET"])
def category():
    category_id = request.args.get("categoryId", type=int)
    sort_by = get_sort(request.args.get("sort"))
    order_by = SORT_OPTIONS[sort_by][1]

    with closing(get_db_connection()) as conn:
        categories = get_categories(conn)
        selected_category = conn.execute(
            "SELECT * FROM category WHERE categoryId = ?", (category_id,)
        ).fetchone()
        if selected_category is None:
            abort(404, description="The requested category was not found.")
        books = conn.execute(
            # ORDER BY comes exclusively from the fixed choices above.
            f"SELECT * FROM book WHERE categoryId = ? ORDER BY {order_by}", (category_id,)
        ).fetchall()

    return render_template(
        "category.html",
        categories=categories,
        selectedCategory=selected_category,
        books=books,
        searchTerm=None,
        sortBy=sort_by,
        sortOptions=SORT_OPTIONS
    )


@app.route("/search", methods=["POST"])
def search():
    term = request.form.get("search", "").strip()
    search_by = request.form.get("searchBy", "title")
    if search_by not in SEARCH_FIELDS:
        search_by = "title"
    search_column = SEARCH_FIELDS[search_by]
    sort_by = get_sort(request.form.get("sort"))
    order_by = SORT_OPTIONS[sort_by][1]

    with closing(get_db_connection()) as conn:
        categories = get_categories(conn)
        books = []
        if term:
            # Treat user-entered LIKE wildcards as ordinary title characters.
            escaped_term = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            books = conn.execute(f"""
                SELECT * FROM book
                WHERE lower({search_column}) LIKE lower(?) ESCAPE '\\'
                ORDER BY {order_by}
            """, (f"%{escaped_term}%",)).fetchall()

    return render_template(
        "category.html",
        categories=categories,
        selectedCategory=None,
        books=books,
        searchTerm=term,
        searchBy=search_by,
        sortBy=sort_by,
        sortOptions=SORT_OPTIONS
    )

@app.route("/book", methods=["GET"])
def book_detail():
    book_id = request.args.get("bookId", type=int)
    sort_by = get_sort(request.args.get("sort"))

    with closing(get_db_connection()) as conn:
        categories = get_categories(conn)
        book = conn.execute("""
            SELECT book.*, category.categoryName
            FROM book
            JOIN category ON book.categoryId = category.categoryId
            WHERE book.bookId = ?
        """, (book_id,)).fetchone()
        if book is None:
            abort(404, description="The requested book was not found.")

    return render_template(
        "book_detail.html",
        book=book,
        categories=categories,
        sortBy=sort_by
    )

@app.route("/add-book", methods=["GET", "POST"])
def add_book():
    fields = ("title", "author", "isbn", "price", "image", "categoryId")
    values = {field: request.form.get(field, "").strip() for field in fields}
    errors = {}

    with closing(get_db_connection()) as conn:
        categories = get_categories(conn)
        if request.method == "POST":
            if not values["title"]:
                errors["title"] = "Enter a book title."
            if not values["author"]:
                errors["author"] = "Enter an author."

            isbn = re.sub(r"[\s-]", "", values["isbn"]).upper()
            if not re.fullmatch(r"(?:[0-9]{13}|[0-9]{9}[0-9X])", isbn):
                errors["isbn"] = "Enter an ISBN-10 or ISBN-13; spaces and hyphens are allowed."
            elif conn.execute("SELECT 1 FROM book WHERE isbn = ?", (isbn,)).fetchone():
                errors["isbn"] = "A book with this ISBN already exists."

            try:
                amount = Decimal(values["price"])
                price = float(amount)
                if (not amount.is_finite() or not math.isfinite(price)
                        or amount < 0 or amount != amount.quantize(Decimal("0.01"))):
                    raise ValueError
            except (InvalidOperation, ValueError, OverflowError):
                errors["price"] = "Enter a finite, non-negative price with at most two decimal places."

            category_id = request.form.get("categoryId", type=int)
            if category_id not in {cat["categoryId"] for cat in categories}:
                errors["categoryId"] = "Choose an existing category."

            image = values["image"]
            if not image:
                errors["image"] = "Enter an image filename."
            elif (os.path.basename(image) != image or "\\" in image
                    or os.path.splitext(image)[1].lower() not in {".jpg", ".jpeg", ".png", ".gif", ".webp"}):
                errors["image"] = "Enter a JPG, PNG, GIF or WebP filename without a folder path."

            if not errors:
                try:
                    with conn:
                        cursor = conn.execute("""
                            INSERT INTO book (categoryId, title, author, isbn, price, image, readNow)
                            VALUES (?, ?, ?, ?, ?, ?, 0)
                        """, (category_id, values["title"], values["author"], isbn, price, image))
                        new_book_id = cursor.lastrowid
                except sqlite3.IntegrityError:
                    errors["isbn"] = "This book could not be saved. Its ISBN may already be in use."
                else:
                    return redirect(url_for("book_detail", bookId=new_book_id))

    return render_template(
        "add_book.html", categories=categories, values=values, errors=errors
    ), 400 if errors else 200


@app.errorhandler(Exception)
def handle_error(e):
    if isinstance(e, HTTPException):
        status = e.code
        message = e.description
    else:
        app.logger.exception("An unexpected bookstore error occurred")
        status = 500
        message = "We could not load this page. Please try again later."
    try:
        with closing(get_db_connection()) as conn:
            categories = get_categories(conn)
    except sqlite3.Error:
        categories = []
    return render_template("error.html", error=message, status=status, categories=categories), status


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=True)
