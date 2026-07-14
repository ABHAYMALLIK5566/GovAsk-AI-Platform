const CONFIGURED_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "/api";
const BACKEND_PORT = process.env.NEXT_PUBLIC_BACKEND_PORT || "8080";

function resolveApiBase(): string {
  if (CONFIGURED_BASE.includes("://")) return CONFIGURED_BASE;
  if (typeof window === "undefined") return CONFIGURED_BASE;

  const { protocol, hostname, port } = window.location;
  if (port === "3001") {
    return `${protocol}//${hostname}:${BACKEND_PORT}`;
  }
  return CONFIGURED_BASE;
}

const API_BASE = resolveApiBase();

export interface Department {
  department_id: number;
  code: string;
  name: string;
  description: string;
}

export interface DocumentRow {
  document_id: number;
  filename: string;
  department_id: number;
  service_id: number | null;
  document_type: string | null;
  title: string | null;
  approval_status: "pending" | "approved" | "rejected" | "archived";
  version: string;
  effective_date: string | null;
  chunk_count: number;
  uploaded_at: string;
}

export interface UserRow {
  uid: string;
  name: string;
  email: string;
  role: string;
  department_id: number | null;
  is_active: boolean;
  created_at: string;
}

export interface AuditLogRow {
  log_id: number;
  uid: string | null;
  action: string;
  resource: string | null;
  detail: Record<string, unknown>;
  created_at: string;
}

export interface AnalyticsOverview {
  total_documents: number;
  approved_documents: number;
  total_queries: number;
  avg_confidence: number;
  low_confidence_responses: number;
  total_responses: number;
  queries_by_department: { department: string; query_count: number }[];
  total_users: number;
  total_sessions: number;
  total_departments: number;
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

  async logout() {
    const { refresh } = getTokens();
    try {
      await request("/auth/logout", { method: "POST", body: JSON.stringify({ refresh_token: refresh }) });
    } finally {
      clearTokens();
    }
  },

  listDepartments: () => request<Department[]>("/departments"),
  listServices: (departmentId: number) => request<{ service_id: number; code: string; name: string }[]>(`/departments/${departmentId}/services`),

  listDocuments: (params?: { department_code?: string; approval_status?: string }) => {
    const qs = new URLSearchParams();
    if (params?.department_code) qs.set("department_code", params.department_code);
    if (params?.approval_status) qs.set("approval_status", params.approval_status);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<DocumentRow[]>(`/documents${suffix}`);
  },

  uploadDocument: (form: FormData) =>
    request<{ document_id: number; chunk_count: number; approval_status: string }>("/documents/upload", {
      method: "POST",
      body: form,
    }),

  setDocumentApproval: (documentId: number, status: string) =>
    request(`/documents/${documentId}/approval`, { method: "PUT", body: JSON.stringify({ status }) }),

  deleteDocument: (documentId: number) => request(`/documents/${documentId}`, { method: "DELETE" }),

  listUsers: (params?: { role?: string; department_code?: string }) => {
    const qs = new URLSearchParams();
    if (params?.role) qs.set("role", params.role);
    if (params?.department_code) qs.set("department_code", params.department_code);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<UserRow[]>(`/admin/users${suffix}`);
  },

  setUserRole: (uid: string, role: string) => request(`/auth/admin/users/${uid}/role`, { method: "PUT", body: JSON.stringify({ role }) }),
  setUserDepartment: (uid: string, departmentId: number | null) =>
    request(`/auth/admin/users/${uid}/department${departmentId != null ? `?department_id=${departmentId}` : ""}`, { method: "PUT" }),
  setUserActive: (uid: string, isActive: boolean) =>
    request(`/admin/users/${uid}/active?is_active=${isActive}`, { method: "PUT" }),

  getAuditLogs: (limit = 100) => request<AuditLogRow[]>(`/admin/audit-logs?limit=${limit}`),
  getAnalytics: (departmentCode?: string) =>
    request<AnalyticsOverview>(`/admin/analytics${departmentCode ? `?department_code=${departmentCode}` : ""}`),
};
