"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { api } from "@/lib/api";

export default function RegisterPage() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [done, setDone] = useState(false);
  const router = useRouter();

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await api.signup(name, email, password);
      setDone(true);
      setTimeout(() => router.replace("/login"), 1200);
    } catch (err: any) {
      setError(err.message || "Registration failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-[#030303] text-white flex flex-col font-sans">
      {/* Background glow effects */}
      <div className="absolute top-[20%] left-[-10%] w-[35rem] h-[35rem] rounded-full bg-emerald-500/10 blur-[130px] pointer-events-none" />
      <div className="absolute top-[10%] right-[-10%] w-[35rem] h-[35rem] rounded-full bg-blue-500/10 blur-[130px] pointer-events-none" />

      {/* Main Split Layout */}
      <div className="relative z-10 max-w-7xl mx-auto w-full px-6 flex-1 grid grid-cols-1 lg:grid-cols-2 gap-12 items-center py-12">
        
        {/* Left Side Banner */}
        <div className="space-y-6 text-left max-w-lg">
          <Link href="/" className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600/10 border border-blue-500/30">
              <svg className="w-6 h-6 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
              </svg>
            </div>
            <span className="text-xl font-bold tracking-tight">GovAsk</span>
          </Link>
          
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-white leading-[1.2]">
            Join the GovAsk <br />
            <span className="bg-gradient-to-r from-blue-500 via-cyan-400 to-emerald-400 bg-clip-text text-transparent">
              Platform Today
            </span>
          </h1>
          
          <p className="text-gray-400 text-base leading-relaxed">
            Get instant answers to all citizen inquiries, municipal details, and police charter documents powered by AI.
          </p>
        </div>

        {/* Right Side Register Form */}
        <div className="flex justify-center lg:justify-end">
          <div className="w-full max-w-md rounded-2xl border border-gray-800 bg-[#0d0d12]/60 backdrop-blur-md p-8 shadow-2xl space-y-6">
            <div className="space-y-1.5 text-left">
              <h2 className="text-2xl font-bold text-white">Create Account</h2>
              <p className="text-sm text-gray-400">Join to start asking queries instantly</p>
            </div>

            {done ? (
              <p className="text-sm text-green-500 font-medium text-left">Account created! Redirecting to sign in…</p>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-4 text-left">
                <div>
                  <label className="mb-2 block text-xs font-semibold text-gray-400 uppercase tracking-wider">Full Name</label>
                  <input
                    type="text"
                    required
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Your full name"
                    className="w-full rounded-xl border border-gray-850 bg-[#050508]/80 px-4 py-3.5 text-sm text-white placeholder-gray-600 focus:border-blue-500/80 focus:outline-none focus:ring-1 focus:ring-blue-500/80 transition"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-xs font-semibold text-gray-400 uppercase tracking-wider">Email Address</label>
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="your@email.com"
                    className="w-full rounded-xl border border-gray-850 bg-[#050508]/80 px-4 py-3.5 text-sm text-white placeholder-gray-600 focus:border-blue-500/80 focus:outline-none focus:ring-1 focus:ring-blue-500/80 transition"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-xs font-semibold text-gray-400 uppercase tracking-wider">Password</label>
                  <div className="relative">
                    <input
                      type={showPassword ? "text" : "password"}
                      required
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      placeholder="At least 8 characters"
                      className="w-full rounded-xl border border-gray-850 bg-[#050508]/80 pl-4 pr-12 py-3.5 text-sm text-white placeholder-gray-600 focus:border-blue-500/80 focus:outline-none focus:ring-1 focus:ring-blue-500/80 transition"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute inset-y-0 right-0 flex items-center pr-4 text-gray-500 hover:text-white"
                    >
                      {showPassword ? (
                        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                          <path strokeLinecap="round" strokeLinejoin="round" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.542-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l18 18" />
                        </svg>
                      ) : (
                        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                          <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                          <path strokeLinecap="round" strokeLinejoin="round" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                        </svg>
                      )}
                    </button>
                  </div>
                  <p className="mt-1.5 text-[10px] text-gray-500 leading-normal">
                    Must include uppercase, lowercase, a number, and a special character.
                  </p>
                </div>

                {error && <p className="text-xs text-red-500 font-medium">{error}</p>}

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full rounded-xl bg-blue-600 py-3.5 text-sm font-semibold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-500 hover:shadow-blue-500/30 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? "Creating Account…" : "Sign Up"}
                </button>
              </form>
            )}

            <div className="pt-2 text-center text-sm">
              <span className="text-gray-400">Already have an account? </span>
              <Link href="/login" className="font-semibold text-blue-500 hover:underline">
                Sign in
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Footer / Watermark */}
      <footer className="relative z-10 py-6">
        <div className="max-w-7xl mx-auto w-full px-6 flex items-center justify-end">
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
