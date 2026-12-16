"""List saved Travel Assistant sessions and print one selected conversation.

This uses ADK's own SQLite session-service API rather than querying ADK's
internal database tables directly. Run it after stopping ADK Web so the
inspection is easy to follow during the demonstration.
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from google.adk.sessions.sqlite_session_service import SqliteSessionService


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = PROJECT_ROOT / "data" / "conversations.db"
DEFAULT_APP_NAME = "travel_assistant"


def extract_text(event: object) -> str:
    """Return readable text parts from an ADK event, when present."""
    content = getattr(event, "content", None)
    parts = getattr(content, "parts", None) or []
    text_parts = [
        part.text
        for part in parts
        if getattr(part, "text", None)
    ]
    return "\n".join(text_parts)


async def inspect(args: argparse.Namespace) -> int:
    if not args.db.exists():
        print(f"Database not found: {args.db}")
        print("Start ADK Web and send a message first.")
        return 1

    # This is the same ADK service implementation selected by the `sqlite://`
    # URI in the ADK Web command. We are opening it to read, not to create a
    # second store or a parallel transcript implementation.
    session_service = SqliteSessionService(db_path=str(args.db))

    # list_sessions returns session summaries. It does not load the full event
    # history; get_session below retrieves the full conversation when selected.
    listed = await session_service.list_sessions(app_name=args.app_name)
    sessions = list(getattr(listed, "sessions", []) or [])

    if not sessions:
        print(f"No sessions found for app: {args.app_name}")
        return 0

    print(f"Saved conversations for app '{args.app_name}':")
    for session in sessions:
        print(
            f"- session_id={session.id} | user_id={session.user_id} "
            f"| updated={session.last_update_time}"
        )

    if not args.session_id:
        print("\nPass --session-id and --user-id to print one event history.")
        return 0

    chosen = await session_service.get_session(
        app_name=args.app_name,
        user_id=args.user_id,
        session_id=args.session_id,
    )
    if chosen is None:
        print("That session was not found for the supplied app/user/session IDs.")
        return 2

    print(f"\nConversation: {chosen.id}")
    for event in chosen.events:
        author = getattr(event, "author", "unknown")
        message = extract_text(event)
        if message:
            print(f"\n[{author}]\n{message}")

    print("\nThis is the event history stored for the selected ADK session.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--app-name", default=DEFAULT_APP_NAME)
    parser.add_argument("--user-id", help="Required together with --session-id")
    parser.add_argument("--session-id")
    args = parser.parse_args()

    if bool(args.user_id) != bool(args.session_id):
        parser.error("Provide both --user-id and --session-id, or neither.")

    return asyncio.run(inspect(args))


if __name__ == "__main__":
    raise SystemExit(main())
