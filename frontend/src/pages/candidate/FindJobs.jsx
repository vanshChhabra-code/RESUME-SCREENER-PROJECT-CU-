import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../../services/api";
import Icon from "../../components/ui/Icon";
import Badge from "../../components/ui/Badge";
import ScoreRing from "../../components/ui/ScoreRing";
import { PageLoader, EmptyState, Spinner } from "../../components/ui/Misc";

function ApplyModal({ job, resumeId, onClose, onApplied }) {
  const [stage, setStage] = useState("choose");   // choose | review
  const [tailored, setTailored] = useState(null);
  const [loading, setLoading] = useState(false);
  const [busy, setBusy] = useState(false);
  const [showOriginal, setShowOriginal] = useState(false);
  const [error, setError] = useState("");

  const startTailor = async () => {
    setLoading(true);
    setError("");
    try {
      const { data } = await api.post("/api/resumes/tailor", {
        resume_id: resumeId,
        job_id: job.id,
      });
      setTailored(data);
      setStage("review");
    } catch (e) {
      setError("Tailoring failed — you can still apply with your original resume.");
    } finally {
      setLoading(false);
    }
  };

  const submitApply = async (useTailored) => {
    setBusy(true);
    setError("");
    try {
      await api.post("/api/resumes/apply", {
        resume_id: resumeId,
        job_id: job.id,
        tailored_text: useTailored && tailored ? tailored.tailored_text : undefined,
      });
      onApplied();
      onClose();
    } catch (e) {
      setError(e.response?.data?.error || "Could not apply");
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center">
      <div className="absolute inset-0 bg-slate-900/50" onClick={busy ? undefined : onClose} />
      <div className="relative bg-white w-full sm:max-w-xl sm:rounded-2xl max-h-[92vh] overflow-y-auto animate-fade-in">
        <div className="sticky top-0 bg-white border-b border-slate-100 px-6 h-14 flex items-center justify-between">
          <h3 className="font-bold text-slate-800 truncate">Apply · {job.title}</h3>
          <button onClick={onClose} disabled={busy} className="btn-ghost btn-sm">
            <Icon name="x" className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6">
          {/* Loading state while the LLM works */}
          {loading && (
            <div className="flex flex-col items-center py-12 gap-3 text-center">
              <Spinner className="w-9 h-9" />
              <p className="font-semibold text-slate-700">
                AI is tailoring your resume to this job...
              </p>
              <p className="text-sm text-slate-400">
                Rewriting to highlight relevant experience — this can take
                10-30 seconds.
              </p>
            </div>
          )}

          {/* STAGE: choose */}
          {!loading && stage === "choose" && (
            <div className="space-y-3">
              <p className="text-sm text-slate-500">
                Give your application the best chance — let AI tailor your
                resume to this specific job, or apply as-is.
              </p>
              <button onClick={startTailor}
                className="w-full text-left rounded-xl border border-brand-200 bg-brand-50
                           p-4 hover:border-brand-400 transition">
                <div className="flex items-center gap-2">
                  <Icon name="sparkles" className="w-5 h-5 text-brand-600" />
                  <span className="font-bold text-slate-800">Tailor my resume with AI</span>
                  <Badge tone="brand" className="ml-auto">Recommended</Badge>
                </div>
                <p className="text-xs text-slate-500 mt-1.5">
                  Rewrites your resume to emphasize the experience and keywords
                  this job is looking for. You review it before applying.
                </p>
              </button>
              <button onClick={() => submitApply(false)} disabled={busy}
                className="w-full text-left rounded-xl border border-slate-200
                           p-4 hover:border-slate-300 transition">
                <div className="flex items-center gap-2">
                  <Icon name="file" className="w-5 h-5 text-slate-500" />
                  <span className="font-bold text-slate-800">Apply with my current resume</span>
                </div>
                <p className="text-xs text-slate-500 mt-1.5">
                  Submit your existing resume without changes.
                </p>
              </button>
              {error && (
                <div className="flex items-center gap-2 text-sm text-rose-600 bg-rose-50 rounded-xl px-3 py-2">
                  <Icon name="xCircle" className="w-4 h-4" /> {error}
                </div>
              )}
            </div>
          )}

          {/* STAGE: review */}
          {!loading && stage === "review" && tailored && (
            <div className="space-y-3">
              <div className="flex items-center gap-2 text-sm text-emerald-600 bg-emerald-50 rounded-xl px-3 py-2">
                <Icon name="checkCircle" className="w-4 h-4" />
                {tailored.method === "llm"
                  ? "AI tailored your resume — review it below."
                  : "Resume adjusted with a targeted summary — review below."}
              </div>

              <div>
                <p className="text-xs font-semibold text-slate-400 uppercase mb-1">
                  Tailored Resume
                </p>
                <pre className="text-xs text-slate-700 bg-slate-50 rounded-xl p-3.5
                                whitespace-pre-wrap font-sans max-h-64 overflow-y-auto
                                border border-slate-100">
                  {tailored.tailored_text}
                </pre>
              </div>

              <button onClick={() => setShowOriginal((v) => !v)}
                      className="text-xs text-brand-600 font-semibold">
                {showOriginal ? "Hide" : "Compare with"} original resume
              </button>
              {showOriginal && (
                <pre className="text-xs text-slate-500 bg-slate-50 rounded-xl p-3.5
                                whitespace-pre-wrap font-sans max-h-48 overflow-y-auto
                                border border-slate-100">
                  {tailored.original_text}
                </pre>
              )}

              {error && (
                <div className="flex items-center gap-2 text-sm text-rose-600 bg-rose-50 rounded-xl px-3 py-2">
                  <Icon name="xCircle" className="w-4 h-4" /> {error}
                </div>
              )}
              <div className="flex gap-2 pt-1">
                <button onClick={() => submitApply(false)} disabled={busy}
                        className="btn-secondary flex-1">
                  Use Original
                </button>
                <button onClick={() => submitApply(true)} disabled={busy}
                        className="btn-primary flex-1">
                  {busy ? <Spinner className="w-5 h-5" /> : "Apply with Tailored"}
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function JobCard({ rec, onApply }) {
  const job = rec.job;
  return (
    <div className="card p-5 animate-fade-in">
      <div className="flex gap-5">
        <div className="hidden sm:flex flex-col items-center shrink-0">
          <ScoreRing score={rec.score} size={84} label="match" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-3">
            <div>
              <h3 className="font-bold text-slate-800">{job.title}</h3>
              <p className="text-sm text-slate-400 flex items-center gap-1.5">
                <Icon name="building" className="w-3.5 h-3.5" />
                {job.recruiter?.company || job.recruiter?.name || "Company"}
                {job.experience_required && (
                  <span className="text-slate-300">· {job.experience_required}</span>
                )}
              </p>
            </div>
            <div className="sm:hidden">
              <Badge tone={rec.score >= 70 ? "green" : rec.score >= 40 ? "amber" : "red"}>
                {rec.score.toFixed(0)}%
              </Badge>
            </div>
          </div>

          <p className="text-sm text-slate-500 mt-2 line-clamp-2">{job.description}</p>

          <div className="mt-3 grid sm:grid-cols-2 gap-3">
            <div>
              <p className="text-xs font-semibold text-emerald-600 mb-1">
                You have ({rec.matched_skills.length})
              </p>
              <div className="flex flex-wrap gap-1">
                {rec.matched_skills.length
                  ? rec.matched_skills.map((s) => <Badge key={s} tone="green">{s}</Badge>)
                  : <span className="text-xs text-slate-400">None matched</span>}
              </div>
            </div>
            <div>
              <p className="text-xs font-semibold text-rose-500 mb-1">
                Skills to add ({rec.missing_skills.length})
              </p>
              <div className="flex flex-wrap gap-1">
                {rec.missing_skills.length
                  ? rec.missing_skills.map((s) => <Badge key={s} tone="red">{s}</Badge>)
                  : <span className="text-xs text-slate-400">You have them all!</span>}
              </div>
            </div>
          </div>

          <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
            <div className="flex items-center gap-4 text-xs text-slate-400">
              <span className="flex items-center gap-1">
                <Icon name="sparkles" className="w-3.5 h-3.5" />
                Semantic {rec.semantic_score.toFixed(0)}%
              </span>
              <span className="flex items-center gap-1">
                <Icon name="check" className="w-3.5 h-3.5" />
                Skills {rec.skill_match_score.toFixed(0)}%
              </span>
            </div>
            {rec.already_applied ? (
              <Badge tone="green">
                <Icon name="check" className="w-3.5 h-3.5" /> Applied
              </Badge>
            ) : (
              <button onClick={() => onApply(job)} className="btn-primary btn-sm">
                Apply Now
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function FindJobs() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState({ recommendations: [], resume: null });
  const [applyJob, setApplyJob] = useState(null);

  const load = async (isStale) => {
    const stale = () => (isStale ? isStale() : false);
    setLoading(true);
    try {
      const res = await api.get("/api/resumes/recommendations");
      if (!stale()) setData(res.data);
    } finally {
      if (!stale()) setLoading(false);
    }
  };

  useEffect(() => {
    let ignore = false;
    load(() => ignore);
    return () => { ignore = true; };
  }, []);

  if (loading) return <PageLoader label="Finding your best matches..." />;

  if (!data.resume) {
    return (
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">Find Jobs</h1>
        <div className="card mt-5">
          <EmptyState
            icon="file"
            title="Upload a resume to get matched"
            description="Once you upload a resume, our AI ranks every open job by how well you fit."
            action={<Link to="/app/resumes" className="btn-primary">Upload Resume</Link>}
          />
        </div>
      </div>
    );
  }

  const recs = data.recommendations;
  const topScore = recs[0]?.score || 0;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">Find Jobs</h1>
        <p className="text-sm text-slate-500 mt-0.5">
          {recs.length} jobs ranked by AI match · using{" "}
          <span className="font-medium text-slate-600">
            {data.resume.original_filename}
          </span>
        </p>
      </div>

      <div className="rounded-2xl bg-gradient-to-r from-brand-600 to-brand-500 text-white p-5 flex items-center gap-4">
        <div className="w-12 h-12 rounded-xl bg-white/15 flex items-center justify-center shrink-0">
          <Icon name="sparkles" className="w-6 h-6" />
        </div>
        <div>
          <p className="font-bold">Your top match is {topScore.toFixed(0)}%</p>
          <p className="text-sm text-brand-100">
            Jobs are ranked by semantic AI — and you can tailor your resume to
            any job before applying.
          </p>
        </div>
      </div>

      {recs.length === 0 ? (
        <div className="card">
          <EmptyState icon="briefcase" title="No jobs posted yet"
            description="Check back soon — new roles appear here automatically." />
        </div>
      ) : (
        <div className="space-y-4">
          {recs.map((rec) => (
            <JobCard key={rec.job.id} rec={rec} onApply={setApplyJob} />
          ))}
        </div>
      )}

      {applyJob && (
        <ApplyModal
          job={applyJob}
          resumeId={data.resume.id}
          onClose={() => setApplyJob(null)}
          onApplied={load}
        />
      )}
    </div>
  );
}
