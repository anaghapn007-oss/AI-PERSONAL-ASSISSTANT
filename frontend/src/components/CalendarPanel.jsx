import React, { useState } from "react";
import { CalendarPlus, Trash2 } from "lucide-react";

export default function CalendarPanel({ events, onCreateEvent, onDeleteEvent }) {
  const [title, setTitle] = useState("");
  const [eventDate, setEventDate] = useState(new Date().toISOString().slice(0, 10));
  const [startTime, setStartTime] = useState("15:30");
  const [endTime, setEndTime] = useState("16:15");
  const [location, setLocation] = useState("Google Meet");
  const [eventType, setEventType] = useState("study");
  const [conflictNote, setConflictNote] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim()) return;
    const res = await onCreateEvent({
      title: title.trim(),
      event_date: eventDate,
      start_time: startTime,
      end_time: endTime,
      location,
      event_type: eventType,
    });
    if (res?.conflicts?.length) {
      setConflictNote(
        `Heads up: overlaps with ${res.conflicts.map((c) => c.title).join(", ")}`
      );
    } else {
      setConflictNote("");
    }
    setTitle("");
  };

  return (
    <div className="workspace">
      <div className="page-header">
        <div>
          <h1 className="page-title">Executive Calendar</h1>
          <p className="page-sub">Upcoming meetings, deep work blocks, and personal appointments</p>
        </div>
      </div>

      <form className="card" onSubmit={handleSubmit}>
        <div className="card-title">
          <CalendarPlus size={15} /> Schedule Event
        </div>
        <div className="form-row">
          <input
            className="input"
            style={{ flex: "2 1 220px" }}
            placeholder="Event title..."
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
          <input
            className="input"
            type="date"
            value={eventDate}
            onChange={(e) => setEventDate(e.target.value)}
          />
          <input
            className="input"
            type="time"
            value={startTime}
            onChange={(e) => setStartTime(e.target.value)}
          />
          <input
            className="input"
            type="time"
            value={endTime}
            onChange={(e) => setEndTime(e.target.value)}
          />
          <input
            className="input"
            placeholder="Location"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
          />
          <select
            className="select"
            value={eventType}
            onChange={(e) => setEventType(e.target.value)}
          >
            <option value="class">Class</option>
            <option value="lab">Lab</option>
            <option value="project">Mini Project</option>
            <option value="study">Study</option>
            <option value="meeting">Meeting</option>
            <option value="focus">Focus</option>
            <option value="personal">Personal</option>
            <option value="health">Health</option>
          </select>
          <button className="btn btn-primary" type="submit">
            Schedule
          </button>
        </div>
        {conflictNote && <div className="item-meta" style={{ color: "#fcd34d" }}>{conflictNote}</div>}
      </form>

      <div className="card">
        <div className="list-stack">
          {events.map((ev) => (
            <div key={ev.id} className="item-row">
              <div className="item-top">
                <div className="item-title">{ev.title}</div>
                <span className="badge badge-medium">{ev.event_type}</span>
              </div>
              <div className="item-meta">
                <span>
                  {ev.event_date} · {ev.start_time} – {ev.end_time}
                </span>
                {ev.location && <span>{ev.location}</span>}
                {ev.attendees && <span>With: {ev.attendees}</span>}
              </div>
              {ev.notes && <div className="item-meta">{ev.notes}</div>}
              <div>
                <button className="btn btn-sm" onClick={() => onDeleteEvent(ev.id)}>
                  <Trash2 size={13} /> Remove
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
