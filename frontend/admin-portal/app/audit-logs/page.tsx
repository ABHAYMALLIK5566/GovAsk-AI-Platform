"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { api, AuditLogRow } from "@/lib/api";
import { AdminShell } from "@/components/AdminShell";
import { Card } from "@/components/ui";

export default function AuditLogsPage() {
  const { user, loading: authLoading } = useAuth();
  const [logs, setLogs] = useState<AuditLogRow[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (authLoading || !user) return;
    api
      .getAuditLogs(200)
      .then(setLogs)
      .catch((e) => setError(e.message));
  }, [authLoading, user]);

  if (authLoading || !user) return null;

  if (user.role !== "super_admin") {
    return (
      <AdminShell>
        <p className="text-sm text-gray-500">Only super admins can view audit logs.</p>
      </AdminShell>
    );
  }

  return (
    <AdminShell>
      <h1 className="mb-6 text-lg font-semibold">Audit Logs</h1>
      {error && <p className="text-sm text-red-600">{error}</p>}
      <Card className="overflow-hidden">
        <table className="w-full text-sm">
          <thead className="border-b border-gray-100 bg-gray-50 text-left text-xs uppercase text-gray-400 dark:border-gray-800 dark:bg-gray-800/50">
            <tr>
              <th className="px-4 py-2">When</th>
              <th className="px-4 py-2">Action</th>
              <th className="px-4 py-2">Resource</th>
              <th className="px-4 py-2">User</th>
              <th className="px-4 py-2">Detail</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log) => (
              <tr key={log.log_id} className="border-b border-gray-50 last:border-0 dark:border-gray-800">
                <td className="px-4 py-2.5 text-xs text-gray-400">{new Date(log.created_at).toLocaleString()}</td>
                <td className="px-4 py-2.5 font-medium">{log.action}</td>
                <td className="px-4 py-2.5 text-gray-500">{log.resource || "—"}</td>
                <td className="px-4 py-2.5 font-mono text-xs text-gray-400">{log.uid ? log.uid.slice(0, 8) : "—"}</td>
                <td className="px-4 py-2.5 text-xs text-gray-400">
                  {Object.keys(log.detail || {}).length > 0 ? JSON.stringify(log.detail) : "—"}
                </td>
              </tr>
            ))}
            {logs.length === 0 && (
              <tr>
                <td colSpan={5} className="px-4 py-8 text-center text-sm text-gray-400">
                  No audit log entries yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </Card>
    </AdminShell>
  );
}
