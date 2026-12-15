import React, { useState } from "react";
import { MailOpen, Sparkles } from "lucide-react";

export default function InboxPanel({ emails, onUpdateEmail, onAskAva }) {
  const [selectedId, setSelectedId] = useState(emails[0]?.id || null);
  const selected = emails.find((e) => e.id === selectedId) || emails[0] || null;
  const [draftText, setDraftText] = useState("");

  const selectEmail = (email) => {
    setSelectedId(email.id);
    setDraftText(email.draft_reply || "");
  };

  return (
    <div className="workspace">
      <div className="page-header">
        <div>
          <h1 className="page-title">Executive Inbox</h1>
          <p className="page-sub">Prioritized messages with AI-assisted reply drafting</p>
        </div>
      </div>

      <div className="two-col">
        <div className="card">
          <div className="card-title">Messages ({emails.length})</div>
          <div className="list-stack">
            {emails.map((em) => (
              <div
                key={em.id}
                className="item-row"
                style={{
                  cursor: "pointer",
                  borderColor: selected?.id === em.id ? "var(--accent)" : undefined,
                }}
                onClick={() => selectEmail(em)}
              >
                <div className="item-top">
                  <div className="item-title">
                    {em.is_unread ? "● " : ""}
                    {em.subject}
                  </div>
                  <span className={`badge badge-${em.priority}`}>{em.priority}</span>
                </div>
                <div className="item-meta">
                  <span>{em.sender_name}</span>
                  <span>{em.category}</span>
                </div>
                <div className="item-meta">{em.snippet}</div>
              </div>
            ))}
          </div>
        </div>

        {selected && (
          <div className="card">
            <div className="card-header">
              <div className="card-title">{selected.subject}</div>
              <button
                className="btn btn-sm"
                onClick={() =>
                  onUpdateEmail(selected.id, { is_unread: !selected.is_unread })
                }
              >
                <MailOpen size={13} />
                {selected.is_unread ? "Mark Read" : "Mark Unread"}
              </button>
            </div>
            <div className="item-meta">
              <span>
                From: {selected.sender_name} ({selected.sender_email})
              </span>
              <span>Received: {selected.received_at}</span>
            </div>
            <div
              className="item-row"
              style={{ whiteSpace: "pre-wrap", fontSize: "13px", lineHeight: 1.55 }}
            >
              {selected.body}
            </div>

            <div className="card-header">
              <div className="card-title">Draft Reply</div>
              <button
                className="btn btn-primary btn-sm"
                onClick={() =>
                  onAskAva(
                    `Draft a concise reply to email #${selected.id} from ${selected.sender_name} ("${selected.subject}") using my notes/context and save it via save_email_draft.`
                  )
                }
              >
                <Sparkles size={13} /> Ask Ava to Draft
              </button>
            </div>

            <textarea
              className="textarea"
              placeholder="Write or refine your reply here..."
              value={draftText || selected.draft_reply || ""}
              onChange={(e) => setDraftText(e.target.value)}
            />
            <div>
              <button
                className="btn btn-sm"
                onClick={() =>
                  onUpdateEmail(selected.id, {
                    draft_reply: draftText || selected.draft_reply || "",
                  })
                }
              >
                Save Draft to SQLite
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
