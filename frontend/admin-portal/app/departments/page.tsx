"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { api, Department } from "@/lib/api";
import { AdminShell } from "@/components/AdminShell";
import { Card } from "@/components/ui";

export default function DepartmentsPage() {
  const { user, loading: authLoading } = useAuth();
  const [departments, setDepartments] = useState<Department[]>([]);
  const [servicesByDept, setServicesByDept] = useState<Record<number, { code: string; name: string }[]>>({});

  useEffect(() => {
    if (authLoading || !user) return;
    api.listDepartments().then(async (depts) => {
      setDepartments(depts);
      const entries = await Promise.all(
        depts.map(async (d) => [d.department_id, await api.listServices(d.department_id)] as const)
      );
      setServicesByDept(Object.fromEntries(entries));
    });
  }, [authLoading, user]);

  if (authLoading || !user) return null;

  return (
    <AdminShell>
      <h1 className="mb-1 text-lg font-semibold">Departments</h1>
      <p className="mb-6 text-sm text-gray-500 dark:text-gray-400">
        Adding a new department is a data change — insert a row here (and tag its documents accordingly) — not a
        code change.
      </p>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {departments.map((d) => (
          <Card key={d.code} className="p-5">
            <div className="mb-2 flex items-center justify-between">
              <h2 className="font-semibold">{d.name}</h2>
              <span className="rounded bg-gray-100 px-2 py-0.5 font-mono text-xs text-gray-500 dark:bg-gray-800">{d.code}</span>
            </div>
            <p className="mb-3 text-sm text-gray-500 dark:text-gray-400">{d.description}</p>
            {servicesByDept[d.department_id]?.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {servicesByDept[d.department_id].map((s) => (
                  <span key={s.code} className="rounded-full bg-brand-50 px-2 py-0.5 text-xs text-brand-700 dark:bg-brand-500/10 dark:text-brand-400">
                    {s.name}
                  </span>
                ))}
              </div>
            )}
          </Card>
        ))}
      </div>
    </AdminShell>
  );
}
