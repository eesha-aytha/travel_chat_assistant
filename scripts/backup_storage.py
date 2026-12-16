"""Create a consistent SQLite backup of the saved ADK conversations."""

from __future__ import annotations

import argparse
import sqlite3
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = PROJECT_ROOT / "data" / "conversations.db"
DEFAULT_BACKUP_DIR = PROJECT_ROOT / "backups"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--backup-dir", type=Path, default=DEFAULT_BACKUP_DIR)
    args = parser.parse_args()

    if not args.db.exists():
        parser.error(f"Conversation database does not exist: {args.db}")

    args.backup_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_path = args.backup_dir / f"conversations-{timestamp}.db"

    # SQLite's backup API produces a consistent copy, including when the
    # database is using a write-ahead log. A plain file copy may not.
    with sqlite3.connect(args.db) as source:
        with sqlite3.connect(backup_path) as destination:
            source.backup(destination)

    print(f"Backup created: {backup_path}")
    print("Keep backups private: they contain the saved conversation history.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
