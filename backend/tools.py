import json
from contextvars import ContextVar
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from database import db_session

_ACTIVE_DB_PATH: ContextVar[Path | None] = ContextVar("active_db_path", default=None)


def set_active_db_path(db_path: Path | None) -> Any:
    return _ACTIVE_DB_PATH.set(db_path)


def reset_active_db_path(token: Any) -> None:
    _ACTIVE_DB_PATH.reset(token)


def _today_str() -> str:
    return date.today().isoformat()


def _normalize_date(raw: str, default_offset: int = 0) -> str:
    cleaned = (raw or "").strip().lower()
    if not cleaned or cleaned == "today":
        return (date.today() + timedelta(days=default_offset)).isoformat()
    if cleaned == "tomorrow":
        return (date.today() + timedelta(days=1)).isoformat()
    if cleaned == "yesterday":
        return (date.today() - timedelta(days=1)).isoformat()
    return raw.strip()


def get_user_profile() -> dict[str, Any]:
    """Retrieve the user's executive profile, work hours, goals, and personal preferences."""
    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        row = conn.execute("SELECT * FROM user_profile WHERE id = 1").fetchone()
        if not row:
            return {"error": "User profile not found."}
        return {
            "full_name": row["full_name"],
            "role": row["role"],
            "company": row["company"],
            "location": row["location"],
            "timezone": row["timezone"],
            "work_hours": row["work_hours"],
            "focus_block": row["focus_block"],
            "communication_style": row["communication_style"],
            "goals": json.loads(row["goals_json"]),
            "preferences": json.loads(row["preferences_json"]),
        }


def get_daily_briefing(target_date: str = "") -> dict[str, Any]:
    """Compile an executive daily briefing for the target YYYY-MM-DD date (defaults to today).

    Args:
        target_date: Optional date in YYYY-MM-DD format, 'today', or 'tomorrow'. Defaults to today.
    """
    day = _normalize_date(target_date, 0)
    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        profile_row = conn.execute(
            "SELECT full_name, role, company, focus_block, preferences_json FROM user_profile WHERE id = 1"
        ).fetchone()
        events = [
            dict(r)
            for r in conn.execute(
                "SELECT id, title, event_date, start_time, end_time, location, attendees, event_type, notes "
                "FROM calendar_events WHERE event_date = ? ORDER BY start_time ASC",
                (day,),
            ).fetchall()
        ]
        due_or_overdue_tasks = [
            dict(r)
            for r in conn.execute(
                "SELECT id, title, due_date, due_time, priority, status, category, description "
                "FROM tasks WHERE status != 'done' AND due_date <= ? "
                "ORDER BY CASE priority WHEN 'urgent' THEN 1 WHEN 'high' THEN 2 WHEN 'medium' THEN 3 ELSE 4 END, due_date ASC",
                (day,),
            ).fetchall()
        ]
        unread_emails = [
            dict(r)
            for r in conn.execute(
                "SELECT id, sender_name, sender_email, subject, snippet, priority, category, received_at "
                "FROM emails WHERE is_unread = 1 "
                "ORDER BY CASE priority WHEN 'urgent' THEN 1 WHEN 'high' THEN 2 WHEN 'medium' THEN 3 ELSE 4 END, received_at DESC"
            ).fetchall()
        ]

        return {
            "date": day,
            "user": dict(profile_row) if profile_row else {},
            "events_today": events,
            "pending_due_or_overdue_tasks": due_or_overdue_tasks,
            "unread_emails": unread_emails,
            "counts": {
                "meetings_today": len([e for e in events if e["event_type"] in ("class", "lab", "project", "meeting")]),
                "total_events_today": len(events),
                "actionable_tasks": len(due_or_overdue_tasks),
                "unread_emails": len(unread_emails),
            },
        }


def list_tasks(status: str = "pending", category: str = "all") -> dict[str, Any]:
    """List tasks from the user's task manager filtered by status and category.

    Args:
        status: One of 'pending', 'in_progress', 'done', 'open' (pending+in_progress), or 'all'.
        category: One of 'study', 'work', 'personal', 'health', 'finance', or 'all'.
    """
    clauses: list[str] = []
    params: list[Any] = []

    st = (status or "all").strip().lower()
    if st == "open":
        clauses.append("status IN ('pending', 'in_progress')")
    elif st in ("pending", "in_progress", "done"):
        clauses.append("status = ?")
        params.append(st)

    cat = (category or "all").strip().lower()
    if cat in ("study", "work", "personal", "health", "finance"):
        clauses.append("category = ?")
        params.append(cat)

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    sql = (
        f"SELECT id, title, description, due_date, due_time, priority, status, category, created_at "
        f"FROM tasks {where} "
        "ORDER BY CASE status WHEN 'in_progress' THEN 1 WHEN 'pending' THEN 2 ELSE 3 END, "
        "CASE priority WHEN 'urgent' THEN 1 WHEN 'high' THEN 2 WHEN 'medium' THEN 3 ELSE 4 END, due_date ASC"
    )
    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    return {"count": len(rows), "tasks": rows}


def create_task(
    title: str,
    due_date: str = "",
    due_time: str = "",
    priority: str = "medium",
    category: str = "work",
    description: str = "",
) -> dict[str, Any]:
    """Create a new task or reminder in SQLite.

    Args:
        title: Short actionable task title.
        due_date: Due date in YYYY-MM-DD format, 'today', or 'tomorrow'. Defaults to today.
        due_time: Optional time in HH:MM 24-hour format (e.g. '17:00').
        priority: Priority level: 'urgent', 'high', 'medium', or 'low'.
        category: Category: 'study', 'work', 'personal', 'health', or 'finance'.
        description: Optional details or context for the task.
    """
    norm_date = _normalize_date(due_date, 0)
    norm_priority = priority.lower() if priority.lower() in ("urgent", "high", "medium", "low") else "medium"
    norm_category = category.lower() if category.lower() in ("study", "work", "personal", "health", "finance") else "study"
    created_at = datetime.now().isoformat(timespec="seconds")

    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        cur = conn.execute(
            """
            INSERT INTO tasks (title, description, due_date, due_time, priority, status, category, created_at)
            VALUES (?, ?, ?, ?, ?, 'pending', ?, ?)
            """,
            (title.strip(), description.strip(), norm_date, due_time.strip(), norm_priority, norm_category, created_at),
        )
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (cur.lastrowid,)).fetchone()
    return {"created": True, "task": dict(row)}


def update_task_status(task_id: int, status: str) -> dict[str, Any]:
    """Update an existing task's status.

    Args:
        task_id: Numeric ID of the task.
        status: New status: 'pending', 'in_progress', or 'done'.
    """
    norm_status = status.strip().lower()
    if norm_status not in ("pending", "in_progress", "done"):
        return {"updated": False, "error": "Invalid status. Use pending, in_progress, or done."}

    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        existing = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if not existing:
            return {"updated": False, "error": f"Task #{task_id} not found."}
        conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (norm_status, task_id))
        updated = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return {"updated": True, "task": dict(updated)}


def list_calendar_events(start_date: str = "", end_date: str = "") -> dict[str, Any]:
    """List calendar events within a date range (defaults to today through next 7 days).

    Args:
        start_date: Start date in YYYY-MM-DD format, 'today', or 'tomorrow'. Defaults to today.
        end_date: Optional end date in YYYY-MM-DD format. Defaults to start_date + 7 days.
    """
    start = _normalize_date(start_date, 0)
    if end_date.strip():
        end = _normalize_date(end_date, 0)
    else:
        end = (date.fromisoformat(start) + timedelta(days=7)).isoformat()

    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        rows = [
            dict(r)
            for r in conn.execute(
                "SELECT id, title, event_date, start_time, end_time, location, attendees, event_type, notes "
                "FROM calendar_events WHERE event_date BETWEEN ? AND ? "
                "ORDER BY event_date ASC, start_time ASC",
                (start, end),
            ).fetchall()
        ]
    return {"start_date": start, "end_date": end, "count": len(rows), "events": rows}


def create_calendar_event(
    title: str,
    event_date: str,
    start_time: str,
    end_time: str,
    location: str = "",
    attendees: str = "",
    event_type: str = "meeting",
    notes: str = "",
) -> dict[str, Any]:
    """Schedule a new calendar event and report any overlapping events on that date.

    Args:
        title: Event title.
        event_date: Date in YYYY-MM-DD format, 'today', or 'tomorrow'.
        start_time: Start time in HH:MM 24-hour format (e.g. '15:30').
        end_time: End time in HH:MM 24-hour format (e.g. '16:00').
        location: Meeting link or physical location.
        attendees: Comma-separated names of participants.
        event_type: One of 'class', 'lab', 'project', 'study', 'meeting', 'focus', 'personal', or 'health'.
        notes: Agenda or context for the event.
    """
    norm_date = _normalize_date(event_date, 0)
    valid_types = ("class", "lab", "project", "study", "meeting", "focus", "personal", "health")
    norm_type = event_type.lower() if event_type.lower() in valid_types else "study"

    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        conflicts = [
            dict(r)
            for r in conn.execute(
                "SELECT id, title, start_time, end_time FROM calendar_events "
                "WHERE event_date = ? AND NOT (end_time <= ? OR start_time >= ?)",
                (norm_date, start_time.strip(), end_time.strip()),
            ).fetchall()
        ]
        cur = conn.execute(
            """
            INSERT INTO calendar_events (title, event_date, start_time, end_time, location, attendees, event_type, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title.strip(),
                norm_date,
                start_time.strip(),
                end_time.strip(),
                location.strip(),
                attendees.strip(),
                norm_type,
                notes.strip(),
            ),
        )
        row = conn.execute("SELECT * FROM calendar_events WHERE id = ?", (cur.lastrowid,)).fetchone()
    return {"created": True, "event": dict(row), "conflicts": conflicts}


def list_emails(unread_only: bool = False, category: str = "all") -> dict[str, Any]:
    """List emails from the user's inbox.

    Args:
        unread_only: If True, return only unread emails.
        category: Filter by 'work', 'personal', 'newsletter', or 'all'.
    """
    clauses: list[str] = []
    params: list[Any] = []
    if unread_only:
        clauses.append("is_unread = 1")
    cat = (category or "all").strip().lower()
    if cat in ("work", "personal", "newsletter"):
        clauses.append("category = ?")
        params.append(cat)

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    sql = (
        f"SELECT id, sender_name, sender_email, subject, snippet, body, received_at, "
        f"category, priority, is_unread, draft_reply FROM emails {where} "
        "ORDER BY is_unread DESC, CASE priority WHEN 'urgent' THEN 1 WHEN 'high' THEN 2 WHEN 'medium' THEN 3 ELSE 4 END, received_at DESC"
    )
    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    return {"count": len(rows), "emails": rows}


def save_email_draft(email_id: int, draft_reply: str, mark_as_read: bool = True) -> dict[str, Any]:
    """Save a drafted reply for a specific email in SQLite so the user can review and send it.

    Args:
        email_id: Numeric ID of the email being replied to.
        draft_reply: Full text of the suggested reply.
        mark_as_read: Whether to mark the email as read after drafting.
    """
    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        existing = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
        if not existing:
            return {"saved": False, "error": f"Email #{email_id} not found."}
        conn.execute(
            "UPDATE emails SET draft_reply = ?, is_unread = CASE WHEN ? THEN 0 ELSE is_unread END WHERE id = ?",
            (draft_reply.strip(), 1 if mark_as_read else 0, email_id),
        )
        updated = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
    return {"saved": True, "email": dict(updated)}


def search_notes(query: str = "") -> dict[str, Any]:
    """Search the user's personal notes and knowledge base.

    Args:
        query: Optional search keyword(s) matched against title, content, or tags. Leave empty to list all notes.
    """
    q = (query or "").strip()
    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        if not q:
            rows = [
                dict(r)
                for r in conn.execute(
                    "SELECT id, title, content, tags, updated_at FROM notes ORDER BY updated_at DESC"
                ).fetchall()
            ]
        else:
            like = f"%{q}%"
            rows = [
                dict(r)
                for r in conn.execute(
                    "SELECT id, title, content, tags, updated_at FROM notes "
                    "WHERE title LIKE ? OR content LIKE ? OR tags LIKE ? ORDER BY updated_at DESC",
                    (like, like, like),
                ).fetchall()
            ]
    return {"count": len(rows), "notes": rows}


def create_note(title: str, content: str, tags: str = "") -> dict[str, Any]:
    """Create a new personal note or long-term memory entry.

    Args:
        title: Note title.
        content: Note body text.
        tags: Comma-separated tags (e.g. 'work,meeting,q1').
    """
    now_iso = datetime.now().isoformat(timespec="seconds")
    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        cur = conn.execute(
            "INSERT INTO notes (title, content, tags, updated_at) VALUES (?, ?, ?, ?)",
            (title.strip(), content.strip(), tags.strip(), now_iso),
        )
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (cur.lastrowid,)).fetchone()
    return {"created": True, "note": dict(row)}


def search_contacts(query: str = "") -> dict[str, Any]:
    """Search Naveen's family, college, and project contacts.

    Args:
        query: Optional name, organization, role, or keyword. Leave empty to list all contacts.
    """
    q = (query or "").strip()
    with db_session(_ACTIVE_DB_PATH.get()) as conn:
        if not q:
            rows = [dict(r) for r in conn.execute("SELECT * FROM contacts ORDER BY name ASC").fetchall()]
        else:
            like = f"%{q}%"
            rows = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM contacts WHERE name LIKE ? OR role LIKE ? OR organization LIKE ? OR notes LIKE ? ORDER BY name ASC",
                    (like, like, like, like),
                ).fetchall()
            ]
    return {"count": len(rows), "contacts": rows}


ALL_TOOLS = [
    get_user_profile,
    get_daily_briefing,
    list_tasks,
    create_task,
    update_task_status,
    list_calendar_events,
    create_calendar_event,
    list_emails,
    save_email_draft,
    search_notes,
    create_note,
    search_contacts,
]

TOOL_MAP = {fn.__name__: fn for fn in ALL_TOOLS}
