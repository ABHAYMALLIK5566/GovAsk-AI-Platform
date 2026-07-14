const CONFIGURED_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "/api";
const BACKEND_PORT = process.env.NEXT_PUBLIC_BACKEND_PORT || "8080";

function resolveApiBase(): string {
  if (CONFIGURED_BASE.includes("://")) return CONFIGURED_BASE;
  if (typeof window === "undefined") return CONFIGURED_BASE;

  const { protocol, hostname, port } = window.location;
  if (port === "3000") {
    return `${protocol}//${hostname}:${BACKEND_PORT}`;
  }
  return CONFIGURED_BASE;
}

const API_BASE = resolveApiBase();

export interface ChatResponse {
  summary: string;
  department?: string | null;
  office?: string | null;
  law?: string | null;
  rule?: string | null;
  procedure?: string[] | null;
  required_documents?: string[] | null;
  government_fee?: string | null;
  timeline?: string | null;
  contact?: string | null;
  forms?: string[] | null;
  notes?: string | null;
  sources: { document_id: number; title?: string; office?: string; source_url?: string; similarity?: number }[];
  confidence: number;
  verified: boolean;
}

export interface SessionSummary {
  session_id: string;
  uid: string;
  title: string;
  last_activity: string;
  message_count: number;
  total_queries: number;
}

export interface ChatHistoryRow {
  session_id: string;
  qid: number;
  query: string;
  response: string;
  query_time: string;
  response_time: string;
  confidence_score: number | null;
}

function getTokens() {
  if (typeof window === "undefined") return { access: null, refresh: null };
  return {
    access: window.localStorage.getItem("access_token"),
    refresh: window.localStorage.getItem("refresh_token"),
  };
}

function setTokens(access: string, refresh: string) {
  window.localStorage.setItem("access_token", access);
  window.localStorage.setItem("refresh_token", refresh);
}

export function clearTokens() {
  window.localStorage.removeItem("access_token");
  window.localStorage.removeItem("refresh_token");
  window.localStorage.removeItem("user");
}

async function refreshAccessToken(): Promise<boolean> {
  const { refresh } = getTokens();
  if (!refresh) return false;
  const res = await fetch(`${API_BASE}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refresh }),
  });
  if (!res.ok) return false;
  const data = await res.json();
  setTokens(data.access_token, data.refresh_token);
  return true;
}

const UNAUTHENTICATED_PATHS = ["/auth/login", "/auth/signup", "/auth/refresh"];

async function request<T>(path: string, options: RequestInit = {}, retry = true): Promise<T> {
  const { access } = getTokens();
  const headers: Record<string, string> = {
    ...(options.body && !(options.body instanceof FormData) ? { "Content-Type": "application/json" } : {}),
    ...(access ? { Authorization: `Bearer ${access}` } : {}),
    ...(options.headers as Record<string, string>),
  };

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const isAuthEndpoint = UNAUTHENTICATED_PATHS.some((p) => path.startsWith(p));

  if (res.status === 401 && retry && !isAuthEndpoint) {
    let bodyPreview = "";
    try {
      bodyPreview = await res.clone().text();
    } catch {

    }
    console.error(
      `[auth] 401 on ${path} - attempting token refresh. If this keeps happening right after a` +
        ` successful login, the access token itself is being rejected (not just expired) - check` +
        ` that the backend's SECRET_KEY hasn't changed between when the token was issued and now` +
        ` (e.g. a container restart with a different .env), and that the request actually reached` +
        ` the backend you think it did (check the Network tab's request URL).`,
      { path, status: res.status, body: bodyPreview }
    );

    const refreshed = await refreshAccessToken();
    if (refreshed) return request<T>(path, options, false);

    console.error(`[auth] token refresh also failed for ${path} - clearing session and returning to login.`);
    clearTokens();
    if (typeof window !== "undefined") {
      window.dispatchEvent(new Event("gov-ai:session-expired"));
    }
    throw new Error("Session expired");
  }

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || JSON.stringify(body);
    } catch {

    }
    throw new Error(detail);
  }

  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  async login(email: string, password: string) {
    const data = await request<{ uid: string; email: string; role: string; access_token: string; refresh_token: string }>(
      "/auth/login",
      { method: "POST", body: JSON.stringify({ email, password }) }
    );
    setTokens(data.access_token, data.refresh_token);
    window.localStorage.setItem("user", JSON.stringify({ uid: data.uid, email: data.email, role: data.role }));
    return data;
  },

  async signup(name: string, email: string, password: string) {
    return request<{ uid: string }>("/auth/signup", {
      method: "POST",
      body: JSON.stringify({ name, email, password }),
    });
  },

  async logout() {
    const { refresh } = getTokens();
    try {
      await request("/auth/logout", { method: "POST", body: JSON.stringify({ refresh_token: refresh }) });
    } finally {
      clearTokens();
    }
  },

  listSessions: () => request<SessionSummary[]>("/session"),
  createSession: () => request<{ session_id: string }>("/session", { method: "POST" }),
  renameSession: (sessionId: string, title: string) =>
    request(`/session/${sessionId}`, { method: "PATCH", body: JSON.stringify({ title }) }),
  deleteSession: (sessionId: string) => request(`/session/${sessionId}`, { method: "DELETE" }),
  getMessages: (sessionId: string) => request<ChatHistoryRow[]>(`/session/${sessionId}/messages`),

  sendMessage: (sessionId: string, query: string, departmentCode?: string) =>
    request<ChatResponse>(`/chat/${sessionId}`, {
      method: "POST",
      body: JSON.stringify({ query, department_code: departmentCode }),
    }),

  listDepartments: () => request<{ department_id: number; code: string; name: string }[]>("/departments"),
};
