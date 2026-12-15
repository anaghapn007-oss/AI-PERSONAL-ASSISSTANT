import React, { useState } from "react";
import { Plus, Trash2 } from "lucide-react";

export default function TasksPanel({ tasks, onCreateTask, onUpdateStatus, onDeleteTask }) {
  const [filterStatus, setFilterStatus] = useState("all");
  const [title, setTitle] = useState("");
  const [dueDate, setDueDate] = useState("today");
  const [priority, setPriority] = useState("high");
  const [category, setCategory] = useState("study");

  const filtered = tasks.filter((t) =>
    filterStatus === "all" ? true : t.status === filterStatus
  );

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim()) return;
    await onCreateTask({
      title: title.trim(),
      due_date: dueDate,
      priority,
      category,
    });
    setTitle("");
  };

  return (
    <div className="workspace">
      <div className="page-header">
        <div>
          <h1 className="page-title">Tasks & Reminders</h1>
          <p className="page-sub">Manage work deliverables, bills, and personal action items</p>
        </div>
        <select
          className="select"
          value={filterStatus}
          onChange={(e) => setFilterStatus(e.target.value)}
        >
          <option value="all">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="in_progress">In Progress</option>
          <option value="done">Completed</option>
        </select>
      </div>

      <form className="card" onSubmit={handleSubmit}>
        <div className="card-title">
          <Plus size={15} /> Quick Add Task
        </div>
        <div className="form-row">
          <input
            className="input"
            style={{ flex: "2 1 240px" }}
            placeholder="e.g., Send Q1 roadmap deck to Ananya..."
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
          <select
            className="select"
            value={dueDate}
            onChange={(e) => setDueDate(e.target.value)}
          >
            <option value="today">Today</option>
            <option value="tomorrow">Tomorrow</option>
          </select>
          <select
            className="select"
            value={priority}
            onChange={(e) => setPriority(e.target.value)}
          >
            <option value="urgent">Urgent</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
          <select
            className="select"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            <option value="study">Study</option>
            <option value="personal">Personal</option>
            <option value="work">Work</option>
            <option value="health">Health</option>
            <option value="finance">Finance</option>
          </select>
          <button className="btn btn-primary" type="submit">
            Add Task
          </button>
        </div>
      </form>

      <div className="card">
        <div className="list-stack">
          {filtered.map((t) => (
            <div key={t.id} className="item-row">
              <div className="item-top">
                <div className={`item-title ${t.status === "done" ? "done" : ""}`}>
                  #{t.id} · {t.title}
                </div>
                <span className={`badge badge-${t.priority}`}>{t.priority}</span>
              </div>
              {t.description && <div className="item-meta">{t.description}</div>}
              <div className="item-meta">
                <span>
                  Due: {t.due_date} {t.due_time}
                </span>
                <span>Category: {t.category}</span>
                <span>Status: {t.status}</span>
              </div>
              <div className="form-row">
                {t.status !== "done" && (
                  <button
                    className="btn btn-sm"
                    onClick={() => onUpdateStatus(t.id, "done")}
                  >
                    Complete
                  </button>
                )}
                {t.status === "pending" && (
                  <button
                    className="btn btn-sm"
                    onClick={() => onUpdateStatus(t.id, "in_progress")}
                  >
                    Start
                  </button>
                )}
                {t.status === "done" && (
                  <button
                    className="btn btn-sm"
                    onClick={() => onUpdateStatus(t.id, "pending")}
                  >
                    Reopen
                  </button>
                )}
                <button className="btn btn-sm" onClick={() => onDeleteTask(t.id)}>
                  <Trash2 size={13} /> Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
