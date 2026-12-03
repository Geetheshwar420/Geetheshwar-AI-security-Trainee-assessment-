"""Import name and email columns from a CSV file into SQLite."""

from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="CSV file with name and email headers")
    parser.add_argument("--db", default="users.db", help="SQLite database path")
    args = parser.parse_args()

    if not args.csv_file.is_file():
        parser.error(f"CSV file not found: {args.csv_file}")

    with args.csv_file.open("r", newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or not {"name", "email"}.issubset(set(reader.fieldnames)):
            parser.error("CSV must include 'name' and 'email' column headers.")
        users = [
            (row.get("name", "").strip(), row.get("email", "").strip())
            for row in reader
            if row.get("name", "").strip() and row.get("email", "").strip()
        ]

    with sqlite3.connect(args.db) as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )""")
        before = connection.total_changes
        connection.executemany(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", users
        )
        inserted = connection.total_changes - before
        count = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]

    print(f"Imported {inserted} new user(s) from {args.csv_file} into {args.db}.")
    print(f"Database now contains {count} user(s). Duplicate emails were skipped.")


if __name__ == "__main__":
    main()
