"""Fetch books from a JSON REST API, store them in SQLite, and display them."""

from __future__ import annotations

import argparse
import json
import sqlite3
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote_plus
from urllib.request import Request, urlopen


DEFAULT_API_URL = "https://openlibrary.org/search.json?q={query}&limit={limit}"


def fetch_json(url: str) -> Any:
    request = Request(url, headers={"User-Agent": "ProblemStatement1/1.0"})
    with urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def normalize_books(payload: Any) -> list[dict[str, Any]]:
    """Accept either a list of books or the Open Library search response."""
    if isinstance(payload, dict):
        books = payload.get("books", payload.get("docs", payload.get("data")))
    else:
        books = payload
    if not isinstance(books, list):
        raise ValueError("API response must contain a list (or a 'books', 'docs', or 'data' list).")

    normalized = []
    for book in books:
        if not isinstance(book, dict):
            continue
        title = book.get("title") or book.get("name")
        if not title:
            continue
        authors = book.get("author_name", book.get("authors", book.get("author", [])))
        if isinstance(authors, list):
            author = ", ".join(str(item) for item in authors)
        else:
            author = str(authors or "Unknown")
        year = book.get("first_publish_year", book.get("publication_year", book.get("year")))
        try:
            year = int(year) if year is not None else None
        except (TypeError, ValueError):
            year = None
        normalized.append({"title": str(title), "author": author, "publication_year": year})
    return normalized


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", default="science fiction", help="Book search query (default: science fiction)")
    parser.add_argument("--limit", type=int, default=10, help="Maximum number of books to request")
    parser.add_argument("--db", default="books.db", help="SQLite database path")
    parser.add_argument("--api-url", help="Optional API URL; use {query} and {limit} placeholders")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be at least 1")

    url = args.api_url or DEFAULT_API_URL
    url = url.format(query=quote_plus(args.query), limit=args.limit)
    try:
        books = normalize_books(fetch_json(url))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
        parser.error(f"Could not retrieve books: {exc}")

    with sqlite3.connect(args.db) as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            publication_year INTEGER
        )""")
        connection.executemany(
            "INSERT INTO books (title, author, publication_year) VALUES (?, ?, ?)",
            [(book["title"], book["author"], book["publication_year"]) for book in books],
        )
        rows = connection.execute(
            "SELECT title, author, publication_year FROM books ORDER BY id DESC LIMIT ?", (len(books),)
        ).fetchall()

    if not rows:
        print("The API returned no books.")
    else:
        print(f"Saved {len(rows)} book(s) to {args.db}:")
        for title, author, year in rows:
            print(f"- {title} — {author} ({year if year is not None else 'year unknown'})")


if __name__ == "__main__":
    main()
