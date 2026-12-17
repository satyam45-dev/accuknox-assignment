"""Q3: read users from a CSV file and insert them into SQLite."""
import argparse
import csv
import re
import sqlite3
import sys

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")  # shape check only, not deliverability


def read_users(path):
    valid, rejected = [], []
    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not {"name", "email"} <= set(reader.fieldnames or []):
                sys.exit(f"{path} must have 'name' and 'email' columns")
            for line_no, row in enumerate(reader, start=2):
                name = (row.get("name") or "").strip()
                email = (row.get("email") or "").strip().lower()
                if not name or not EMAIL_RE.match(email):
                    rejected.append((line_no, row))
                    continue
                valid.append((name, email))
    except FileNotFoundError:
        sys.exit(f"File not found: {path}")
    return valid, rejected


def save_users(conn, users):
    conn.execute(
        """CREATE TABLE IF NOT EXISTS users (
               id    INTEGER PRIMARY KEY,
               name  TEXT NOT NULL,
               email TEXT NOT NULL UNIQUE
           )"""
    )
    before = conn.total_changes
    # Email is the identity: a repeated email is skipped, not duplicated or overwritten.
    conn.executemany("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", users)
    conn.commit()
    return conn.total_changes - before


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path", nargs="?", default="data/users.csv")
    parser.add_argument("--db", default="users.db")
    args = parser.parse_args()

    users, rejected = read_users(args.csv_path)
    with sqlite3.connect(args.db) as conn:
        inserted = save_users(conn, users)
        total = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]

    print(f"valid rows: {len(users)}, inserted: {inserted}, duplicates skipped: {len(users) - inserted}")
    for line_no, row in rejected:
        print(f"  rejected line {line_no}: {dict(row)}")
    print(f"users table now has {total} rows")


if __name__ == "__main__":
    main()
