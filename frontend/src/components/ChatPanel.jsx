import React, { useEffect, useRef, useState } from "react";
import { Bot, Send, Trash2 } from "lucide-react";

const SUGGESTED_PROMPTS = [
  "Give me my daily briefing for today",
  "Show my Monday to Friday timetable",
  "Help me plan placement prep & AIML project",
  "Draft a friendly reply to Prof. Karthik Raj",
];

export default function ChatPanel({
  messages,
  sending,
  geminiConfigured,
  modelName,
  onSendMessage,
  onClearChat,
}) {
  const [input, setInput] = useState("");
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim() || sending) return;
    onSendMessage(input.trim());
    setInput("");
  };

  return (
    <section className="chat-panel">
      <div className="chat-header">
        <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
          <Bot size={18} color="#818cf8" />
          <div>
            <div style={{ fontWeight: 700, fontSize: "14px" }}>Ava · Gemini Copilot</div>
            <div style={{ fontSize: "11px", color: "#94a3b8" }}>{modelName}</div>
          </div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: "6px" }}>
          <span className={`status-pill ${geminiConfigured ? "live" : "demo"}`}>
            {geminiConfigured ? "Gemini Live" : "Demo Mode"}
          </span>
          <button
            className="btn btn-sm"
            title="Clear chat history"
            onClick={onClearChat}
          >
            <Trash2 size={13} />
          </button>
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((m, idx) => (
          <div
            key={m.id || idx}
            className={`msg-bubble ${m.role === "user" ? "msg-user" : "msg-assistant"}`}
          >
            <div>{m.content}</div>
            {m.role === "assistant" && Array.isArray(m.tools_used) && m.tools_used.length > 0 && (
              <div className="msg-tools">
                {m.tools_used.map((tool) => (
                  <span key={tool} className="badge badge-tool">
                    ⚡ {tool}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
        {sending && (
          <div className="msg-bubble msg-assistant" style={{ color: "#94a3b8" }}>
            Thinking &amp; checking SQLite tools...
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="prompt-chips">
        {SUGGESTED_PROMPTS.map((prompt) => (
          <button
            key={prompt}
            className="chip"
            disabled={sending}
            onClick={() => onSendMessage(prompt)}
          >
            {prompt}
          </button>
        ))}
      </div>

      <form className="chat-input-bar" onSubmit={handleSubmit}>
        <input
          className="input"
          placeholder="Ask Ava to plan, schedule, draft, or summarize..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={sending}
        />
        <button className="btn btn-primary" type="submit" disabled={sending || !input.trim()}>
          <Send size={15} />
        </button>
      </form>
    </section>
  );
}
