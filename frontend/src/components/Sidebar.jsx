import React from "react";
import {
  Calendar,
  CheckSquare,
  KeyRound,
  LayoutDashboard,
  Mail,
  RotateCcw,
  StickyNote,
} from "lucide-react";

export default function Sidebar({
  activeTab,
  onSelectTab,
  profile,
  counts,
  onOpenApiKeyModal,
  onResetDemo,
  resetting,
}) {
  const navItems = [
    { id: "briefing", label: "Executive Briefing", icon: LayoutDashboard },
    { id: "tasks", label: "Tasks & Reminders", icon: CheckSquare, badge: counts.openTasks },
    { id: "calendar", label: "Calendar", icon: Calendar, badge: counts.eventsToday },
    { id: "inbox", label: "Inbox", icon: Mail, badge: counts.unreadEmails },
    { id: "notes", label: "Notes & Contacts", icon: StickyNote },
  ];

  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">A</div>
        <div>
          <div className="brand-title">Ava Assistant</div>
          <div className="brand-sub">Executive Productivity AI</div>
        </div>
      </div>

      {profile && (
        <div className="persona-card">
          <div className="persona-name">{profile.full_name}</div>
          <div className="persona-role">
            {profile.role} · {profile.company}
          </div>
          <div className="persona-meta">Focus: {profile.focus_block}</div>
        </div>
      )}

      <nav className="nav-list">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <button
              key={item.id}
              className={`nav-btn ${activeTab === item.id ? "active" : ""}`}
              onClick={() => onSelectTab(item.id)}
            >
              <span className="nav-btn-left">
                <Icon size={16} />
                <span>{item.label}</span>
              </span>
              {typeof item.badge === "number" && item.badge > 0 && (
                <span className="nav-badge">{item.badge}</span>
              )}
            </button>
          );
        })}
      </nav>

      <div className="sidebar-footer">
        <button className="btn" onClick={onOpenApiKeyModal}>
          <KeyRound size={14} />
          Gemini API Key
        </button>
        <button className="btn" onClick={onResetDemo} disabled={resetting}>
          <RotateCcw size={14} />
          {resetting ? "Resetting..." : "Reset Demo Persona"}
        </button>
      </div>
    </aside>
  );
}
