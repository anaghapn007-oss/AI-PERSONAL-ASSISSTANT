import React from "react";
import { Calendar, CheckCircle2, Mail, Sparkles, Target } from "lucide-react";

export default function DashboardView({
  briefing,
  profile,
  onAskAva,
  onCompleteTask,
  onNavigate,
}) {
  if (!briefing) {
    return <div className="workspace">Loading executive briefing...</div>;
  }

  const { counts, events_today, pending_due_or_overdue_tasks, unread_emails } = briefing;

  return (
    <div className="workspace">
      <div className="page-header">
        <div>
          <h1 className="page-title">
            Daily Briefing · {profile?.full_name || "Naveen Kumar"}
          </h1>
          <p className="page-sub">
            {briefing.date} · {profile?.location || "Coimbatore, India"} ·{" "}
            {profile?.work_hours || "09:00 - 16:20"}
          </p>
        </div>
        <button
          className="btn btn-primary"
          onClick={() =>
            onAskAva(
              "Give me a crisp executive briefing for today with my top 3 priorities and meeting prep."
            )
          }
        >
          <Sparkles size={15} />
          AI Morning Briefing
        </button>
      </div>

      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">Classes &amp; Events Today</div>
          <div className="kpi-value">{counts.meetings_today}</div>
          <div className="kpi-hint">{counts.total_events_today} total calendar blocks</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Due / Overdue Tasks</div>
          <div className="kpi-value">{counts.actionable_tasks}</div>
          <div className="kpi-hint">Require action today</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Unread Emails</div>
          <div className="kpi-value">{counts.unread_emails}</div>
          <div className="kpi-hint">College, project &amp; family</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Active Goals</div>
          <div className="kpi-value">{profile?.goals?.length || 0}</div>
          <div className="kpi-hint">AIML Project &amp; Placements</div>
        </div>
      </div>

      <div className="two-col">
        <div className="card">
          <div className="card-header">
            <h2 className="card-title">
              <Calendar size={16} /> Today&apos;s Schedule
            </h2>
            <button className="btn btn-sm" onClick={() => onNavigate("calendar")}>
              View All
            </button>
          </div>
          <div className="list-stack">
            {events_today.map((ev) => (
              <div key={ev.id} className="item-row">
                <div className="item-top">
                  <div className="item-title">{ev.title}</div>
                  <span className="badge badge-medium">{ev.event_type}</span>
                </div>
                <div className="item-meta">
                  <span>
                    {ev.start_time} – {ev.end_time}
                  </span>
                  {ev.location && <span>{ev.location}</span>}
                </div>
                {ev.notes && <div className="item-meta">{ev.notes}</div>}
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="card-title">
              <CheckCircle2 size={16} /> Priority Tasks Due
            </h2>
            <button className="btn btn-sm" onClick={() => onNavigate("tasks")}>
              Manage Tasks
            </button>
          </div>
          <div className="list-stack">
            {pending_due_or_overdue_tasks.map((t) => (
              <div key={t.id} className="item-row">
                <div className="item-top">
                  <div className="item-title">{t.title}</div>
                  <span className={`badge badge-${t.priority}`}>{t.priority}</span>
                </div>
                <div className="item-meta">
                  <span>Due: {t.due_date} {t.due_time}</span>
                  <span>Category: {t.category}</span>
                </div>
                <div>
                  <button
                    className="btn btn-sm"
                    onClick={() => onCompleteTask(t.id)}
                  >
                    Mark Done
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="two-col">
        <div className="card">
          <div className="card-header">
            <h2 className="card-title">
              <Mail size={16} /> Unread Priority Inbox
            </h2>
            <button className="btn btn-sm" onClick={() => onNavigate("inbox")}>
              Open Inbox
            </button>
          </div>
          <div className="list-stack">
            {unread_emails.map((em) => (
              <div key={em.id} className="item-row">
                <div className="item-top">
                  <div className="item-title">{em.subject}</div>
                  <span className={`badge badge-${em.priority}`}>{em.priority}</span>
                </div>
                <div className="item-meta">
                  <span>From: {em.sender_name}</span>
                  <span>{em.category}</span>
                </div>
                <div className="item-meta">{em.snippet}</div>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="card-title">
              <Target size={16} /> Active Goals & Preferences
            </h2>
          </div>
          <div className="list-stack">
            {(profile?.goals || []).map((g, idx) => (
              <div key={idx} className="item-row">
                <div className="item-title">{g}</div>
              </div>
            ))}
            {profile?.preferences && (
              <div className="item-row">
                <div className="item-title">College &amp; Study Context</div>
                <div className="item-meta">
                  <span>{profile.preferences.college}</span>
                  <span>{profile.preferences.year_semester}</span>
                </div>
                <div className="item-meta">{profile.preferences.daily_routine}</div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
