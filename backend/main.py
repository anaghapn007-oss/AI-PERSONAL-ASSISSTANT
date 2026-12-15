import json
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agent import _is_valid_api_key, run_assistant_turn
from config import BASE_DIR, PROJECT_ROOT, get_frontend_origins, get_gemini_api_key, get_gemini_model
from database import db_session
from seed_data import seed_demo_data
from tools import (
    create_calendar_event,
    create_note,
    create_task,
    get_daily_briefing,
    get_user_profile,
    list_calendar_events,
    list_emails,
    list_tasks,
    save_email_draft,
    search_contacts,
    search_notes,
    update_task_status,
)


_db_initialized = False


def _ensure_db_seeded() -> None:
    global _db_initialized
    if not _db_initialized:
        seed_demo_data(force=False)
        _db_initialized = True


@asynccontextmanager
async def lifespan(app: FastAPI):
    _ensure_db_seeded()
    yield


app = FastAPI(
    title="Ava Executive AI Personal Assistant",
    description="Python + FastAPI + SQLite + Gemini API Executive Productivity Assistant",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def ensure_seed_on_cold_start(request: Request, call_next):
    _ensure_db_seeded()
    return await call_next(request)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_frontend_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)


class TaskCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    description: str = ""
    due_date: str = ""
    due_time: str = ""
    priority: str = "medium"
    category: str = "work"


class TaskUpdateRequest(BaseModel):
    status: str


class CalendarCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    event_date: str
    start_time: str
    end_time: str
    location: str = ""
    attendees: str = ""
    event_type: str = "meeting"
    notes: str = ""


class EmailUpdateRequest(BaseModel):
    is_unread: Optional[bool] = None
    draft_reply: Optional[str] = None


class NoteCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    content: str = Field(..., min_length=1)
    tags: str = ""


@app.get("/api/health")
def health_check():
    api_key = get_gemini_api_key()
    return {
        "status": "ok",
        "gemini_configured": _is_valid_api_key(api_key),
        "model": get_gemini_model(),
    }


@app.get("/api/profile")
def api_get_profile():
    return get_user_profile()


@app.get("/api/briefing")
def api_get_briefing(target_date: str = ""):
    return get_daily_briefing(target_date)


@app.get("/api/tasks")
def api_list_tasks(status: str = "all", category: str = "all"):
    return list_tasks(status=status, category=category)


@app.post("/api/tasks")
def api_create_task(payload: TaskCreateRequest):
    return create_task(
        title=payload.title,
        due_date=payload.due_date,
        due_time=payload.due_time,
        priority=payload.priority,
        category=payload.category,
        description=payload.description,
    )


@app.patch("/api/tasks/{task_id}")
def api_update_task(task_id: int, payload: TaskUpdateRequest):
    res = update_task_status(task_id=task_id, status=payload.status)
    if not res.get("updated"):
        raise HTTPException(status_code=404, detail=res.get("error", "Task not found"))
    return res


@app.delete("/api/tasks/{task_id}")
def api_delete_task(task_id: int):
    with db_session() as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")
    return {"deleted": True, "task_id": task_id}


@app.get("/api/calendar")
def api_list_calendar(start_date: str = "", end_date: str = ""):
    return list_calendar_events(start_date=start_date, end_date=end_date)


@app.post("/api/calendar")
def api_create_calendar(payload: CalendarCreateRequest):
    return create_calendar_event(
        title=payload.title,
        event_date=payload.event_date,
        start_time=payload.start_time,
        end_time=payload.end_time,
        location=payload.location,
        attendees=payload.attendees,
        event_type=payload.event_type,
        notes=payload.notes,
    )


@app.delete("/api/calendar/{event_id}")
def api_delete_calendar(event_id: int):
    with db_session() as conn:
        cur = conn.execute("DELETE FROM calendar_events WHERE id = ?", (event_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Calendar event not found")
    return {"deleted": True, "event_id": event_id}


@app.get("/api/emails")
def api_list_emails(unread_only: bool = False, category: str = "all"):
    return list_emails(unread_only=unread_only, category=category)


@app.patch("/api/emails/{email_id}")
def api_update_email(email_id: int, payload: EmailUpdateRequest):
    if payload.draft_reply is not None:
        res = save_email_draft(
            email_id=email_id,
            draft_reply=payload.draft_reply,
            mark_as_read=False if payload.is_unread else True,
        )
        if not res.get("saved"):
            raise HTTPException(status_code=404, detail=res.get("error", "Email not found"))
        return res

    with db_session() as conn:
        row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Email not found")
        if payload.is_unread is not None:
            conn.execute("UPDATE emails SET is_unread = ? WHERE id = ?", (1 if payload.is_unread else 0, email_id))
        updated = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
    return {"updated": True, "email": dict(updated)}


@app.get("/api/notes")
def api_list_notes(query: str = ""):
    return search_notes(query=query)


@app.post("/api/notes")
def api_create_note(payload: NoteCreateRequest):
    return create_note(title=payload.title, content=payload.content, tags=payload.tags)


@app.delete("/api/notes/{note_id}")
def api_delete_note(note_id: int):
    with db_session() as conn:
        cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Note not found")
    return {"deleted": True, "note_id": note_id}


@app.get("/api/contacts")
def api_list_contacts(query: str = ""):
    return search_contacts(query=query)


@app.get("/api/chat/history")
def api_chat_history():
    with db_session() as conn:
        rows = conn.execute(
            "SELECT id, role, content, tools_used, created_at FROM chat_messages ORDER BY id ASC"
        ).fetchall()
    messages = []
    for r in rows:
        item = dict(r)
        try:
            item["tools_used"] = json.loads(item["tools_used"] or "[]")
        except json.JSONDecodeError:
            item["tools_used"] = []
        messages.append(item)
    return {"messages": messages}


@app.post("/api/chat")
def api_chat(
    payload: ChatRequest,
    x_gemini_api_key: Optional[str] = Header(default=None),
):
    return run_assistant_turn(payload.message.strip(), override_api_key=x_gemini_api_key)


@app.delete("/api/chat/history")
def api_clear_chat():
    with db_session() as conn:
        conn.execute("DELETE FROM chat_messages")
    return {"cleared": True}


@app.post("/api/reset-demo")
def api_reset_demo():
    seed_demo_data(force=True)
    return {"reset": True, "message": "Personal data for Naveen Kumar has been restored."}


FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"
STATIC_INDEX = BASE_DIR / "static" / "index.html"

if (FRONTEND_DIST / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")


@app.get("/", include_in_schema=False)
def serve_frontend():
    dist_index = FRONTEND_DIST / "index.html"
    if dist_index.is_file():
        return FileResponse(str(dist_index))
    return FileResponse(str(STATIC_INDEX))
