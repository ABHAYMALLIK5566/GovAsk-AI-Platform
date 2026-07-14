"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { api, UserRow, Department } from "@/lib/api";
import { AdminShell } from "@/components/AdminShell";
import { Card, Badge } from "@/components/ui";

const ROLES = ["citizen", "officer", "department_admin", "mayor", "super_admin"];
const DEPARTMENT_SCOPED_ROLES = new Set(["officer", "department_admin"]);

export default function UsersPage() {
  const { user, loading: authLoading } = useAuth();
  const [users, setUsers] = useState<UserRow[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    try {
      const [userList, deptList] = await Promise.all([api.listUsers(), api.listDepartments()]);
      setUsers(userList);
      setDepartments(deptList);
    } catch (err: any) {
      setError(err.message);
    }
  }

  useEffect(() => {
    if (authLoading || !user) return;
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authLoading, user]);

  async function handleRoleChange(uid: string, role: string) {
    await api.setUserRole(uid, role);
    await load();
  }

  async function handleDepartmentChange(uid: string, departmentId: string) {
    await api.setUserDepartment(uid, departmentId ? Number(departmentId) : null);
    await load();
  }

  async function handleToggleActive(uid: string, isActive: boolean) {
    await api.setUserActive(uid, !isActive);
    await load();
  }

  if (authLoading || !user) return null;

  if (user.role !== "super_admin") {
    return (
      <AdminShell>
        <p className="text-sm text-gray-500">Only super admins can manage users.</p>
      </AdminShell>
    );
  }

  return (
    <AdminShell>
      <h1 className="mb-6 text-lg font-semibold">User Management</h1>
      {error && <p className="mb-4 text-sm text-red-600">{error}</p>}
      <Card className="overflow-hidden">
        <table className="w-full text-sm">
          <thead className="border-b border-gray-100 bg-gray-50 text-left text-xs uppercase text-gray-400 dark:border-gray-800 dark:bg-gray-800/50">
            <tr>
              <th className="px-4 py-2">Name</th>
              <th className="px-4 py-2">Email</th>
              <th className="px-4 py-2">Role</th>
              <th className="px-4 py-2">Department</th>
              <th className="px-4 py-2">Status</th>
              <th className="px-4 py-2 text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.uid} className="border-b border-gray-50 last:border-0 dark:border-gray-800">
                <td className="px-4 py-2.5">{u.name}</td>
                <td className="px-4 py-2.5 text-gray-500">{u.email}</td>
                <td className="px-4 py-2.5">
                  <select
                    value={u.role}
                    onChange={(e) => handleRoleChange(u.uid, e.target.value)}
                    className="rounded border border-gray-300 bg-white px-2 py-1 text-xs dark:border-gray-700 dark:bg-gray-900"
                  >
                    {ROLES.map((r) => (
                      <option key={r} value={r}>
                        {r}
                      </option>
                    ))}
                  </select>
                </td>
                <td className="px-4 py-2.5">
                  {DEPARTMENT_SCOPED_ROLES.has(u.role) ? (
                    <select
                      value={u.department_id ?? ""}
                      onChange={(e) => handleDepartmentChange(u.uid, e.target.value)}
                      className="rounded border border-gray-300 bg-white px-2 py-1 text-xs dark:border-gray-700 dark:bg-gray-900"
                    >
                      <option value="">Unassigned</option>
                      {departments.map((d) => (
                        <option key={d.code} value={d.department_id}>
                          {d.name}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <span className="text-xs text-gray-400">
                      {u.role === "mayor" || u.role === "super_admin" ? "All departments" : "—"}
                    </span>
                  )}
                </td>
                <td className="px-4 py-2.5">
                  <Badge tone={u.is_active ? "green" : "gray"}>{u.is_active ? "Active" : "Disabled"}</Badge>
                </td>
                <td className="px-4 py-2.5 text-right">
                  <button onClick={() => handleToggleActive(u.uid, u.is_active)} className="text-xs text-brand-600 hover:underline">
                    {u.is_active ? "Disable" : "Enable"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </AdminShell>
  );
}
