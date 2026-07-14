"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/lib/auth-context";
import { api, AnalyticsOverview } from "@/lib/api";
import { AdminShell } from "@/components/AdminShell";
import { Card, Spinner } from "@/components/ui";

const UsersIcon = (
  <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
  </svg>
);

const DocumentIcon = (
  <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
  </svg>
);

const MessageIcon = (
  <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
  </svg>
);

const BuildingIcon = (
  <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
  </svg>
);

export default function DashboardPage() {
  const { user, loading: authLoading } = useAuth();
  const [data, setData] = useState<AnalyticsOverview | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (authLoading || !user) return;
    api
      .getAnalytics()
      .then(setData)
      .catch((e) => setError(e.message));
  }, [authLoading, user]);

  if (authLoading || !user) return null;

  return (
    <AdminShell>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white tracking-tight">Dashboard</h1>
        <p className="text-sm text-gray-500 mt-1">Overview of your platform</p>
      </div>

      {error && <p className="mb-6 text-sm text-red-500">{error}</p>}

      {!data ? (
        <div className="flex h-40 items-center justify-center">
          <Spinner className="h-8 w-8 text-blue-500" />
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              label="Total Users"
              value={data.total_users}
              icon={UsersIcon}
              iconBg="bg-sky-500"
            />
            <StatCard
              label="Total Documents"
              value={data.total_documents}
              icon={DocumentIcon}
              iconBg="bg-fuchsia-500"
            />
            <StatCard
              label="Conversations"
              value={data.total_sessions}
              icon={MessageIcon}
              iconBg="bg-emerald-500"
            />
            <StatCard
              label="Departments"
              value={data.total_departments}
              icon={BuildingIcon}
              iconBg="bg-orange-500"
            />
          </div>

          <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
            {/* System Status */}
            <Card className="p-6 bg-[#06060c] border border-gray-900 dark:bg-[#06060c] dark:border-gray-900">
              <h2 className="text-base font-semibold text-white mb-6">System Status</h2>
              <div className="space-y-4">
                <div className="flex items-center justify-between border-b border-gray-950 pb-3">
                  <span className="text-sm text-gray-400">Platform Status</span>
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-green-500/10 px-2.5 py-0.5 text-xs font-semibold text-green-400 border border-green-500/20">
                    <span className="h-1.5 w-1.5 rounded-full bg-green-500"></span>
                    Active
                  </span>
                </div>
                <div className="flex items-center justify-between border-b border-gray-950 pb-3">
                  <span className="text-sm text-gray-400">AI Model</span>
                  <span className="text-sm font-mono text-white">GPT-5.4</span>
                </div>
                <div className="flex items-center justify-between border-b border-gray-950 pb-3">
                  <span className="text-sm text-gray-400">Embedding Model</span>
                  <span className="text-sm font-mono text-white">text-embedding-3-small</span>
                </div>
                <div className="flex items-center justify-between pb-1">
                  <span className="text-sm text-gray-400">Active Users Today</span>
                  <span className="text-sm font-medium text-white">{data.total_users}</span>
                </div>
              </div>
            </Card>

            {/* Quick Actions */}
            <Card className="p-6 bg-[#06060c] border border-gray-900 dark:bg-[#06060c] dark:border-gray-900">
              <h2 className="text-base font-semibold text-white mb-6">Quick Actions</h2>
              <div className="space-y-3">
                <QuickActionLink
                  href="/documents"
                  title="Upload Document"
                  description="Add new government documents"
                />
                <QuickActionLink
                  href="/users"
                  title="Manage Users"
                  description="View and manage user accounts"
                />
                <QuickActionLink
                  href="/audit-logs"
                  title="View Audit Logs"
                  description="Monitor system activities"
                />
              </div>
            </Card>
          </div>
        </>
      )}
    </AdminShell>
  );
}

function StatCard({
  label,
  value,
  icon,
  iconBg,
}: {
  label: string;
  value: string | number;
  icon: React.ReactNode;
  iconBg: string;
}) {
  return (
    <Card className="p-6 bg-[#06060c] border border-gray-900 dark:bg-[#06060c] dark:border-gray-900 flex flex-col justify-between">
      <div className={`flex h-10 w-10 items-center justify-center rounded-xl ${iconBg} mb-4`}>
        {icon}
      </div>
      <div>
        <p className="text-3xl font-bold text-white tracking-tight">{value}</p>
        <p className="mt-1 text-xs text-gray-500 font-medium">{label}</p>
      </div>
    </Card>
  );
}

function QuickActionLink({
  href,
  title,
  description,
}: {
  href: string;
  title: string;
  description: string;
}) {
  return (
    <Link
      href={href}
      className="block p-4 rounded-xl border border-gray-900 bg-[#0c0c14] hover:bg-[#121220] hover:border-gray-800 transition duration-150 group"
    >
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-medium text-white group-hover:text-blue-400 transition">
            {title}
          </h3>
          <p className="mt-1 text-xs text-gray-400">{description}</p>
        </div>
        <svg className="w-5 h-5 text-gray-500 group-hover:text-blue-400 transition" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
        </svg>
      </div>
    </Link>
  );
}
