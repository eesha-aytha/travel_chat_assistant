# Architecture: a travel assistant with persistent chat sessions

The traveller sees a normal travel-planning assistant. The assistant's job is not to talk about chat history. ADK provides the conversation runtime and the configured session service stores the application's conversation record.

## Component map

```text
Traveller
   |
   | trip-planning messages
   v
ADK Web (development chat interface)
   |
   v
ADK Web server / ADK runtime
   |
   +---- root_agent (agents/travel_assistant/agent.py)
   |       Role: help plan trips
   |
   +---- Runner / invocation lifecycle
   |       - identifies the selected conversation
   |       - loads the session needed for this turn
   |       - invokes the agent
   |       - records the resulting events
   |
   v
SessionService configured when ADK Web starts
   |
   v
SqliteSessionService
   |
   v
data/conversations.db
```

## The responsibilities are intentionally separate

| Component | Responsibility | Not its responsibility |
|---|---|---|
| `LlmAgent` / `root_agent` | Defines model, identity, travel-planning instructions and optional tools | Saving chat transcripts to disk |
| ADK Web | Provides the browser interface for development, session switching and event inspection | Production authentication or a custom application frontend |
| Runner / runtime | Executes each turn for the selected session and coordinates session-service operations | Defining travel policy or the SQLite schema |
| Session | Represents one conversation, including its identity and ordered events | Persisting itself to disk |
| SessionService | Abstracts operations such as create, get, list, delete and append events | Generating travel recommendations |
| `SqliteSessionService` | Persists ADK session data in a local SQLite database file | Rendering the browser interface |
| SQLite file | Stores the service-managed records beyond the Python process lifetime | Providing multi-user security or cloud hosting by itself |

## One traveller message, end to end

1. The traveller selects a conversation in ADK Web and sends a trip-planning message.
2. The ADK runtime has the application, user and selected session identity for that chat.
3. The runtime uses the configured session service to load the selected session.
4. The agent is invoked for the new turn; earlier conversation events can be made available to the model for continuity.
5. The agent responds as a travel planner.
6. ADK records the user and agent events through the session service.
7. `SqliteSessionService` persists the updated session data in `data/conversations.db`.
8. ADK Web displays the response and the updated chat.

## What makes one conversation distinct?

For teaching, describe the conversation key as the combination of `app_name`, `user_id` and `session_id`.

- `app_name` identifies the ADK application. In this project the folder is `travel_assistant`.
- `user_id` scopes the conversation to the selected user identity in the ADK development interface.
- `session_id` distinguishes one chat from another.

Continuing the same session uses the same identity and event record. Creating a new chat assigns a different session ID, so it starts with a separate history.

## Why does it survive a server restart?

The ADK Web process is temporary, but `data/conversations.db` is a file on disk. When ADK Web starts again with the same SQLite URI, it connects to the same database. Reopening the original session lets ADK load the saved record and continue the trip-planning conversation.

## The exact storage configuration

```bash
adk web --port 8000 --session_service_uri "sqlite:///./data/conversations.db" ./agents
```

The Python ADK CLI's service registry maps the `sqlite` URI scheme to `SqliteSessionService`. The CLI constructs that service and supplies it to its runtime. The agent module does not instantiate the service.

Do not confuse this with a separately constructed `DatabaseSessionService`, which uses an asynchronous database driver URL (for SQLite, `sqlite+aiosqlite:///...`). This project intentionally uses the CLI-native `SqliteSessionService` path because the app is launched with `adk web`.

## Storage inspection and backup

- `scripts/read_saved_conversation.py` uses ADK's session-service API to list sessions and read a chosen session's event history.
- `scripts/inspect_storage.py` opens the SQLite file read-only and reports tables and row counts without assuming ADK's internal schema.
- `scripts/backup_storage.py` uses SQLite's online backup API to produce a consistent copy.

Do not edit ADK-managed tables directly. The service owns their schema.

## Production distinction

A local SQLite file is useful for a self-contained learning example. A production chat product additionally needs authentication, authorization, data privacy and retention rules, deletion handling, secret management, monitoring, backup/restore procedures and a storage topology designed for its concurrency and availability requirements. Those concerns are outside this local demonstration.
