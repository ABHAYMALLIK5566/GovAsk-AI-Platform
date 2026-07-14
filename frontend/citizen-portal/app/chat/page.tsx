"use client";

import { useEffect, useRef, useState } from "react";
import { api, ChatResponse, SessionSummary, ChatHistoryRow } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { Sidebar } from "@/components/Sidebar";
import { UserBubble, AssistantStructuredBubble, AssistantHistoryBubble } from "@/components/ChatMessage";
import { ThemeToggle } from "@/components/ThemeToggle";
import { Button, Textarea, Spinner } from "@/components/ui";

type DisplayMessage =
  | { kind: "user"; text: string }
  | { kind: "assistant_live"; response: ChatResponse }
  | { kind: "assistant_history"; text: string; confidence: number | null };

export default function ChatPage() {
  const { user, loading: authLoading } = useAuth();
  const [sessions, setSessions] = useState<SessionSummary[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<DisplayMessage[]>([]);
  const [input, setInput] = useState("");
  const [departments, setDepartments] = useState<{ code: string; name: string }[]>([]);
  const [departmentCode, setDepartmentCode] = useState<string>("");
  const [sending, setSending] = useState(false);
  const [loadingSessions, setLoadingSessions] = useState(true);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (authLoading || !user) return;
    (async () => {
      const [sessionList, depts] = await Promise.all([api.listSessions(), api.listDepartments()]);
      setSessions(sessionList);
      setDepartments(depts.map((d) => ({ code: (d as any).code, name: d.name })));
      if (sessionList.length > 0) {
        await selectSession(sessionList[0].session_id);
      } else {
        await handleNewSession();
      }
      setLoadingSessions(false);
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authLoading, user]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function sendQueryDirectly(query: string, sessionId: string) {
    setSending(true);
    try {
      const response = await api.sendMessage(sessionId, query, departmentCode || undefined);
      setMessages((prev) => [...prev, { kind: "assistant_live", response }]);
      setSessions(await api.listSessions());
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          kind: "assistant_live",
          response: {
            summary: `Something went wrong: ${err.message || "please try again."}`,
            sources: [],
            confidence: 0,
            verified: false,
          },
        },
      ]);
    } finally {
      setSending(false);
    }
  }

  useEffect(() => {
    if (authLoading || !user || loadingSessions) return;
    const params = new URLSearchParams(window.location.search);
    const q = params.get("q");
    if (q) {
      window.history.replaceState({}, document.title, window.location.pathname);
      (async () => {
        let targetSessionId = activeSessionId;
        if (!targetSessionId || messages.length > 0) {
          const { session_id } = await api.createSession();
          const updated = await api.listSessions();
          setSessions(updated);
          setActiveSessionId(session_id);
          setMessages([{ kind: "user", text: q }]);
          targetSessionId = session_id;
        } else {
          setMessages([{ kind: "user", text: q }]);
        }
        await sendQueryDirectly(q, targetSessionId);
      })();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authLoading, user, loadingSessions]);

  async function selectSession(sessionId: string) {
    setActiveSessionId(sessionId);
    const history: ChatHistoryRow[] = await api.getMessages(sessionId);
    const msgs: DisplayMessage[] = [];
    for (const row of history) {
      msgs.push({ kind: "user", text: row.query });
      if (row.response) {
        msgs.push({ kind: "assistant_history", text: row.response, confidence: row.confidence_score });
      }
    }
    setMessages(msgs);
  }

  async function handleNewSession() {
    const { session_id } = await api.createSession();
    const updated = await api.listSessions();
    setSessions(updated);
    setActiveSessionId(session_id);
    setMessages([]);
  }

  async function handleRename(id: string, title: string) {
    if (!title.trim()) return;
    await api.renameSession(id, title.trim());
    setSessions(await api.listSessions());
  }

  async function handleDelete(id: string) {
    await api.deleteSession(id);
    const updated = await api.listSessions();
    setSessions(updated);
    if (id === activeSessionId) {
      if (updated.length > 0) await selectSession(updated[0].session_id);
      else await handleNewSession();
    }
  }

  async function handleSend() {
    if (!input.trim() || !activeSessionId || sending) return;
    const query = input.trim();
    setInput("");
    setMessages((prev) => [...prev, { kind: "user", text: query }]);
    setSending(true);
    try {
      const response = await api.sendMessage(activeSessionId, query, departmentCode || undefined);
      setMessages((prev) => [...prev, { kind: "assistant_live", response }]);
      setSessions(await api.listSessions());
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          kind: "assistant_live",
          response: {
            summary: `Something went wrong: ${err.message || "please try again."}`,
            sources: [],
            confidence: 0,
            verified: false,
          },
        },
      ]);
    } finally {
      setSending(false);
    }
  }

  if (authLoading || !user) return null;

  return (
    <div className="flex h-screen">
      <Sidebar
        sessions={sessions}
        activeSessionId={activeSessionId}
        onSelect={selectSession}
        onNew={handleNewSession}
        onRename={handleRename}
        onDelete={handleDelete}
      />

      <div className="flex flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-gray-200 bg-white px-4 py-3 dark:border-gray-800 dark:bg-gray-900">
          <div>
            <h1 className="text-sm font-semibold">Government AI Knowledge Platform</h1>
            <p className="text-xs text-gray-400">{user.email}</p>
          </div>
          <div className="flex items-center gap-2">
            <select
              value={departmentCode}
              onChange={(e) => setDepartmentCode(e.target.value)}
              className="rounded-lg border border-gray-300 bg-white px-2 py-1.5 text-xs dark:border-gray-700 dark:bg-gray-800"
            >
              <option value="">Auto-detect department</option>
              {departments.map((d) => (
                <option key={d.code} value={d.code}>
                  {d.name}
                </option>
              ))}
            </select>
            <ThemeToggle />
            <Button
              variant="ghost"
              onClick={async () => {
                await api.logout();
                window.location.href = "/login";
              }}
            >
              Sign out
            </Button>
          </div>
        </header>

        <main className="flex-1 space-y-4 overflow-y-auto px-4 py-6">
          {loadingSessions ? (
            <div className="flex h-full items-center justify-center text-gray-400">
              <Spinner className="h-5 w-5" />
            </div>
          ) : messages.length === 0 ? (
            <EmptyState onExample={(text) => setInput(text)} />
          ) : (
            messages.map((m, i) =>
              m.kind === "user" ? (
                <UserBubble key={i} text={m.text} />
              ) : m.kind === "assistant_live" ? (
                <AssistantStructuredBubble key={i} response={m.response} />
              ) : (
                <AssistantHistoryBubble key={i} text={m.text} confidence={m.confidence} />
              )
            )
          )}
          {sending && (
            <div className="flex justify-start">
              <div className="rounded-2xl rounded-tl-sm border border-gray-200 bg-white px-4 py-3 dark:border-gray-800 dark:bg-gray-900">
                <Spinner className="h-4 w-4 text-gray-400" />
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </main>

        <footer className="border-t border-gray-200 bg-white p-4 dark:border-gray-800 dark:bg-gray-900">
          <div className="flex items-end gap-2">
            <Textarea
              rows={1}
              value={input}
              placeholder="Ask about a government procedure, document, or service…"
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
            />
            <Button onClick={handleSend} disabled={sending || !input.trim()}>
              Send
            </Button>
          </div>
          <p className="mt-2 text-center text-xs text-gray-400">
            Answers are grounded in official government documents and may be incomplete. Verify important details with the relevant office.
          </p>
        </footer>
      </div>
    </div>
  );
}

function EmptyState({ onExample }: { onExample: (text: string) => void }) {
  const examples = [
    "What documents do I need for a citizenship certificate?",
    "How do I report online fraud to the Cyber Bureau?",
    "How do I register a birth in my municipality?",
    "Where can I get a vaccination certificate?",
  ];
  return (
    <div className="flex h-full flex-col items-center justify-center text-center">
      <h2 className="mb-2 text-lg font-semibold">How can I help you today?</h2>
      <p className="mb-6 max-w-md text-sm text-gray-500 dark:text-gray-400">
        Ask about citizenship, police services, municipal registrations, or public health — I&apos;ll answer using
        official government documents and show my sources.
      </p>
      <div className="grid max-w-lg grid-cols-1 gap-2 sm:grid-cols-2">
        {examples.map((ex) => (
          <button
            key={ex}
            onClick={() => onExample(ex)}
            className="rounded-lg border border-gray-200 bg-white px-3 py-2 text-left text-xs text-gray-600 hover:border-brand-400 dark:border-gray-800 dark:bg-gray-900 dark:text-gray-300"
          >
            {ex}
          </button>
        ))}
      </div>
    </div>
  );
}
