import React from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import Icon from "../components/ui/Icon";

const FEATURES = [
  {
    icon: "sparkles",
    title: "Semantic AI Matching",
    text: "Goes beyond keywords — understands meaning using sentence embeddings, so genuinely relevant candidates rise to the top.",
  },
  {
    icon: "file",
    title: "Automatic Resume Parsing",
    text: "Extracts name, contact, skills, education and experience from any PDF resume in seconds.",
  },
  {
    icon: "bulb",
    title: "Improvement Suggestions",
    text: "Gives candidates actionable, prioritized feedback to strengthen their resume and close skill gaps.",
  },
  {
    icon: "layers",
    title: "Bulk Screening",
    text: "Recruiters drop in dozens of resumes at once and get an instantly ranked, filterable shortlist.",
  },
  {
    icon: "target",
    title: "Job Recommendations",
    text: "Candidates see every job ranked by how well they truly fit — not just by title.",
  },
  {
    icon: "chart",
    title: "Analytics Dashboard",
    text: "Score distributions, hiring funnels, skill demand and trends — all in one visual dashboard.",
  },
];

export default function Landing() {
  const { user } = useAuth();
  const ctaTo = user ? "/app" : "/register";

  return (
    <div className="min-h-screen bg-white">
      {/* Nav */}
      <header className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-brand-600 text-white flex items-center justify-center">
            <Icon name="layers" className="w-5 h-5" />
          </div>
          <span className="font-extrabold text-slate-800 text-lg">ResumeRank</span>
        </div>
        <div className="flex items-center gap-2">
          {user ? (
            <Link to="/app" className="btn-primary">Open Dashboard</Link>
          ) : (
            <>
              <Link to="/login" className="btn-ghost">Login</Link>
              <Link to="/register" className="btn-primary">Get Started</Link>
            </>
          )}
        </div>
      </header>

      {/* Hero */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-brand-50 to-white" />
        <div className="relative max-w-4xl mx-auto px-6 pt-20 pb-24 text-center">
          <span className="chip bg-brand-100 text-brand-700 mb-5">
            <Icon name="sparkles" className="w-3.5 h-3.5" />
            Powered by semantic AI
          </span>
          <h1 className="text-4xl sm:text-5xl font-extrabold text-slate-900 leading-tight">
            Match the right resume to the
            <span className="text-brand-600"> right job</span>, instantly.
          </h1>
          <p className="mt-5 text-lg text-slate-500 max-w-2xl mx-auto">
            ResumeRank uses AI embeddings to score resumes by meaning — not just
            keywords. Recruiters screen faster; candidates get honest, actionable feedback.
          </p>
          <div className="mt-8 flex items-center justify-center gap-3">
            <Link to={ctaTo} className="btn-primary text-base px-6 py-3">
              {user ? "Go to Dashboard" : "Start for Free"}
              <Icon name="chevronRight" className="w-4 h-4" />
            </Link>
            <Link to="/login" className="btn-secondary text-base px-6 py-3">
              Sign In
            </Link>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-6xl mx-auto px-6 pb-24">
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {FEATURES.map((f) => (
            <div key={f.title} className="card p-6 hover:shadow-elevated transition">
              <span className="w-11 h-11 rounded-xl bg-brand-50 text-brand-600 flex items-center justify-center">
                <Icon name={f.icon} className="w-5 h-5" />
              </span>
              <h3 className="mt-4 font-bold text-slate-800">{f.title}</h3>
              <p className="mt-1.5 text-sm text-slate-500 leading-relaxed">{f.text}</p>
            </div>
          ))}
        </div>
      </section>

      <footer className="border-t border-slate-100 py-8 text-center text-sm text-slate-400">
        ResumeRank — AI Resume Screener · MCA Major Project
      </footer>
    </div>
  );
}
