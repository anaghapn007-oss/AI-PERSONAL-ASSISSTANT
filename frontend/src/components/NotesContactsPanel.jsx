import React, { useState } from "react";
import { Plus, Search, Trash2, Users } from "lucide-react";

export default function NotesContactsPanel({
  notes,
  contacts,
  onCreateNote,
  onDeleteNote,
}) {
  const [search, setSearch] = useState("");
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [tags, setTags] = useState("");

  const q = search.trim().toLowerCase();
  const filteredNotes = notes.filter(
    (n) =>
      !q ||
      n.title.toLowerCase().includes(q) ||
      n.content.toLowerCase().includes(q) ||
      n.tags.toLowerCase().includes(q)
  );
  const filteredContacts = contacts.filter(
    (c) =>
      !q ||
      c.name.toLowerCase().includes(q) ||
      c.role.toLowerCase().includes(q) ||
      c.organization.toLowerCase().includes(q) ||
      c.notes.toLowerCase().includes(q)
  );

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim() || !content.trim()) return;
    await onCreateNote({ title: title.trim(), content: content.trim(), tags });
    setTitle("");
    setContent("");
    setTags("");
  };

  return (
    <div className="workspace">
      <div className="page-header">
        <div>
          <h1 className="page-title">Personal Notes & Contacts</h1>
          <p className="page-sub">Long-term executive context, meeting notes, and key people</p>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
          <Search size={15} color="#94a3b8" />
          <input
            className="input"
            placeholder="Filter notes or contacts..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      <div className="two-col">
        <div className="card">
          <div className="card-title">
            <Plus size={15} /> Add Note / Memory
          </div>
          <form onSubmit={handleSubmit} className="list-stack">
            <input
              className="input"
              placeholder="Note title..."
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
            <textarea
              className="textarea"
              placeholder="Details, decisions, or reminders..."
              value={content}
              onChange={(e) => setContent(e.target.value)}
            />
            <div className="form-row">
              <input
                className="input"
                style={{ flex: 1 }}
                placeholder="Tags (comma-separated)"
                value={tags}
                onChange={(e) => setTags(e.target.value)}
              />
              <button className="btn btn-primary" type="submit">
                Save Note
              </button>
            </div>
          </form>

          <div className="list-stack">
            {filteredNotes.map((n) => (
              <div key={n.id} className="item-row">
                <div className="item-top">
                  <div className="item-title">{n.title}</div>
                  <button className="btn btn-sm" onClick={() => onDeleteNote(n.id)}>
                    <Trash2 size={12} />
                  </button>
                </div>
                <div className="item-meta" style={{ whiteSpace: "pre-wrap" }}>
                  {n.content}
                </div>
                {n.tags && <div className="item-meta">Tags: {n.tags}</div>}
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="card-title">
            <Users size={15} /> Key Contacts ({filteredContacts.length})
          </div>
          <div className="list-stack">
            {filteredContacts.map((c) => (
              <div key={c.id} className="item-row">
                <div className="item-top">
                  <div className="item-title">{c.name}</div>
                  <span className="badge badge-medium">{c.relationship}</span>
                </div>
                <div className="item-meta">
                  <span>
                    {c.role} · {c.organization}
                  </span>
                </div>
                <div className="item-meta">
                  <span>{c.email}</span>
                  {c.phone && <span>{c.phone}</span>}
                </div>
                <div className="item-meta">{c.notes}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
