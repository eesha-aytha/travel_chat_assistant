# Travel Assistant

A practical conversational travel planner built with Google's Agent Development Kit (ADK). It helps a traveller shape a trip through an ordinary back-and-forth conversation. ADK Web provides the browser chat interface, while ADK's SQLite-backed session service stores each conversation locally.

There is **no custom chat UI** and no hand-built transcript database. The assistant's job is travel planning. Conversation storage is an application capability provided by ADK underneath that normal interaction.

The sample conversation below is an illustrative trip between two fictional cities: Lakeview and the coastal Harbor City. The budget uses generic planning credits rather than a real currency. Its location, dates, budget and interests are example inputs only; they are not assumptions about the learner or instructor.

## What is included

- `agents/travel_assistant/agent.py` — the Travel Assistant's role, model and travel-planning instructions.
- `data/conversations.db` — created when ADK first writes conversation data.
- `scripts/read_saved_conversation.py` — list saved sessions and read one selected event history through ADK's session-service API.
- `scripts/inspect_storage.py` — inspect the ADK-managed SQLite file in read-only mode.
- `scripts/backup_storage.py` — create a consistent SQLite backup.
- `TASK.md` — a travel-planning conversation exercise plus persistence checks.
- `docs/architecture.md` — explains the separation between the travel agent and the persistence service.

## 1. Install the project dependency

From this project folder:

```bash
python -m pip install -r requirements.txt
```

The package requirement is `google-adk>=1.22.0`. The ADK CLI and the Python agent use the same installed package.

## 2. Add your API key

In the file manager, open `agents/travel_assistant/`.

1. Make a copy of `.env.example` in the same folder.
2. Rename the copy to `.env`.
3. Open `.env` and replace the placeholder with your Google AI Studio API key:

```dotenv
GOOGLE_API_KEY=your_real_api_key
```

Keep this file private. The project `.gitignore` excludes `.env` files.

## 3. Start ADK Web from the terminal

Make sure the terminal is open in the `travel_chat_assistant` project folder (the folder containing `README.md`, `requirements.txt`, `agents/` and `data/`). Run this **single command**:

```bash
adk web --port 8000 --session_service_uri "sqlite:///./data/conversations.db" ./agents
```

This command is the same in Windows PowerShell, Windows Command Prompt, macOS Terminal and Linux terminals. Leave the terminal running while you use the chat.

Open `http://localhost:8000`, select **`travel_assistant`**, and start a conversation.

The `sqlite:///` URI tells the Python ADK CLI to use its SQLite session service. The relative path points to `data/conversations.db` beneath the project root. Run the command from the project root so the database is created in the expected `data/` folder.

## 4. Talk to the Travel Assistant

Use a natural trip-planning conversation. Send these messages in one chat, allowing the assistant to respond after each one.

**Message 1**

> Help us plan a three-day trip from Lakeview to the fictional coastal city of Harbor City for two adults. Our overall budget is 1,400 planning credits. We enjoy architecture, museums, local food and waterfront walks. We prefer a relaxed pace and a quiet hotel in a central area.

**Message 2**

> We plan to arrive on 12 June 2027 and leave on 14 June 2027. Please suggest a day-by-day structure without assuming specific flight or train times.

**Message 3**

> One change: increase our overall budget to 1,650 planning credits. Keep the relaxed pace and quiet central hotel preference. Include one design-focused museum and a waterfront walk, but please don't book anything.

**Message 4**

> Please bring the plan together. Include the main sights, food experiences and practical points we should verify before travelling.

**Message 5**

> Give me a concise summary of the trip details and preferences we have settled on.

The assistant should behave like a normal travel planner: ask useful questions, make suggestions and incorporate the revised budget. Its wording can vary. Assess whether it keeps the trip details coherent, not whether it reproduces a scripted answer exactly.

**Accuracy boundary:** this project has no live search, transport or booking tools. The assistant must not make up current transport times, hotel availability, prices or opening hours. Treat itinerary details as planning suggestions and verify live facts before travel.

## 5. Prove that the conversation is persisted

Keep the original ADK Web chat open after the multi-turn exchange.

1. Stop the ADK Web process with `Ctrl+C` in the terminal.
2. From the same project folder, run the exact same ADK Web command from Section 3 again.
3. In ADK Web, reopen the **same Travel Assistant session** rather than creating a new one.
4. Ask: `Can you remind me of our revised budget and the kind of hotel we wanted to consider?`
5. Confirm that the assistant can continue from the earlier trip-planning details.

The expected evidence is that the same saved conversation can be reopened and its earlier events are still available after the server process has restarted.

## 6. Prove that a new conversation is separate

Create a new chat/session in ADK Web and ask:

> Can you continue the Harbor City trip we discussed and remind me of our budget?

The new conversation should not assume the first chat's details. It should ask you to provide the destination, dates or budget needed to help. This is the expected separation between two session IDs—not a failure of the Travel Assistant.

## 7. Inspect the saved conversations

After at least one message has been sent, run this command from the project folder:

```bash
python scripts/inspect_storage.py
```

This opens the database read-only and displays ADK-managed table names, columns and row counts. It deliberately avoids hard-coding ADK's database schema, which can change between versions. Use ADK Web's event view or the service helper below to inspect message text.

List saved sessions:

```bash
python scripts/read_saved_conversation.py
```

Then select a session using the `user_id` and `session_id` values printed by the script:

```bash
python scripts/read_saved_conversation.py --user-id YOUR_USER_ID --session-id YOUR_SESSION_ID
```

The helper uses `SqliteSessionService.list_sessions()` and `get_session()` to read the same database used by ADK Web. It does not create a second transcript store.

## 8. Back up the local conversation store

```bash
python scripts/backup_storage.py
```

The helper uses SQLite's online backup API to create a consistent copy in `backups/`. Treat that file as private because it contains chat content.

## 9. Understand the separation of responsibilities

- `agent.py` describes **what the assistant does**: help plan trips.
- ADK Web supplies the development chat interface and starts the ADK runtime.
- The ADK runtime/Runner handles each turn against the selected session.
- The configured session service stores and retrieves session records and events.
- `SqliteSessionService` writes the local database file selected by the CLI URI.

The travel assistant itself does not mention databases, session IDs or persistence. Those are implementation details of the application, not the traveler's task.

## Troubleshooting

**`travel_assistant` does not appear in ADK Web**

- Confirm that the folder is `agents/travel_assistant/` and contains `__init__.py` and `agent.py`.
- Confirm that the terminal is in the project root and run the command from Section 3 again.

**The database file is not created**

- Start ADK Web and send at least one message.
- Confirm that the command includes `--session_service_uri "sqlite:///./data/conversations.db"`.
- Confirm that `data/` exists and that the process can write to it.

**The previous chat is missing after restart**

- Use the same project root and rerun the exact same command from Section 3.
- Select the same agent and reopen the original session; do not create a new chat by mistake.
- Check the selected browser user identity and use `scripts/read_saved_conversation.py` to list stored sessions.

**The chat is saved but the assistant gives an inconsistent answer**

- Inspect the selected session's events first. If the earlier user message is present, storage worked; the model may have misunderstood or failed to use the detail.
- Repeat the question more clearly or correct the plan. Do not confuse response quality with database persistence.

**The API key is not found**

- Check `agents/travel_assistant/.env` and confirm it contains `GOOGLE_API_KEY`.
- Restart ADK Web after changing environment configuration.

## Important boundaries

ADK Web is a development and debugging interface, not a production consumer-chat product. This project demonstrates local conversation persistence. It does not implement user authentication, multi-user authorization, encryption/key management, retention and deletion workflows, hosted storage, or a production backup policy. Do not use sensitive personal or payment information in demonstration chats.
