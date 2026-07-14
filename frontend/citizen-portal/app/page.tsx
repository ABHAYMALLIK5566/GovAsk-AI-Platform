"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Department {
  department_id: number;
  code: string;
  name: string;
  description?: string;
}

export default function LandingPage() {
  const { user } = useAuth();
  const router = useRouter();
  const [departments, setDepartments] = useState<Department[]>([]);

  useEffect(() => {
    api.listDepartments()
      .then(setDepartments)
      .catch((err) => console.error("Error loading departments:", err));
  }, []);

  const prompts = [
    "How do I apply for citizenship?",
    "What documents are needed for passport?",
    "How to report cybercrime?",
  ];

  function getDepartmentIcon(code: string) {
    const baseClass = "w-6 h-6 text-blue-400";
    if (code.toLowerCase().includes("citizen") || code.toLowerCase().includes("home")) {
      return (
        <svg className={baseClass} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
        </svg>
      );
    }
    if (code.toLowerCase().includes("cyber") || code.toLowerCase().includes("police") || code.toLowerCase().includes("security")) {
      return (
        <svg className={baseClass} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
        </svg>
      );
    }
    if (code.toLowerCase().includes("health") || code.toLowerCase().includes("medical")) {
      return (
        <svg className={baseClass} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
        </svg>
      );
    }
    return (
      <svg className={baseClass} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
      </svg>
    );
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-[#030303] text-white flex flex-col font-sans">
      <div className="absolute top-[20%] left-[-10%] w-[35rem] h-[35rem] rounded-full bg-emerald-500/10 blur-[130px] pointer-events-none" />
      <div className="absolute top-[10%] right-[-10%] w-[35rem] h-[35rem] rounded-full bg-blue-500/10 blur-[130px] pointer-events-none" />

      <header className="relative z-10 max-w-7xl mx-auto w-full px-6 py-6 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600/10 border border-blue-500/30">
            <svg className="w-6 h-6 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
            </svg>
          </div>
          <span className="text-xl font-bold tracking-tight">GovAsk</span>
        </Link>
        <div className="flex items-center gap-6">
          {user ? (
            <>
              <span className="text-sm text-gray-400">{user.email}</span>
              <Link
                href="/chat"
                className="rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-500 hover:shadow-blue-500/30"
              >
                Go to Chat
              </Link>
            </>
          ) : (
            <>
              <Link href="/login" className="text-sm font-medium text-gray-300 hover:text-white transition">
                Login
              </Link>
              <Link
                href="/register"
                className="rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-500 hover:shadow-blue-500/30"
              >
                Get Started
              </Link>
            </>
          )}
        </div>
      </header>

      <main className="relative z-10 max-w-7xl mx-auto w-full px-6 flex-1 flex flex-col justify-center py-16 md:py-24">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-8 items-center">
          <div className="space-y-8 text-left">
            <h1 className="text-5xl md:text-6xl font-extrabold tracking-tight text-white leading-[1.15]">
              Access Government <br />
              <span className="bg-gradient-to-r from-blue-500 via-cyan-400 to-emerald-400 bg-clip-text text-transparent">
                Information Instantly
              </span>
            </h1>
            <p className="text-gray-400 text-lg max-w-lg leading-relaxed">
              Ask questions about government services, procedures, and requirements. Get accurate answers powered by AI, sourced from official documents.
            </p>
            <div className="flex items-center gap-4 pt-2">
              <Link
                href={user ? "/chat" : "/login"}
                className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-6 py-3.5 text-sm font-semibold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-500 hover:shadow-blue-500/30"
              >
                Start Asking Questions
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                </svg>
              </Link>
              <a
                href="#departments"
                className="rounded-xl border border-gray-800 bg-[#0d0d12]/50 backdrop-blur-sm px-6 py-3.5 text-sm font-semibold text-gray-300 hover:text-white hover:border-gray-700 transition"
              >
                Learn More
              </a>
            </div>
          </div>

          <div className="flex justify-center lg:justify-end">
            <div className="w-full max-w-md rounded-2xl border border-gray-800/80 bg-slate-900/40 backdrop-blur-md p-6 shadow-2xl">
              <div className="flex items-center gap-3 mb-6">
                <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-500/10 text-blue-400 border border-blue-500/20">
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                </div>
                <span className="text-sm font-medium text-gray-400">Ask anything</span>
              </div>
              <div className="space-y-3">
                {prompts.map((p, idx) => (
                  <button
                    key={idx}
                    onClick={() => router.push(`/chat?q=${encodeURIComponent(p)}`)}
                    className="w-full rounded-xl border border-gray-800/80 bg-[#0d0d12]/40 px-4 py-4 text-left text-sm text-gray-300 hover:border-blue-500/30 hover:bg-[#12121a]/60 hover:text-white transition group"
                  >
                    <span className="group-hover:translate-x-1 inline-block transition duration-200">
                      &ldquo;{p}&rdquo;
                    </span>
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        <section id="departments" className="pt-24 md:pt-32">
          <div className="text-center space-y-3 mb-12">
            <h2 className="text-3xl font-bold tracking-tight text-white">Supported Departments</h2>
            <p className="text-gray-400 text-sm">Get information from these government departments</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {departments.map((dept) => (
              <div
                key={dept.department_id}
                className="flex items-start gap-4 rounded-xl border border-gray-800 bg-slate-900/20 hover:bg-slate-900/40 p-5 hover:border-gray-700 transition"
              >
                <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-blue-500/10 text-blue-400 border border-blue-500/20 shadow-inner">
                  {getDepartmentIcon(dept.code)}
                </div>
                <div className="space-y-1.5 text-left">
                  <h3 className="text-sm font-semibold text-white">{dept.name}</h3>
                  <p className="text-xs text-gray-400 line-clamp-2 leading-relaxed">
                    {dept.description || `Access forms, requirements and guides regarding ${dept.name} operations.`}
                  </p>
                </div>
              </div>
            ))}
            {departments.length === 0 && (
              <div className="col-span-full py-12 text-center text-sm text-gray-500">
                Loading supported departments...
              </div>
            )}
          </div>
        </section>
      </main>

      <footer className="relative z-10 border-t border-gray-900 bg-[#030303]/80 py-6">
        <div className="max-w-7xl mx-auto w-full px-6 flex flex-col md:flex-row items-center justify-between gap-4">
          <p className="text-xs text-gray-500">
            &copy; {new Date().getFullYear()} GovAsk. All rights reserved.
          </p>
          <div className="flex items-center gap-2 text-xs text-gray-500">
            <svg className="w-4 h-4 text-emerald-400" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z" />
            </svg>
            <span>Made with Emergent</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
