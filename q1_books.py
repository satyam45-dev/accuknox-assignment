"""Q1: fetch books from the Open Library API, store them in SQLite, display them."""
import argparse
import sqlite3
import sys

import requests

API_URL = "https://openlibrary.org/search.json"
DB_PATH = "books.db"


def fetch_books(query, limit):
    params = {"q": query, "fields": "title,author_name,first_publish_year", "limit": limit}
    try:
        resp = requests.get(API_URL, params=params, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as e:
        sys.exit(f"API request failed: {e}")

    books = []
    for doc in resp.json().get("docs", []):
        title = (doc.get("title") or "").strip()
        if not title:
            continue
        # Several authors come back as a list; keep all of them.
        author = ", ".join(doc.get("author_name", [])) or "Unknown"
        books.append((title, author, doc.get("first_publish_year")))
    return books


def save_books(conn, books):
    conn.execute(
        """CREATE TABLE IF NOT EXISTS books (
               id    INTEGER PRIMARY KEY,
               title TEXT NOT NULL,
               author TEXT NOT NULL,
               year  INTEGER,
               UNIQUE (title, author)
           )"""
    )
    before = conn.total_changes
    # UNIQUE + OR IGNORE makes re-runs idempotent without a SELECT-then-INSERT race.
    conn.executemany("INSERT OR IGNORE INTO books (title, author, year) VALUES (?, ?, ?)", books)
    conn.commit()
    return conn.total_changes - before


def show_books(conn):
    rows = conn.execute("SELECT title, author, year FROM books ORDER BY year IS NULL, year").fetchall()
    print(f"\n{'Title':<45} {'Author':<30} {'Year':>4}")
    print("-" * 81)
    for title, author, year in rows:
        print(f"{title[:44]:<45} {author[:29]:<30} {year if year else '-':>4}")
    print(f"\n{len(rows)} books in {DB_PATH}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("query", nargs="?", default="python programming")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()

    books = fetch_books(args.query, args.limit)
    with sqlite3.connect(DB_PATH) as conn:
        added = save_books(conn, books)
        print(f"Fetched {len(books)} books, {added} new.")
        show_books(conn)  # read back from the DB, not the API, to prove storage worked


if __name__ == "__main__":
    main()
