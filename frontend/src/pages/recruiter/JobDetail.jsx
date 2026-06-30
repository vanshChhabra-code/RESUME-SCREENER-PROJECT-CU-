import React, { useCallback, useEffect, useRef, useState } from "react";
import { useParams, Link } from "react-router-dom";
import api from "../../services/api";
import Icon from "../../components/ui/Icon";
import Badge, { StatusBadge } from "../../components/ui/Badge";
import ScoreRing from "../../components/ui/ScoreRing";
import { PageLoader, EmptyState, Spinner } from "../../components/ui/Misc";

const STATUS_OPTIONS = ["applied", "shortlisted", "rejected"];

async function downloadResume(resumeId, name) {
  try {
    const { data, headers } = await api.get(
      `/api/resumes/${resumeId}/download`, { responseType: "blob" }
    );
    const blob = new Blob([data], { type: headers["content-type"] || "application/pdf" });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${name || "resume"}.pdf`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  } catch (e) {
    alert(e.response?.data?.error || "Download failed");
  }
}

function ApplicantCard({ app, rank, onUpdated }) {
  const [notes, setNotes] = useState(app.recruiter_notes || "");
  const [showNotes, setShowNotes] = useState(false);
  const [saving, setSaving] = useState(false);
  // Derive status straight from the prop — the parent replaces the
  // application object after every patch, so there is no separate
  // local copy to drift out of sync.
  const status = app.status;

  // Keep the notes textarea in sync when the row is refreshed/replaced.
  useEffect(() => {
    setNotes(app.recruiter_notes || "");
  }, [app.id, app.recruiter_notes]);

  const patch = async (payload) => {
    setSaving(true);
    try {
      const res = await api.patch(`/api/applications/${app.id}`, payload);
      onUpdated?.(res.data.application);
    } catch (e) {
      alert(e.response?.data?.error || "Update failed");
    } finally {
      setSaving(false);
    }
  };

  const changeStatus = (s) => patch({ status: s });

  const saveNotes = () => patch({ recruiter_notes: notes });

  return (
    <div className="card p-5 animate-fade-in">
      <div className="flex gap-4">
        <div className="flex flex-col items-center gap-1 shrink-0">
          <span className="text-xs font-bold text-slate-300">#{rank}</span>
          <ScoreRing score={app.score} size={72} label="match" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <h3 className="font-bold text-slate-800 truncate">
                  {app.applicant?.name}
                </h3>
                <Badge tone={app.source === "bulk" ? "amber" : "blue"}>
                  {app.source === "bulk" ? "Bulk" : "Applied"}
                </Badge>
              </div>
              <p className="text-xs text-slate-400 truncate">
                {app.applicant?.email || "No email parsed"}
              </p>
            </div>
            <StatusBadge status={status} />
          </div>

          {/* Score breakdown */}
          <div className="flex gap-4 mt-2 text-xs text-slate-500">
            <span className="flex items-center gap-1">
              <Icon name="sparkles" className="w-3.5 h-3.5 text-brand-500" />
              Semantic {app.semantic_score.toFixed(0)}%
            </span>
            <span className="flex items-center gap-1">
              <Icon name="check" className="w-3.5 h-3.5 text-emerald-500" />
              Skills {app.skill_match_score.toFixed(0)}%
            </span>
          </div>

          {/* Skills */}
          <div className="mt-2.5 flex flex-wrap gap-1">
            {app.matched_skills.map((s) => <Badge key={s} tone="green">{s}</Badge>)}
            {app.missing_skills.map((s) => <Badge key={s} tone="red">{s}</Badge>)}
          </div>

          {/* Actions */}
          <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-slate-100 pt-3">
            <div className="flex rounded-lg border border-slate-200 overflow-hidden">
              {STATUS_OPTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => changeStatus(s)}
                  disabled={saving}
                  className={`px-3 py-1.5 text-xs font-semibold capitalize transition ${
                    status === s
                      ? s === "shortlisted" ? "bg-emerald-500 text-white"
                        : s === "rejected" ? "bg-rose-500 text-white"
                        : "bg-brand-500 text-white"
                      : "bg-white text-slate-500 hover:bg-slate-50"
                  }`}
                >
                  {s}
                </button>
              ))}
            </div>
            <button onClick={() => setShowNotes((v) => !v)} className="btn-ghost btn-sm">
              <Icon name="file" className="w-3.5 h-3.5" />
              {app.recruiter_notes ? "Edit Note" : "Add Note"}
            </button>
            <button
              onClick={() => downloadResume(app.resume_id, app.applicant?.name)}
              className="btn-secondary btn-sm"
            >
              <Icon name="download" className="w-3.5 h-3.5" /> Resume
            </button>
          </div>

          {showNotes && (
            <div className="mt-3">
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                className="input min-h-[70px] resize-y text-sm"
                placeholder="Private notes about this candidate..."
              />
              <div className="flex justify-end mt-2">
                <button onClick={saveNotes} disabled={saving} className="btn-primary btn-sm">
                  {saving ? "Saving..." : "Save Note"}
                </button>
              </div>
            </div>
          )}
          {!showNotes && app.recruiter_notes && (
            <p className="mt-2 text-xs text-slate-500 bg-slate-50 rounded-lg px-3 py-2">
              <Icon name="file" className="w-3 h-3 inline mr-1" />
              {app.recruiter_notes}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

function BulkUpload({ jobId, onDone }) {
  const fileRef = useRef();
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);

  const upload = async (files) => {
    if (!files || files.length === 0) return;
    setBusy(true);
    setResult(null);
    const fd = new FormData();
    Array.from(files).forEach((f) => fd.append("files", f));
    try {
      const res = await api.post(`/api/jobs/${jobId}/bulk-upload`, fd);
      setResult(res.data);
      onDone?.();
    } catch (e) {
      alert(e.response?.data?.error || "Bulk upload failed");
    } finally {
      setBusy(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  return (
    <div className="card p-5">
      <div className="flex items-center gap-2 mb-3">
        <Icon name="layers" className="w-5 h-5 text-brand-600" />
        <h3 className="font-bold text-slate-800">Bulk Resume Screening</h3>
      </div>
      <div
        onClick={() => !busy && fileRef.current?.click()}
        className="border-2 border-dashed border-slate-200 hover:border-brand-300
                   rounded-xl p-6 flex flex-col items-center cursor-pointer transition"
      >
        <input ref={fileRef} type="file" accept=".pdf" multiple className="hidden"
               onChange={(e) => upload(e.target.files)} />
        {busy ? (
          <>
            <Spinner className="w-7 h-7" />
            <p className="text-sm text-slate-500 mt-2">
              Parsing & scoring resumes...
            </p>
          </>
        ) : (
          <>
            <Icon name="upload" className="w-7 h-7 text-brand-500" />
            <p className="font-semibold text-slate-700 mt-2 text-sm">
              Drop multiple PDF resumes here
            </p>
            <p className="text-xs text-slate-400">
              They'll be parsed, scored and ranked automatically
            </p>
          </>
        )}
      </div>
      {result && (
        <div className="mt-3 text-sm text-emerald-600 bg-emerald-50 rounded-xl px-3 py-2 flex items-center gap-2">
          <Icon name="checkCircle" className="w-4 h-4" />
          Screened {result.processed} resume{result.processed !== 1 && "s"}
          {result.failed > 0 && ` · ${result.failed} failed`}
        </div>
      )}
    </div>
  );
}

export default function JobDetail() {
  const { id } = useParams();
  const [job, setJob] = useState(null);
  const [applicants, setApplicants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({ status: "", min_score: "", sort: "score" });

  const loadApplicants = useCallback(async (isStale) => {
    const params = {};
    if (filters.status) params.status = filters.status;
    if (filters.min_score) params.min_score = filters.min_score;
    params.sort = filters.sort;
    const res = await api.get(`/api/jobs/${id}/applicants`, { params });
    if (!isStale || !isStale()) setApplicants(res.data.applicants);
  }, [id, filters]);

  useEffect(() => {
    let ignore = false;
    setLoading(true);
    api.get(`/api/jobs/${id}`)
      .then((res) => { if (!ignore) setJob(res.data.job); })
      .finally(() => { if (!ignore) setLoading(false); });
    return () => { ignore = true; };
  }, [id]);

  useEffect(() => {
    let ignore = false;
    loadApplicants(() => ignore);
    return () => { ignore = true; };
  }, [loadApplicants]);

  const onApplicantUpdated = (updated) => {
    setApplicants((prev) =>
      prev.map((a) => (a.id === updated.id ? updated : a))
    );
  };

  if (loading) return <PageLoader />;
  if (!job) return <EmptyState icon="briefcase" title="Job not found" />;

  return (
    <div className="space-y-5">
      <Link to="/app/jobs" className="text-sm text-brand-600 font-semibold flex items-center gap-1">
        <Icon name="chevronRight" className="w-4 h-4 rotate-180" /> Back to Jobs
      </Link>

      {/* Job header */}
      <div className="card p-6">
        <h1 className="text-xl font-extrabold text-slate-900">{job.title}</h1>
        <p className="text-sm text-slate-500 mt-2">{job.description}</p>
        <div className="mt-3 flex flex-wrap gap-1.5">
          {job.required_skills.map((s) => <Badge key={s} tone="brand">{s}</Badge>)}
        </div>
      </div>

      <BulkUpload jobId={id} onDone={loadApplicants} />

      {/* Filters */}
      <div className="flex items-center gap-3 flex-wrap">
        <h2 className="text-lg font-bold text-slate-800 mr-auto">
          Applicants ({applicants.length})
        </h2>
        <select
          value={filters.status}
          onChange={(e) => setFilters({ ...filters, status: e.target.value })}
          className="input !w-auto !py-2 text-sm"
        >
          <option value="">All statuses</option>
          <option value="applied">Applied</option>
          <option value="shortlisted">Shortlisted</option>
          <option value="rejected">Rejected</option>
        </select>
        <select
          value={filters.min_score}
          onChange={(e) => setFilters({ ...filters, min_score: e.target.value })}
          className="input !w-auto !py-2 text-sm"
        >
          <option value="">Any score</option>
          <option value="40">40%+</option>
          <option value="60">60%+</option>
          <option value="80">80%+</option>
        </select>
        <select
          value={filters.sort}
          onChange={(e) => setFilters({ ...filters, sort: e.target.value })}
          className="input !w-auto !py-2 text-sm"
        >
          <option value="score">Sort: Score</option>
          <option value="date">Sort: Recent</option>
        </select>
      </div>

      {/* Applicants */}
      {applicants.length === 0 ? (
        <div className="card">
          <EmptyState
            icon="users"
            title="No applicants match"
            description="Try adjusting filters, or bulk-upload resumes to screen candidates."
          />
        </div>
      ) : (
        <div className="space-y-3">
          {applicants.map((app, i) => (
            <ApplicantCard
              key={app.id}
              app={app}
              rank={i + 1}
              onUpdated={onApplicantUpdated}
            />
          ))}
        </div>
      )}
    </div>
  );
}
