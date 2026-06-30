import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import Icon from "../components/ui/Icon";
import { Spinner } from "../components/ui/Misc";

const DEMO = [
  { label: "Recruiter", email: "meera@techcorp.com", password: "pass123" },
  { label: "Candidate", email: "aarav@demo.com", password: "pass123" },
  { label: "Admin", email: "admin@demo.com", password: "admin123" },
];

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      await login(email, password);
      navigate("/app");
    } catch (err) {
      setError(err.response?.data?.error || "Login failed");
    } finally {
      setBusy(false);
    }
  };

  const useDemo = (d) => {
    setEmail(d.email);
    setPassword(d.password);
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-2">
      {/* Brand panel */}
      <div className="hidden lg:flex flex-col justify-between bg-brand-600 text-white p-12">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-white/15 flex items-center justify-center">
            <Icon name="layers" className="w-5 h-5" />
          </div>
          <span className="font-extrabold text-lg">ResumeRank</span>
        </Link>
        <div>
          <h2 className="text-3xl font-extrabold leading-tight">
            Smarter screening,<br />better matches.
          </h2>
          <p className="mt-3 text-brand-100">
            Sign in to access AI-powered resume matching, analytics and more.
          </p>
        </div>
        <p className="text-sm text-brand-200">AI Resume Screener · MCA Major Project</p>
      </div>

      {/* Form panel */}
      <div className="flex items-center justify-center p-6">
        <div className="w-full max-w-sm">
          <h1 className="text-2xl font-extrabold text-slate-900">Welcome back</h1>
          <p className="text-sm text-slate-500 mt-1">Sign in to your account</p>

          <form onSubmit={submit} className="mt-7 space-y-4">
            <div>
              <label className="label">Email</label>
              <input type="email" required value={email} className="input"
                     onChange={(e) => setEmail(e.target.value)}
                     placeholder="you@example.com" />
            </div>
            <div>
              <label className="label">Password</label>
              <input type="password" required value={password} className="input"
                     onChange={(e) => setPassword(e.target.value)}
                     placeholder="••••••••" />
            </div>
            {error && (
              <div className="flex items-center gap-2 text-sm text-rose-600 bg-rose-50 rounded-xl px-3 py-2">
                <Icon name="xCircle" className="w-4 h-4" />
                {error}
              </div>
            )}
            <button type="submit" disabled={busy} className="btn-primary w-full py-3">
              {busy ? <Spinner className="w-5 h-5" /> : "Sign In"}
            </button>
          </form>

          <div className="mt-6">
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide mb-2">
              Quick demo login
            </p>
            <div className="flex gap-2">
              {DEMO.map((d) => (
                <button key={d.label} onClick={() => useDemo(d)}
                        className="btn-secondary btn-sm flex-1">
                  {d.label}
                </button>
              ))}
            </div>
          </div>

          <p className="text-sm text-slate-500 mt-6 text-center">
            No account? <Link to="/register" className="text-brand-600 font-semibold">Register</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
