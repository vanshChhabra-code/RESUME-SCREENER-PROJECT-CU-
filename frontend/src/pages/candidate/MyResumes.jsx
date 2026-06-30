import React, { useEffect, useRef, useState } from "react";
import api from "../../services/api";
import Icon from "../../components/ui/Icon";
import Badge from "../../components/ui/Badge";
import ScoreRing from "../../components/ui/ScoreRing";
import { PageLoader, EmptyState, Spinner, ProgressBar } from "../../components/ui/Misc";

const SEVERITY = {
  high: { tone: "border-rose-400 bg-rose-50", label: "High", text: "text-rose-600" },
  medium: { tone: "border-amber-400 bg-amber-50", label: "Medium", text: "text-amber-600" },
  low: { tone: "border-sky-400 bg-sky-50", label: "Low", text: "text-sky-600" },
};

const RATING_TONE = {
  Excellent: "text-emerald-600",
  Good: "text-brand-600",
  Fair: "text-amber-600",
  "Needs Work": "text-rose-600",
};

function catTone(ratio) {
  return ratio >= 0.8 ? "green" : ratio >= 0.5 ? "amber" : "red";
}

function AtsReportModal({ resumeId, onClose }) {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState(null);

  useEffect(() => {
    let ignore = false;
    api.get(`/api/resumes/${resumeId}/insights`)
      .then((res) => { if (!ignore) setData(res.data); })
      .finally(() => { if (!ignore) setLoading(false); });
    return () => { ignore = true; };
  }, [resumeId]);

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center">
      <div className="absolute inset-0 bg-slate-900/50" onClick={onClose} />
      <div className="relative bg-slate-50 w-full sm:max-w-2xl sm:rounded-2xl max-h-[92vh] overflow-y-auto animate-fade-in">
        <div className="sticky top-0 bg-white border-b border-slate-100 px-6 h-14 flex items-center justify-between">
          <h3 className="font-bold text-slate-800 flex items-center gap-2">
            <Icon name="target" className="w-5 h-5 text-brand-600" /> ATS Report
          </h3>
          <button onClick={onClose} className="btn-ghost btn-sm">
            <Icon name="x" className="w-5 h-5" />
          </button>
        </div>

        {loading || !data ? (
          <PageLoader label="Analyzing your resume..." />
        ) : (
          <div className="p-6 space-y-5">
            {/* Score header */}
            <div className="card p-5 flex items-center gap-5">
              <ScoreRing score={data.ats.ats_score} size={104} label="ATS" />
              <div className="min-w-0">
                <p className={`text-lg font-extrabold ${RATING_TONE[data.ats.rating]}`}>
                  {data.ats.rating}
                </p>
                <p className="font-semibold text-slate-800">
                  {data.parsed.full_name || "Name not detected"}
                </p>
                <div className="mt-1 space-y-0.5 text-sm text-slate-500">
                  {data.parsed.email && (
                    <p className="flex items-center gap-1.5">
                      <Icon name="mail" className="w-3.5 h-3.5" /> {data.parsed.email}
                    </p>
                  )}
                  <p className="flex items-center gap-1.5">
                    <Icon name="clock" className="w-3.5 h-3.5" />
                    {data.parsed.experience_years} yrs · {data.parsed.word_count} words
                  </p>
                </div>
              </div>
            </div>

            {/* Category breakdown */}
            <div className="card p-5">
              <p className="text-sm font-bold text-slate-700 mb-3">Score Breakdown</p>
              <div className="space-y-3">
                {data.ats.categories.map((c) => {
                  const ratio = c.score / c.max;
                  return (
                    <div key={c.name}>
                      <div className="flex justify-between text-xs mb-1">
                        <span className="font-medium text-slate-600">{c.name}</span>
                        <span className="font-bold text-slate-700">{c.score}/{c.max}</span>
                      </div>
                      <ProgressBar value={ratio * 100} tone={catTone(ratio)} />
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Sections */}
            <div className="card p-5">
              <p className="text-sm font-bold text-slate-700 mb-2">Resume Sections</p>
              <div className="flex flex-wrap gap-1.5">
                {data.ats.sections.present.map((s) => (
                  <Badge key={s} tone="green" className="capitalize">
                    <Icon name="check" className="w-3 h-3" /> {s}
                  </Badge>
                ))}
                {data.ats.sections.missing.map((s) => (
                  <Badge key={s} tone="red" className="capitalize">
                    <Icon name="x" className="w-3 h-3" /> {s}
                  </Badge>
                ))}
              </div>
            </div>

            {/* Missing keywords (job context) */}
            {data.ats.missing_keywords.length > 0 && (
              <div className="card p-5">
                <p className="text-sm font-bold text-slate-700 mb-2">
                  Missing Keywords for This Job
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {data.ats.missing_keywords.map((k) => (
                    <Badge key={k} tone="red">{k}</Badge>
                  ))}
                </div>
              </div>
            )}

            {/* Keyword replacements */}
            {data.ats.keyword_replacements.length > 0 && (
              <div className="card p-5">
                <p className="text-sm font-bold text-slate-700 mb-2">
                  Weak Phrases to Replace
                </p>
                <div className="space-y-2">
                  {data.ats.keyword_replacements.map((r, i) => (
                    <div key={i} className="flex items-center gap-2 text-sm">
                      <span className="line-through text-rose-500">{r.found}</span>
                      <Icon name="chevronRight" className="w-3.5 h-3.5 text-slate-300" />
                      <span className="text-emerald-600 font-medium">{r.suggestion}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Strengths */}
            {data.ats.strengths.length > 0 && (
              <div className="card p-5">
                <p className="text-sm font-bold text-slate-700 mb-2 flex items-center gap-1.5">
                  <Icon name="checkCircle" className="w-4 h-4 text-emerald-500" /> Strengths
                </p>
                <ul className="space-y-1.5">
                  {data.ats.strengths.map((s, i) => (
                    <li key={i} className="text-sm text-slate-600 flex items-start gap-2">
                      <Icon name="check" className="w-4 h-4 text-emerald-500 mt-0.5 shrink-0" />
                      {s}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Suggestions */}
            <div>
              <p className="text-sm font-bold text-slate-700 mb-2 flex items-center gap-1.5">
                <Icon name="bulb" className="w-4 h-4 text-amber-500" />
                Improvement Suggestions ({data.ats.suggestions.length})
              </p>
              {data.ats.suggestions.length === 0 ? (
                <div className="card p-5 text-sm text-emerald-600 flex items-center gap-2">
                  <Icon name="checkCircle" className="w-5 h-5" />
                  Excellent — no major issues found!
                </div>
              ) : (
                <div className="space-y-2.5">
                  {data.ats.suggestions.map((s, i) => {
                    const sev = SEVERITY[s.severity];
                    return (
                      <div key={i} className={`rounded-xl border-l-4 ${sev.tone} p-3.5`}>
                        <div className="flex items-center justify-between">
                          <p className="font-semibold text-sm text-slate-800">{s.title}</p>
                          <span className={`text-[10px] font-bold uppercase ${sev.text}`}>
                            {sev.label}
                          </span>
                        </div>
                        <p className="text-xs text-slate-500 mt-1">{s.detail}</p>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function ResumeCard({ resume, onView }) {
  return (
    <div className="card p-5 animate-fade-in">
      <div className="flex items-center gap-4">
        <div className="w-11 h-11 rounded-xl bg-brand-50 text-brand-600 flex items-center justify-center shrink-0">
          <Icon name="file" className="w-5 h-5" />
        </div>
        <div className="flex-1 min-w-0">
          <p className="font-semibold text-slate-800 truncate">
            {resume.full_name || resume.original_filename}
          </p>
          <p className="text-xs text-slate-400">
            {resume.original_filename} ·{" "}
            {new Date(resume.uploaded_at).toLocaleDateString()}
          </p>
        </div>
        <div className="text-right hidden sm:block">
          <p className="text-lg font-extrabold text-slate-800">
            {resume.ats_score}
            <span className="text-xs text-slate-400">/100</span>
          </p>
          <p className="text-[10px] text-slate-400 uppercase font-semibold">ATS Score</p>
        </div>
      </div>
      <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
        <div className="flex gap-4 text-xs text-slate-500">
          <span className="flex items-center gap-1">
            <Icon name="sparkles" className="w-3.5 h-3.5 text-brand-500" />
            {resume.skills.length} skills
          </span>
          <span className="flex items-center gap-1">
            <Icon name="clock" className="w-3.5 h-3.5 text-brand-500" />
            {resume.experience_years} yrs
          </span>
          {resume.education.length > 0 && (
            <span className="flex items-center gap-1">
              <Icon name="graduation" className="w-3.5 h-3.5 text-brand-500" />
              {resume.education.join(", ")}
            </span>
          )}
        </div>
        <button onClick={() => onView(resume.id)} className="btn-secondary btn-sm">
          ATS Report
        </button>
      </div>
    </div>
  );
}

export default function MyResumes() {
  const [loading, setLoading] = useState(true);
  const [resumes, setResumes] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [insightId, setInsightId] = useState(null);
  const fileRef = useRef();

  const load = async (isStale) => {
    const stale = () => (isStale ? isStale() : false);
    try {
      const res = await api.get("/api/resumes/mine");
      if (!stale()) setResumes(res.data.resumes);
    } finally {
      if (!stale()) setLoading(false);
    }
  };

  useEffect(() => {
    let ignore = false;
    load(() => ignore);
    return () => { ignore = true; };
  }, []);

  const upload = async (file) => {
    if (!file) return;
    setError("");
    setUploading(true);
    const fd = new FormData();
    fd.append("file", file);
    try {
      const res = await api.post("/api/resumes/upload", fd);
      await load();
      setInsightId(res.data.resume.id);   // auto-open ATS report
    } catch (e) {
      setError(e.response?.data?.error || "Upload failed");
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  if (loading) return <PageLoader />;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">My Resumes</h1>
        <p className="text-sm text-slate-500 mt-0.5">
          Upload a PDF — we parse it and give you an instant ATS report.
        </p>
      </div>

      <div
        onClick={() => !uploading && fileRef.current?.click()}
        className="card border-2 border-dashed border-slate-200 hover:border-brand-300
                   p-8 flex flex-col items-center justify-center cursor-pointer transition"
      >
        <input ref={fileRef} type="file" accept=".pdf" className="hidden"
               onChange={(e) => upload(e.target.files[0])} />
        {uploading ? (
          <>
            <Spinner className="w-8 h-8" />
            <p className="text-sm font-medium text-slate-500 mt-2">
              Parsing & running ATS analysis...
            </p>
          </>
        ) : (
          <>
            <div className="w-12 h-12 rounded-2xl bg-brand-50 text-brand-600 flex items-center justify-center">
              <Icon name="upload" className="w-6 h-6" />
            </div>
            <p className="font-semibold text-slate-700 mt-3">Click to upload a resume</p>
            <p className="text-xs text-slate-400 mt-0.5">PDF only · up to 5MB</p>
          </>
        )}
      </div>
      {error && (
        <div className="flex items-center gap-2 text-sm text-rose-600 bg-rose-50 rounded-xl px-3 py-2">
          <Icon name="xCircle" className="w-4 h-4" /> {error}
        </div>
      )}

      {resumes.length === 0 ? (
        <div className="card">
          <EmptyState icon="file" title="No resumes yet"
            description="Upload your first resume to get an ATS report." />
        </div>
      ) : (
        <div className="space-y-3">
          {resumes.map((r) => (
            <ResumeCard key={r.id} resume={r} onView={setInsightId} />
          ))}
        </div>
      )}

      {insightId && (
        <AtsReportModal resumeId={insightId} onClose={() => setInsightId(null)} />
      )}
    </div>
  );
}
