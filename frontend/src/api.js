const API_BASE = "/api";

export function getStoredApiKey() {
  return localStorage.getItem("ava_gemini_api_key") || "";
}

export function setStoredApiKey(key) {
  if (key && key.trim()) {
    localStorage.setItem("ava_gemini_api_key", key.trim());
  } else {
    localStorage.removeItem("ava_gemini_api_key");
  }
}

async function request(path, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  const storedKey = getStoredApiKey();
  if (storedKey) {
    headers["X-Gemini-Api-Key"] = storedKey;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      detail = data.detail || detail;
    } catch {
      // ignore non-json errors
    }
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  health: () => request("/health"),
  getProfile: () => request("/profile"),
  getBriefing: () => request("/briefing"),

  listTasks: (status = "all", category = "all") =>
    request(`/tasks?status=${encodeURIComponent(status)}&category=${encodeURIComponent(category)}`),
  createTask: (payload) =>
    request("/tasks", { method: "POST", body: JSON.stringify(payload) }),
  updateTaskStatus: (id, status) =>
    request(`/tasks/${id}`, { method: "PATCH", body: JSON.stringify({ status }) }),
  deleteTask: (id) => request(`/tasks/${id}`, { method: "DELETE" }),

  listCalendar: () => request("/calendar"),
  createCalendarEvent: (payload) =>
    request("/calendar", { method: "POST", body: JSON.stringify(payload) }),
  deleteCalendarEvent: (id) =>
    request(`/calendar/${id}`, { method: "DELETE" }),

  listEmails: () => request("/emails"),
  updateEmail: (id, payload) =>
    request(`/emails/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),

  listNotes: (query = "") => request(`/notes?query=${encodeURIComponent(query)}`),
  createNote: (payload) =>
    request("/notes", { method: "POST", body: JSON.stringify(payload) }),
  deleteNote: (id) => request(`/notes/${id}`, { method: "DELETE" }),

  listContacts: (query = "") =>
    request(`/contacts?query=${encodeURIComponent(query)}`),

  getChatHistory: () => request("/chat/history"),
  sendChat: (message) =>
    request("/chat", { method: "POST", body: JSON.stringify({ message }) }),
  clearChat: () => request("/chat/history", { method: "DELETE" }),

  resetDemo: () => request("/reset-demo", { method: "POST" }),
};
