"""Import a UTF-8 CSV into SQLite, treating email as the user key."""
import csv
import sqlite3
import sys
from contextlib import closing

UPSERT = """
    INSERT INTO users(name, email) VALUES (?, ?)
    ON CONFLICT(email) DO UPDATE SET name=excluded.name
"""


def read_users(stream):
    reader = csv.DictReader(stream, strict=True)
    if sorted(reader.fieldnames or []) != ["email", "name"]:
        raise ValueError("Expected the columns name and email")
    for row in reader:
        name = (row.get("name") or "").strip()
        email = (row.get("email") or "").strip().lower()
        local, _, domain = email.partition("@")
        if (None in row or not name or not local or not domain
                or "@" in domain or any(c.isspace() for c in email)):
            raise ValueError(f"Invalid user on CSV line {reader.line_num}")
        yield name, email


def import_users(source, path="users.db"):
    with open(source, encoding="utf-8-sig", newline="") as stream:
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY, name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE)""")
            cursor = db.executemany(UPSERT, read_users(stream))
            total = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            return cursor.rowcount, total


if __name__ == "__main__":
    source = sys.argv[1] if len(sys.argv) > 1 else "sample/users.csv"
    processed, total = import_users(source)
    print(f"{processed} rows processed, {total} users in the database")
