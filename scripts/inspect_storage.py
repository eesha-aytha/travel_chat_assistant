"""Inspect the ADK SQLite database without modifying it.

ADK owns the database schema. This helper deliberately reports table names,
columns and row counts instead of hard-coding ADK's internal table layout,
which can change between ADK versions.
"""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = PROJECT_ROOT / "data" / "conversations.db"


def quote_identifier(identifier: str) -> str:
    """Safely quote a SQLite identifier obtained from sqlite_master."""
    return '"' + identifier.replace('"', '""') + '"'


def inspect_database(db_path: Path) -> int:
    if not db_path.exists():
        print(f"No database found at: {db_path}")
        print("Start ADK Web, send at least one message, then run this script again.")
        return 1

    # Open read-only: this inspection tool must never alter conversation data.
    uri = db_path.resolve().as_uri() + "?mode=ro"
    try:
        connection = sqlite3.connect(uri, uri=True)
    except sqlite3.Error as exc:
        print(f"Could not open database: {exc}")
        return 2

    with connection:
        print(f"Database: {db_path}")
        print(f"Size: {db_path.stat().st_size:,} bytes")
        tables = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name"
        ).fetchall()

        if not tables:
            print("No ADK tables found yet. Send a message in ADK Web first.")
            return 0

        print("\nADK-managed tables:")
        for (table_name,) in tables:
            quoted = quote_identifier(table_name)
            columns = connection.execute(f"PRAGMA table_info({quoted})").fetchall()
            row_count = connection.execute(
                f"SELECT COUNT(*) FROM {quoted}"
            ).fetchone()[0]
            column_names = ", ".join(column[1] for column in columns)
            print(f"\n- {table_name}: {row_count} rows")
            print(f"  Columns: {column_names}")

    connection.close()
    print(
        "\nThe database is managed by ADK. Use ADK Web's session/event views "
        "to read conversations; do not edit these tables directly."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB,
        help=f"SQLite file to inspect (default: {DEFAULT_DB})",
    )
    args = parser.parse_args()
    return inspect_database(args.db)


if __name__ == "__main__":
    raise SystemExit(main())
