"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { AdminShell } from "@/components/AdminShell";
import { Card, Button, Input, Textarea } from "@/components/ui";

export default function SettingsPage() {
  const { user, loading: authLoading } = useAuth();

  // Settings State
  const [name, setName] = useState("System Administrator");
  const [confidenceThreshold, setConfidenceThreshold] = useState(0.35);
  const [responseMode, setResponseMode] = useState("balanced");
  const [severity, setSeverity] = useState("all");
  const [systemPrompt, setSystemPrompt] = useState(
    "You are GovAsk, a helpful AI assistant for government services. Answer questions based ONLY on the provided official documents."
  );
  const [modelProvider, setModelProvider] = useState("openai");

  // Status message
  const [showToast, setShowToast] = useState(false);

  // Load from localStorage on client side
  useEffect(() => {
    if (typeof window !== "undefined") {
      const storedName = localStorage.getItem("settings_name");
      const storedThreshold = localStorage.getItem("settings_confidenceThreshold");
      const storedMode = localStorage.getItem("settings_responseMode");
      const storedSeverity = localStorage.getItem("settings_severity");
      const storedPrompt = localStorage.getItem("settings_systemPrompt");
      const storedProvider = localStorage.getItem("settings_modelProvider");

      if (storedName) setName(storedName);
      if (storedThreshold) setConfidenceThreshold(parseFloat(storedThreshold));
      if (storedMode) setResponseMode(storedMode);
      if (storedSeverity) setSeverity(storedSeverity);
      if (storedPrompt) setSystemPrompt(storedPrompt);
      if (storedProvider) setModelProvider(storedProvider);
    }
  }, []);

  if (authLoading || !user) return null;

  function handleSave(e: React.FormEvent) {
    e.preventDefault();
    if (typeof window !== "undefined") {
      localStorage.setItem("settings_name", name);
      localStorage.setItem("settings_confidenceThreshold", confidenceThreshold.toString());
      localStorage.setItem("settings_responseMode", responseMode);
      localStorage.setItem("settings_severity", severity);
      localStorage.setItem("settings_systemPrompt", systemPrompt);
      localStorage.setItem("settings_modelProvider", modelProvider);
    }

    setShowToast(true);
    setTimeout(() => {
      setShowToast(false);
    }, 3000);
  }

  return (
    <AdminShell>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Settings</h1>
          <p className="text-sm text-gray-500 mt-1">Manage system configuration and platform preferences</p>
        </div>
      </div>

      {showToast && (
        <div className="fixed top-6 right-6 z-50 flex items-center gap-2 rounded-xl bg-green-500/15 border border-green-500/30 px-4 py-3 text-sm text-green-400 shadow-2xl backdrop-blur-md animate-fade-in-down">
          <svg className="h-5 w-5 text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4" />
          </svg>
          <span className="font-medium">Settings saved successfully!</span>
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-6 max-w-4xl">
        {/* Profile Settings */}
        <Card className="p-6 bg-[#06060c] border border-gray-900 dark:bg-[#06060c] dark:border-gray-900">
          <h2 className="text-base font-semibold text-white mb-4">Profile Settings</h2>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1.5 block text-xs font-medium text-gray-400 uppercase tracking-wider">Display Name</label>
              <Input
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Name"
                required
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-gray-400 uppercase tracking-wider">Email Address</label>
              <Input
                value={user.email}
                disabled
                className="opacity-60 cursor-not-allowed bg-gray-950 border-gray-800 text-gray-400"
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-gray-400 uppercase tracking-wider">Account Role</label>
              <div className="flex h-9 items-center px-3 rounded-lg border border-gray-850 bg-gray-950/50 text-sm text-gray-300 font-semibold w-full">
                {user.role === "super_admin" ? "System Administrator" : user.role}
              </div>
            </div>
          </div>
        </Card>

        {/* Platform Preferences */}
        <Card className="p-6 bg-[#06060c] border border-gray-900 dark:bg-[#06060c] dark:border-gray-900">
          <h2 className="text-base font-semibold text-white mb-4">Platform Preferences</h2>
          <div className="space-y-5">
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="block text-xs font-medium text-gray-400 uppercase tracking-wider">Default Confidence Threshold</label>
                <span className="text-sm font-semibold text-blue-400 font-mono">{(confidenceThreshold * 100).toFixed(0)}%</span>
              </div>
              <input
                type="range"
                min="0.1"
                max="0.9"
                step="0.05"
                value={confidenceThreshold}
                onChange={(e) => setConfidenceThreshold(parseFloat(e.target.value))}
                className="w-full h-2 rounded-lg bg-gray-800 appearance-none cursor-pointer accent-blue-600 focus:outline-none"
              />
              <p className="mt-1.5 text-xs text-gray-500">Responses with a confidence score below this percentage will flag a warning to system admins.</p>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1.5 block text-xs font-medium text-gray-400 uppercase tracking-wider">Response Generation Mode</label>
                <select
                  value={responseMode}
                  onChange={(e) => setResponseMode(e.target.value)}
                  className="w-full rounded-lg border border-gray-800 bg-gray-900 px-3 py-2 text-sm text-white focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
                >
                  <option value="deterministic">Deterministic (Low Temp)</option>
                  <option value="balanced">Balanced (Medium Temp)</option>
                  <option value="creative">Creative (High Temp)</option>
                </select>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-medium text-gray-400 uppercase tracking-wider">Audit Log Severity Level</label>
                <select
                  value={severity}
                  onChange={(e) => setSeverity(e.target.value)}
                  className="w-full rounded-lg border border-gray-800 bg-gray-900 px-3 py-2 text-sm text-white focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
                >
                  <option value="all">Log all events</option>
                  <option value="modifications">Log modifications only</option>
                  <option value="critical">Log critical actions only</option>
                </select>
              </div>
            </div>
          </div>
        </Card>

        {/* AI Settings */}
        <Card className="p-6 bg-[#06060c] border border-gray-900 dark:bg-[#06060c] dark:border-gray-900">
          <h2 className="text-base font-semibold text-white mb-4">AI Model Settings</h2>
          <div className="space-y-4">
            <div>
              <label className="mb-1.5 block text-xs font-medium text-gray-400 uppercase tracking-wider">Active Model Provider</label>
              <select
                value={modelProvider}
                onChange={(e) => setModelProvider(e.target.value)}
                className="w-full rounded-lg border border-gray-800 bg-gray-900 px-3 py-2 text-sm text-white focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
              >
                <option value="openai">OpenAI (GPT-4o, GPT-3.5)</option>
                <option value="anthropic">Anthropic (Claude-3.5-Sonnet)</option>
                <option value="llama">Llama 3 (Self-Hosted / Local)</option>
              </select>
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-medium text-gray-400 uppercase tracking-wider">Default System Prompt</label>
              <Textarea
                rows={4}
                value={systemPrompt}
                onChange={(e) => setSystemPrompt(e.target.value)}
                placeholder="Enter AI agent core system prompt directive..."
                required
              />
            </div>
          </div>
        </Card>

        <div className="flex justify-end gap-3 pt-2">
          <Button type="submit">Save Settings</Button>
        </div>
      </form>
    </AdminShell>
  );
}
