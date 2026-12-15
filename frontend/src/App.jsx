import React, { useCallback, useEffect, useState } from "react";
import { api, getStoredApiKey, setStoredApiKey } from "./api.js";
import Sidebar from "./components/Sidebar.jsx";
import DashboardView from "./components/DashboardView.jsx";
import TasksPanel from "./components/TasksPanel.jsx";
import CalendarPanel from "./components/CalendarPanel.jsx";
import InboxPanel from "./components/InboxPanel.jsx";
import NotesContactsPanel from "./components/NotesContactsPanel.jsx";
import ChatPanel from "./components/ChatPanel.jsx";

export default function App() {
  const [activeTab, setActiveTab] = useState("briefing");
  const [health, setHealth] = useState({ gemini_configured: false, model: "gemini-2.5-flash" });
  const [profile, setProfile] = useState(null);
  const [briefing, setBriefing] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [events, setEvents] = useState([]);
  const [emails, setEmails] = useState([]);
  const [notes, setNotes] = useState([]);
  const [contacts, setContacts] = useState([]);
  const [messages, setMessages] = useState([]);
  const [sending, setSending] = useState(false);
  const [resetting, setResetting] = useState(false);
  const [showKeyModal, setShowKeyModal] = useState(false);
  const [apiKeyInput, setApiKeyInput] = useState(getStoredApiKey());

  const loadWorkspace = useCallback(async () => {
    try {
      const [h, p, b, t, c, e, n, ct, ch] = await Promise.all([
        api.health(),
        api.getProfile(),
        api.getBriefing(),
        api.listTasks("all", "all"),
        api.listCalendar(),
        api.listEmails(),
        api.listNotes(),
        api.listContacts(),
        api.getChatHistory(),
      ]);
      setHealth(h);
      setProfile(p);
      setBriefing(b);
      setTasks(t.tasks || []);
      setEvents(c.events || []);
      setEmails(e.emails || []);
      setNotes(n.notes || []);
      setContacts(ct.contacts || []);
      setMessages(ch.messages || []);
    } catch (err) {
      console.error("Failed to load workspace:", err);
    }
  }, []);

  useEffect(() => {
    loadWorkspace();
  }, [loadWorkspace]);

  const handleSendMessage = async (text) => {
    const tempUserMsg = { id: `tmp-${Date.now()}`, role: "user", content: text, tools_used: [] };
    setMessages((prev) => [...prev, tempUserMsg]);
    setSending(true);
    try {
      await api.sendChat(text);
      await loadWorkspace();
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { id: `err-${Date.now()}`, role: "assistant", content: `Error: ${err.message}`, tools_used: [] },
      ]);
    } finally {
      setSending(false);
    }
  };

  const handleClearChat = async () => {
    await api.clearChat();
    setMessages([]);
  };

  const handleResetDemo = async () => {
    setResetting(true);
    try {
      await api.resetDemo();
      await loadWorkspace();
    } finally {
      setResetting(false);
    }
  };

  const handleCreateTask = async (payload) => {
    await api.createTask(payload);
    await loadWorkspace();
  };

  const handleUpdateTaskStatus = async (id, status) => {
    await api.updateTaskStatus(id, status);
    await loadWorkspace();
  };

  const handleDeleteTask = async (id) => {
    await api.deleteTask(id);
    await loadWorkspace();
  };

  const handleCreateEvent = async (payload) => {
    const res = await api.createCalendarEvent(payload);
    await loadWorkspace();
    return res;
  };

  const handleDeleteEvent = async (id) => {
    await api.deleteCalendarEvent(id);
    await loadWorkspace();
  };

  const handleUpdateEmail = async (id, payload) => {
    await api.updateEmail(id, payload);
    await loadWorkspace();
  };

  const handleCreateNote = async (payload) => {
    await api.createNote(payload);
    await loadWorkspace();
  };

  const handleDeleteNote = async (id) => {
    await api.deleteNote(id);
    await loadWorkspace();
  };

  const saveApiKey = (e) => {
    e.preventDefault();
    setStoredApiKey(apiKeyInput);
    setShowKeyModal(false);
  };

  const hasBrowserKey = Boolean(getStoredApiKey());
  const counts = {
    openTasks: tasks.filter((t) => t.status !== "done").length,
    eventsToday: briefing?.counts?.total_events_today || 0,
    unreadEmails: emails.filter((e) => e.is_unread).length,
  };

  return (
    <div className="app-shell">
      <Sidebar
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        profile={profile}
        counts={counts}
        onOpenApiKeyModal={() => setShowKeyModal(true)}
        onResetDemo={handleResetDemo}
        resetting={resetting}
      />

      {activeTab === "briefing" && (
        <DashboardView
          briefing={briefing}
          profile={profile}
          onAskAva={handleSendMessage}
          onCompleteTask={(id) => handleUpdateTaskStatus(id, "done")}
          onNavigate={setActiveTab}
        />
      )}
      {activeTab === "tasks" && (
        <TasksPanel
          tasks={tasks}
          onCreateTask={handleCreateTask}
          onUpdateStatus={handleUpdateTaskStatus}
          onDeleteTask={handleDeleteTask}
        />
      )}
      {activeTab === "calendar" && (
        <CalendarPanel
          events={events}
          onCreateEvent={handleCreateEvent}
          onDeleteEvent={handleDeleteEvent}
        />
      )}
      {activeTab === "inbox" && (
        <InboxPanel
          emails={emails}
          onUpdateEmail={handleUpdateEmail}
          onAskAva={handleSendMessage}
        />
      )}
      {activeTab === "notes" && (
        <NotesContactsPanel
          notes={notes}
          contacts={contacts}
          onCreateNote={handleCreateNote}
          onDeleteNote={handleDeleteNote}
        />
      )}

      <ChatPanel
        messages={messages}
        sending={sending}
        geminiConfigured={health.gemini_configured || hasBrowserKey}
        modelName={health.model}
        onSendMessage={handleSendMessage}
        onClearChat={handleClearChat}
      />

      {showKeyModal && (
        <div className="modal-backdrop" onClick={() => setShowKeyModal(false)}>
          <form
            className="modal-card"
            onClick={(e) => e.stopPropagation()}
            onSubmit={saveApiKey}
          >
            <div className="card-title">Configure Gemini API Key</div>
            <p className="page-sub">
              Set <code>GEMINI_API_KEY</code> in <code>.env</code> on the backend, or paste a
              session key below (stored in your browser&apos;s localStorage and sent via header).
            </p>
            <input
              className="input"
              type="password"
              placeholder="AIza..."
              value={apiKeyInput}
              onChange={(e) => setApiKeyInput(e.target.value)}
            />
            <div className="form-row" style={{ justifyContent: "flex-end" }}>
              <button
                type="button"
                className="btn"
                onClick={() => {
                  setApiKeyInput("");
                  setStoredApiKey("");
                  setShowKeyModal(false);
                }}
              >
                Clear
              </button>
              <button type="submit" className="btn btn-primary">
                Save Key
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
