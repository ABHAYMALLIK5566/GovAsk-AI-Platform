"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { api, Department, DocumentRow } from "@/lib/api";
import { AdminShell } from "@/components/AdminShell";
import { Button, Input, Card, Badge } from "@/components/ui";

export default function DocumentsPage() {
  const { user, loading: authLoading } = useAuth();
  const [departments, setDepartments] = useState<Department[]>([]);
  const [documents, setDocuments] = useState<DocumentRow[]>([]);
  const [filterDept, setFilterDept] = useState("");
  const [filterStatus, setFilterStatus] = useState("");
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showUpload, setShowUpload] = useState(false);

  async function loadDocuments() {
    const docs = await api.listDocuments({
      department_code: filterDept || undefined,
      approval_status: filterStatus || undefined,
    });
    setDocuments(docs);
  }

  useEffect(() => {
    if (authLoading || !user) return;
    api.listDepartments().then(setDepartments);
  }, [authLoading, user]);

  useEffect(() => {
    if (authLoading || !user) return;
    loadDocuments();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authLoading, user, filterDept, filterStatus]);

  async function handleUpload(formData: FormData) {
    setUploading(true);
    setError(null);
    try {
      await api.uploadDocument(formData);
      setShowUpload(false);
      await loadDocuments();
    } catch (err: any) {
      setError(err.message || "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  async function handleApproval(id: number, status: string) {
    await api.setDocumentApproval(id, status);
    await loadDocuments();
  }

  async function handleDelete(id: number) {
    if (!confirm("Delete this document and all its chunks?")) return;
    await api.deleteDocument(id);
    await loadDocuments();
  }

  if (authLoading || !user) return null;

  return (
    <AdminShell>
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-lg font-semibold">Knowledge Base Documents</h1>
        <Button onClick={() => setShowUpload((v) => !v)}>{showUpload ? "Cancel" : "+ Upload document"}</Button>
      </div>

      {showUpload && (
        <UploadForm departments={departments} onSubmit={handleUpload} uploading={uploading} error={error} />
      )}

      <div className="mb-4 mt-6 flex gap-3">
        <select
          value={filterDept}
          onChange={(e) => setFilterDept(e.target.value)}
          className="rounded-lg border border-gray-300 bg-white px-2 py-1.5 text-sm dark:border-gray-700 dark:bg-gray-900"
        >
          <option value="">All departments</option>
          {departments.map((d) => (
            <option key={d.code} value={d.code}>
              {d.name}
            </option>
          ))}
        </select>
        <select
          value={filterStatus}
          onChange={(e) => setFilterStatus(e.target.value)}
          className="rounded-lg border border-gray-300 bg-white px-2 py-1.5 text-sm dark:border-gray-700 dark:bg-gray-900"
        >
          <option value="">All statuses</option>
          <option value="pending">Pending</option>
          <option value="approved">Approved</option>
          <option value="rejected">Rejected</option>
          <option value="archived">Archived</option>
        </select>
      </div>

      <Card className="overflow-hidden">
        <table className="w-full text-sm">
          <thead className="border-b border-gray-100 bg-gray-50 text-left text-xs uppercase text-gray-400 dark:border-gray-800 dark:bg-gray-800/50">
            <tr>
              <th className="px-4 py-2">Filename</th>
              <th className="px-4 py-2">Chunks</th>
              <th className="px-4 py-2">Status</th>
              <th className="px-4 py-2">Uploaded</th>
              <th className="px-4 py-2 text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            {documents.map((doc) => (
              <tr key={doc.document_id} className="border-b border-gray-50 last:border-0 dark:border-gray-800">
                <td className="px-4 py-2.5">
                  <p className="font-medium">{doc.title || doc.filename}</p>
                  <p className="text-xs text-gray-400">{doc.filename}</p>
                </td>
                <td className="px-4 py-2.5">{doc.chunk_count}</td>
                <td className="px-4 py-2.5">
                  <StatusBadge status={doc.approval_status} />
                </td>
                <td className="px-4 py-2.5 text-xs text-gray-400">{new Date(doc.uploaded_at).toLocaleDateString()}</td>
                <td className="px-4 py-2.5 text-right">
                  <div className="flex justify-end gap-2">
                    {doc.approval_status !== "approved" && (
                      <button onClick={() => handleApproval(doc.document_id, "approved")} className="text-xs text-green-600 hover:underline">
                        Approve
                      </button>
                    )}
                    {doc.approval_status !== "rejected" && (
                      <button onClick={() => handleApproval(doc.document_id, "rejected")} className="text-xs text-amber-600 hover:underline">
                        Reject
                      </button>
                    )}
                    <button onClick={() => handleDelete(doc.document_id)} className="text-xs text-red-600 hover:underline">
                      Delete
                    </button>
                  </div>
                </td>
              </tr>
            ))}
            {documents.length === 0 && (
              <tr>
                <td colSpan={5} className="px-4 py-8 text-center text-sm text-gray-400">
                  No documents found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </Card>
    </AdminShell>
  );
}

function StatusBadge({ status }: { status: string }) {
  const tone = status === "approved" ? "green" : status === "rejected" ? "red" : status === "archived" ? "gray" : "amber";
  return <Badge tone={tone as any}>{status}</Badge>;
}

function UploadForm({
  departments,
  onSubmit,
  uploading,
  error,
}: {
  departments: Department[];
  onSubmit: (formData: FormData) => void;
  uploading: boolean;
  error: string | null;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [departmentCode, setDepartmentCode] = useState("");
  const [title, setTitle] = useState("");
  const [documentType, setDocumentType] = useState("");
  const [law, setLaw] = useState("");
  const [rule, setRule] = useState("");
  const [fee, setFee] = useState("");
  const [timeline, setTimeline] = useState("");
  const [office, setOffice] = useState("");
  const [contact, setContact] = useState("");

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!file || !departmentCode) return;
    const formData = new FormData();
    formData.append("file", file);
    formData.append("department_code", departmentCode);
    if (title) formData.append("title", title);
    if (documentType) formData.append("document_type", documentType);
    if (law) formData.append("law", law);
    if (rule) formData.append("rule", rule);
    if (fee) formData.append("government_fee", fee);
    if (timeline) formData.append("timeline", timeline);
    if (office) formData.append("office", office);
    if (contact) formData.append("contact", contact);
    onSubmit(formData);
  }

  return (
    <Card className="mb-6 p-5">
      <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div className="sm:col-span-2">
          <label className="mb-1 block text-sm font-medium">File (PDF, DOCX, TXT, HTML, or image)</label>
          <input
            type="file"
            required
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="block w-full text-sm text-gray-600 file:mr-3 file:rounded-lg file:border-0 file:bg-brand-600 file:px-3 file:py-2 file:text-sm file:font-medium file:text-white dark:text-gray-300"
          />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">Department</label>
          <select
            required
            value={departmentCode}
            onChange={(e) => setDepartmentCode(e.target.value)}
            className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm dark:border-gray-700 dark:bg-gray-900"
          >
            <option value="">Select a department</option>
            {departments.map((d) => (
              <option key={d.code} value={d.code}>
                {d.name}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">Title</label>
          <Input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Citizenship Certificate Procedure" />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">Document type</label>
          <Input value={documentType} onChange={(e) => setDocumentType(e.target.value)} placeholder="Citizen charter, Act, SOP…" />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">Law</label>
          <Input value={law} onChange={(e) => setLaw(e.target.value)} placeholder="Citizenship Act 2020" />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">Rule / Section</label>
          <Input value={rule} onChange={(e) => setRule(e.target.value)} />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">Government fee</label>
          <Input value={fee} onChange={(e) => setFee(e.target.value)} placeholder="NPR 100" />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">Timeline</label>
          <Input value={timeline} onChange={(e) => setTimeline(e.target.value)} placeholder="3 working days" />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">Office</label>
          <Input value={office} onChange={(e) => setOffice(e.target.value)} placeholder="DAO Kathmandu" />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">Contact</label>
          <Input value={contact} onChange={(e) => setContact(e.target.value)} placeholder="01-XXXXXXX" />
        </div>
        {error && <p className="text-sm text-red-600 sm:col-span-2">{error}</p>}
        <div className="sm:col-span-2">
          <Button type="submit" disabled={uploading || !file || !departmentCode}>
            {uploading ? "Uploading…" : "Upload"}
          </Button>
        </div>
      </form>
    </Card>
  );
}
