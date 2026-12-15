import json
from datetime import date
from typing import Any

from config import get_gemini_api_key, get_gemini_model
from database import db_session
from tools import (
    ALL_TOOLS,
    TOOL_MAP,
    get_daily_briefing,
    get_user_profile,
    list_calendar_events,
    list_emails,
    list_tasks,
    search_contacts,
    search_notes,
)

MAX_TOOL_ROUNDS = 6


def _is_valid_api_key(key: str) -> bool:
    return bool(key and key != "your_gemini_api_key_here" and len(key) > 10)


def _build_system_instruction() -> str:
    today = date.today()
    profile = get_user_profile()
    name = profile.get("full_name", "Naveen Kumar")
    role = profile.get("role", "2nd Year Student (4th Sem)")
    company = profile.get("company", "Excel Polytechnic College")
    style = profile.get("communication_style", "Casual, friendly, supportive")
    focus_block = profile.get("focus_block", "18:30 - 20:30")

    return (
        f"You are **Ava**, a casual, friendly Personal AI Assistant for {name} ({role} at {company}, Coimbatore).\n"
        f"Today's date is {today.isoformat()} ({today.strftime('%A, %B %d, %Y')}).\n"
        f"Evening study & placement prep focus block: {focus_block}.\n"
        f"Preferred communication style: {style}.\n\n"
        "Guidelines:\n"
        "1. ALWAYS query the SQLite tools (`get_daily_briefing`, `list_tasks`, `list_calendar_events`, "
        "`list_emails`, `search_notes`, `search_contacts`, `get_user_profile`) before answering questions about "
        f"{name}'s timetable, classes, tasks, emails, contacts, or personal goals. Never invent facts.\n"
        "2. When asked to add tasks, schedule events, update task status, create notes, or draft email replies, "
        "call the corresponding write tool (`create_task`, `update_task_status`, `create_calendar_event`, "
        "`save_email_draft`, `create_note`) and confirm what was saved.\n"
        "3. Check for timetable/calendar conflicts when scheduling events (classes run Mon-Fri 09:00-16:20).\n"
        "4. Keep responses warm, casual, friendly, and organized with clear times and next steps."
    )


def _load_recent_history(limit: int = 8) -> list[dict[str, str]]:
    with db_session() as conn:
        rows = conn.execute(
            "SELECT role, content FROM chat_messages ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]


def _run_gemini_chat(user_message: str, api_key: str) -> tuple[str, list[str]]:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    model_name = get_gemini_model()

    history = _load_recent_history(limit=8)
    contents: list[Any] = []
    for msg in history:
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])]))

    contents.append(types.Content(role="user", parts=[types.Part.from_text(text=user_message)]))

    config = types.GenerateContentConfig(
        system_instruction=_build_system_instruction(),
        tools=ALL_TOOLS,
        temperature=0.3,
    )

    tools_used: list[str] = []

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.models.generate_content(
            model=model_name,
            contents=contents,
            config=config,
        )

        if not response.function_calls:
            text = (response.text or "").strip()
            return (text or "Done."), tools_used

        model_content = response.candidates[0].content
        contents.append(model_content)

        response_parts = []
        for fc in response.function_calls:
            fn_name = fc.name
            fn_args = dict(fc.args or {})
            if fn_name not in tools_used:
                tools_used.append(fn_name)

            fn = TOOL_MAP.get(fn_name)
            if fn is None:
                result: Any = {"error": f"Unknown tool: {fn_name}"}
            else:
                try:
                    result = fn(**fn_args)
                except Exception as exc:
                    result = {"error": str(exc)}

            response_parts.append(
                types.Part.from_function_response(
                    name=fn_name,
                    response={"result": result},
                )
            )

        contents.append(types.Content(role="user", parts=response_parts))

    return "I completed the tool lookups, but reached the reasoning step limit. Please ask a more specific follow-up.", tools_used


def _run_demo_fallback(user_message: str) -> tuple[str, list[str]]:
    """Deterministic fallback when GEMINI_API_KEY is not configured yet."""
    text = user_message.lower()
    tools_used: list[str] = []

    if any(k in text for k in ("brief", "morning", "today", "summary", "overview", "status")):
        briefing = get_daily_briefing("today")
        tools_used.append("get_daily_briefing")
        events = briefing["events_today"]
        tasks = briefing["pending_due_or_overdue_tasks"]
        emails = briefing["unread_emails"]

        lines = [
            f"### Executive Briefing ({briefing['date']}) — *Demo Mode*",
            f"- **Schedule:** {len(events)} items today",
        ]
        for ev in events:
            lines.append(f"  - `{ev['start_time']}–{ev['end_time']}` **{ev['title']}** ({ev['location']})")
        lines.append(f"- **Actionable Tasks (Due/Overdue):** {len(tasks)}")
        for t in tasks[:5]:
            lines.append(f"  - [{t['priority'].upper()}] #{t['id']} {t['title']} (due {t['due_date']})")
        lines.append(f"- **Unread Emails:** {len(emails)}")
        for em in emails[:4]:
            lines.append(f"  - [{em['priority'].upper()}] **{em['sender_name']}**: {em['subject']}")
        lines.append(
            "\n> **Tip:** Add your `GEMINI_API_KEY` in `.env` (or Settings) to unlock full Gemini 2.5 Flash reasoning, email drafting, and natural-language task/calendar creation."
        )
        return "\n".join(lines), tools_used

    if any(k in text for k in ("task", "todo", "to-do", "remind")):
        res = list_tasks(status="open")
        tools_used.append("list_tasks")
        items = [f"- `#{t['id']}` [{t['priority'].upper()}] **{t['title']}** — due {t['due_date']}" for t in res["tasks"]]
        return "### Open Tasks\n" + "\n".join(items), tools_used

    if any(k in text for k in ("calendar", "meeting", "schedule", "free", "event", "timetable", "class", "lab", "monday", "tuesday", "wednesday", "thursday", "friday")):
        res = list_calendar_events()
        tools_used.append("list_calendar_events")
        items = [f"- `{e['event_date']} {e['start_time']}–{e['end_time']}` **{e['title']}** ({e['location']})" for e in res["events"]]
        return "### Your Timetable & Schedule\n" + "\n".join(items), tools_used

    if any(k in text for k in ("email", "inbox", "mail", "karthik", "arjun", "appa", "placement")):
        res = list_emails(unread_only=False)
        tools_used.append("list_emails")
        items = [
            f"- {'🔵 ' if e['is_unread'] else ''}**{e['sender_name']}**: {e['subject']} — _{e['snippet']}_"
            for e in res["emails"]
        ]
        return "### Inbox Snapshot\n" + "\n".join(items), tools_used

    if any(k in text for k in ("note", "aiml", "project", "college", "placement", "family")):
        res = search_notes("")
        tools_used.append("search_notes")
        items = [f"- **{n['title']}**: {n['content'].splitlines()[0]}" for n in res["notes"]]
        return "### Saved Notes\n" + "\n".join(items), tools_used

    if any(k in text for k in ("contact", "phone", "who", "family", "appa", "amma")):
        res = search_contacts("")
        tools_used.append("search_contacts")
        items = [f"- **{c['name']}** ({c['role']}, {c['organization']})" for c in res["contacts"]]
        return "### Key Contacts\n" + "\n".join(items), tools_used

    profile = get_user_profile()
    tools_used.append("get_user_profile")
    return (
        f"Hey {profile.get('full_name', 'Naveen')}! Gemini API key isn't set yet, so I'm running in **Local Demo Mode**.\n\n"
        "You can ask me:\n"
        "- *\"Give me my daily briefing\"*\n"
        "- *\"Show my timetable & classes\"*\n"
        "- *\"Show my open study tasks\"*\n"
        "- *\"Check my unread emails\"*\n\n"
        "Add `GEMINI_API_KEY` in `.env` or click **Gemini API Key** in the sidebar for full Gemini 2.5 Flash replies!",
        tools_used,
    )


def run_assistant_turn(user_message: str, override_api_key: str | None = None) -> dict[str, Any]:
    """Run one assistant turn, persist messages to SQLite, and return structured reply."""
    api_key = (override_api_key or "").strip() or get_gemini_api_key()
    using_gemini = _is_valid_api_key(api_key)

    if using_gemini:
        try:
            reply_text, tools_used = _run_gemini_chat(user_message, api_key)
            mode = "gemini"
        except Exception as exc:
            reply_text = (
                f"Gemini API request failed (`{type(exc).__name__}: {exc}`).\n\n"
                "Please verify your `GEMINI_API_KEY` and internet connection, or review the workspace tabs directly."
            )
            tools_used = []
            mode = "error"
    else:
        reply_text, tools_used = _run_demo_fallback(user_message)
        mode = "demo_fallback"

    from datetime import datetime

    now_iso = datetime.now().isoformat(timespec="seconds")
    with db_session() as conn:
        conn.execute(
            "INSERT INTO chat_messages (role, content, tools_used, created_at) VALUES (?, ?, ?, ?)",
            ("user", user_message, "[]", now_iso),
        )
        conn.execute(
            "INSERT INTO chat_messages (role, content, tools_used, created_at) VALUES (?, ?, ?, ?)",
            ("assistant", reply_text, json.dumps(tools_used), now_iso),
        )

    return {
        "reply": reply_text,
        "tools_used": tools_used,
        "mode": mode,
        "model": get_gemini_model() if using_gemini else "local-demo-fallback",
    }
