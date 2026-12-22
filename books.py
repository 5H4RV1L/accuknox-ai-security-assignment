"""Fetch a page of Open Library works and print the saved records."""
import json
import sqlite3
import sys
from contextlib import closing
from urllib.request import Request, urlopen

BOOKS_URL = ("https://openlibrary.org/search.json?author=Jane+Austen"
             "&fields=key,title,author_name,first_publish_year&limit=5")
UPSERT = """
    INSERT INTO books(work_id, title, author, year) VALUES (?, ?, ?, ?)
    ON CONFLICT(work_id) DO UPDATE SET title=excluded.title,
        author=excluded.author, year=excluded.year
    RETURNING title, author, year
"""


def fetch_books(url):
    request = Request(url, headers={"User-Agent": "BookShelfDemo/1.0"})
    with urlopen(request, timeout=10) as response:
        docs = json.load(response)["docs"]
    if not isinstance(docs, list):
        raise ValueError("Expected a list of books")
    rows = []
    for book in docs:
        if not isinstance(book, dict):
            raise ValueError("Expected a book object")
        key, title = book.get("key"), book.get("title")
        authors = book.get("author_name", [])
        year = book.get("first_publish_year")
        if not all(isinstance(s, str) and s.strip() for s in (key, title)):
            raise ValueError("Each work needs a key and title")
        if not isinstance(authors, list) or not all(
                isinstance(a, str) and a.strip() for a in authors):
            raise ValueError("Expected a list of author names")
        if year is not None and type(year) is not int:
            raise ValueError("Expected an integer year or null")
        rows.append((key.strip(), title.strip(), ", ".join(authors), year))
    return rows


def store_books(rows, path="books.db"):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS books(
            work_id TEXT PRIMARY KEY NOT NULL, title TEXT NOT NULL,
            author TEXT NOT NULL, year INTEGER)""")
        return [db.execute(UPSERT, row).fetchone() for row in rows]


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else BOOKS_URL
    saved = store_books(fetch_books(url))
    print(f"{len(saved)} works processed")
    for title, author, year in saved:
        print(title, author or "Unknown", year if year is not None else "n.d.",
              sep=" | ")
