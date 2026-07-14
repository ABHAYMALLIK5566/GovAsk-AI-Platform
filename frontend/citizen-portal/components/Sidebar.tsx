"use client";

import { useState } from "react";
import { SessionSummary } from "@/lib/api";
import { Button } from "@/components/ui";

export function Sidebar({
  sessions,
  activeSessionId,
  onSelect,
  onNew,
  onRename,
  onDelete,
}: {
  sessions: SessionSummary[];
  activeSessionId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
  onRename: (id: string, title: string) => void;
  onDelete: (id: string) => void;
}) {
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editValue, setEditValue] = useState("");

  return (
    <aside className="flex h-full w-64 flex-col border-r border-gray-200 bg-white dark:border-gray-800 dark:bg-gray-900">
      <div className="p-3">
        <Button onClick={onNew} className="w-full" variant="secondary">
          + New chat
        </Button>
      </div>
      <div className="flex-1 space-y-1 overflow-y-auto px-2 pb-3">
        {sessions.map((s) => (
          <div
            key={s.session_id}
            className={`group flex items-center gap-1 rounded-lg px-2 py-2 text-sm ${
              s.session_id === activeSessionId
                ? "bg-brand-50 text-brand-700 dark:bg-brand-500/10 dark:text-brand-400"
                : "text-gray-600 hover:bg-gray-100 dark:text-gray-300 dark:hover:bg-gray-800"
            }`}
          >
            {editingId === s.session_id ? (
              <input
                autoFocus
                value={editValue}
                onChange={(e) => setEditValue(e.target.value)}
                onBlur={() => {
                  onRename(s.session_id, editValue);
                  setEditingId(null);
                }}
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    onRename(s.session_id, editValue);
                    setEditingId(null);
                  }
                }}
                className="w-full rounded border border-brand-300 bg-white px-1 py-0.5 text-sm dark:bg-gray-800"
              />
            ) : (
              <>
                <button onClick={() => onSelect(s.session_id)} className="flex-1 truncate text-left">
                  {s.title || "New Chat"}
                </button>
                <button
                  onClick={() => {
                    setEditingId(s.session_id);
                    setEditValue(s.title || "");
                  }}
                  className="hidden text-xs text-gray-400 hover:text-gray-600 group-hover:block dark:hover:text-gray-200"
                  title="Rename"
                >
                  ✎
                </button>
                <button
                  onClick={() => onDelete(s.session_id)}
                  className="hidden text-xs text-gray-400 hover:text-red-600 group-hover:block"
                  title="Delete"
                >
                  ✕
                </button>
              </>
            )}
          </div>
        ))}
      </div>
    </aside>
  );
}
