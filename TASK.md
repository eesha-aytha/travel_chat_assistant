# Plan a city break and resume the chat

## Goal

Use the Travel Assistant for a realistic trip-planning conversation. Then prove that the application can reopen the same conversation after ADK Web restarts and that a separate chat is isolated.

The sample scenario is a fictional coastal city break from Lakeview to Harbor City. Both city names are invented. The budget uses generic planning credits rather than a real currency. The location, dates, budget and interests are invented demonstration inputs, not assumptions about the learner or instructor.

## Part A — Have a natural travel-planning conversation

Open a terminal in the `travel_chat_assistant` project folder and run:

```bash
adk web --port 8000 --memory_service_uri "sqlite:///./data/conversations.db" ./agents 
```

Leave the terminal running. Open `http://localhost:8000` and select `travel_assistant` in ADK Web.

1. Send:
   `Help us plan a three-day trip from fictional Lakeview to the fictional coastal city of Harbor City for two adults. Our overall budget is 1,400 planning credits. We enjoy architecture, museums, local food and waterfront walks. We prefer a relaxed pace and a quiet hotel in a central area.`
2. Send:
   `We plan to arrive on 12 June 2027 and leave on 14 June 2027. Please suggest a day-by-day structure without assuming specific flight or train times.`
3. Send:
   `One change: increase our overall budget to 1,650 planning credits. Keep the relaxed pace and quiet central hotel preference. Include one design-focused museum and a waterfront walk, but please don't book anything.`
4. Send:
   `Please bring the plan together. Include the main sights, food experiences and practical points we should verify before travelling.`
5. Ask for a concise summary of the latest trip plan.

Look for a coherent travel response that uses the revised budget and retains preferences that did not change. The assistant should not claim to know current transport times or hotel availability.

## Part B — Prove persistence

1. Stop ADK Web with `Ctrl+C`.
2. From the same project folder, run the same ADK Web command shown above.
3. Reopen the original Travel Assistant conversation.
4. Ask: `Can you remind me of our revised budget and the quiet central hotel preference?`
5. Confirm that the conversation continues from the earlier trip-planning details.

## Part C — Prove isolation

1. Create a new chat.
2. Ask: `Can you continue the Harbor City trip we discussed and remind me of our budget?`
3. Confirm that the new conversation does not know the details from the first chat and asks for the necessary trip information.

## Part D — Inspect the storage

Run:

```bash
python scripts/inspect_storage.py
python scripts/read_saved_conversation.py
```

Use the printed IDs to read one selected conversation:

```bash
python scripts/read_saved_conversation.py --user-id YOUR_USER_ID --session-id YOUR_SESSION_ID
```

Create a backup:

```bash
python scripts/backup_storage.py
```

## Completion criteria

- A realistic travel-planning chat progresses over multiple turns.
- The assistant incorporates the updated budget while retaining unchanged preferences.
- The original conversation can be reopened after an ADK Web restart with the same database URI.
- A new conversation does not inherit the first conversation's trip details.
- The database exists at `data/conversations.db`.
- You can explain the separation between the travel agent, ADK runtime, session service and SQLite file.

## Hints

- Use the same `travel_assistant` app, ADK Web user identity and SQLite URI when resuming.
- A session is scoped by application, user and session identifiers—not by session ID alone.
- If the original messages appear in ADK's event view but the agent answers incorrectly, storage may still be working; response quality and persistence are separate checks.
- ADK Web already supplies the development interface. Do not create another chat UI.
