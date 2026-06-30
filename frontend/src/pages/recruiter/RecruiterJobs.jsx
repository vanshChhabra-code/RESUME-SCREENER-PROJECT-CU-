import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../../services/api";
import Icon from "../../components/ui/Icon";
import Badge from "../../components/ui/Badge";
import TagInput from "../../components/ui/TagInput";
import { PageLoader, EmptyState, Spinner } from "../../components/ui/Misc";

function PostJobModal({ onClose, onCreated }) {
  const [form, setForm] = useState({
    title: "", description: "", skills: [], experience: "",
  });
  const [busy, setBusy] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");

  const update = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const generateJD = async () => {
    if (!form.title.trim()) {
      setError("Enter a job title first, then generate.");
      return;
    }
    setError("");
    setGenerating(true);
    try {
      const { data } = await api.post("/api/jobs/generate-description", {
        title: form.title,
        experience_required: form.experience,
        required_skills: form.skills,
      });
      setForm((f) => ({ ...f, description: data.description }));
    } catch (err) {
      setError("Could not generate description — write it manually.");
    } finally {
      setGenerating(false);
    }
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      await api.post("/api/jobs", {
        title: form.title,
        description: form.description,
        required_skills: form.skills,
        experience_required: form.experience,
      });
      onCreated();
      onClose();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to post job");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center">
      <div className="absolute inset-0 bg-slate-900/50" onClick={onClose} />
      <div className="relative bg-white w-full sm:max-w-lg sm:rounded-2xl max-h-[92vh] overflow-y-auto animate-fade-in">
        <div className="sticky top-0 bg-white border-b border-slate-100 px-6 h-14 flex items-center justify-between">
          <h3 className="font-bold text-slate-800">Post a New Job</h3>
          <button onClick={onClose} className="btn-ghost btn-sm">
            <Icon name="x" className="w-5 h-5" />
          </button>
        </div>
        <form onSubmit={submit} className="p-6 space-y-4">
          <div className="grid sm:grid-cols-3 gap-4">
            <div className="sm:col-span-2">
              <label className="label">Job Title</label>
              <input required value={form.title} onChange={update("title")}
                     className="input" placeholder="e.g. Senior Frontend Developer" />
            </div>
            <div>
              <label className="label">Experience</label>
              <input value={form.experience} onChange={update("experience")}
                     className="input" placeholder="2-4 years" />
            </div>
          </div>
          <div>
            <label className="label">Required Skills</label>
            <TagInput value={form.skills}
                      onChange={(v) => setForm({ ...form, skills: v })}
                      placeholder="Type a skill and press Enter" />
          </div>
          <div>
            <div className="flex items-center justify-between mb-1.5">
              <label className="label !mb-0">Job Description</label>
              <button type="button" onClick={generateJD} disabled={generating}
                      className="btn-secondary btn-sm">
                {generating
                  ? <><Spinner className="w-3.5 h-3.5" /> Writing...</>
                  : <><Icon name="sparkles" className="w-3.5 h-3.5" /> Generate with AI</>}
              </button>
            </div>
            <textarea required value={form.description} onChange={update("description")}
                      className="input min-h-[160px] resize-y"
                      placeholder="Write the description, or click 'Generate with AI' to draft one from the title and skills above." />
          </div>
          {error && (
            <div className="flex items-center gap-2 text-sm text-rose-600 bg-rose-50 rounded-xl px-3 py-2">
              <Icon name="xCircle" className="w-4 h-4" /> {error}
            </div>
          )}
          <div className="flex gap-2 justify-end">
            <button type="button" onClick={onClose} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={busy || generating} className="btn-primary">
              {busy ? <Spinner className="w-5 h-5" /> : "Post Job"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default function RecruiterJobs() {
  const [loading, setLoading] = useState(true);
  const [jobs, setJobs] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const navigate = useNavigate();

  const load = async (isStale) => {
    const stale = () => (isStale ? isStale() : false);
    try {
      const res = await api.get("/api/jobs/mine");
      if (!stale()) setJobs(res.data.jobs);
    } finally {
      if (!stale()) setLoading(false);
    }
  };

  useEffect(() => {
    let ignore = false;
    load(() => ignore);
    return () => { ignore = true; };
  }, []);

  const remove = async (id, e) => {
    e.stopPropagation();
    if (!window.confirm("Delete this job and all its applications?")) return;
    await api.delete(`/api/jobs/${id}`);
    load();
  };

  if (loading) return <PageLoader />;

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">My Jobs</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            {jobs.length} job{jobs.length !== 1 && "s"} posted
          </p>
        </div>
        <button onClick={() => setShowModal(true)} className="btn-primary">
          <Icon name="plus" className="w-4 h-4" /> Post Job
        </button>
      </div>

      {jobs.length === 0 ? (
        <div className="card">
          <EmptyState
            icon="briefcase"
            title="No jobs posted yet"
            description="Post your first job to start screening candidates with AI."
            action={
              <button onClick={() => setShowModal(true)} className="btn-primary">
                <Icon name="plus" className="w-4 h-4" /> Post Job
              </button>
            }
          />
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 gap-4">
          {jobs.map((job) => (
            <div
              key={job.id}
              onClick={() => navigate(`/app/jobs/${job.id}`)}
              className="card p-5 cursor-pointer hover:shadow-elevated transition animate-fade-in"
            >
              <div className="flex items-start justify-between gap-3">
                <h3 className="font-bold text-slate-800">{job.title}</h3>
                <button onClick={(e) => remove(job.id, e)}
                        className="text-slate-300 hover:text-rose-500 transition">
                  <Icon name="trash" className="w-4 h-4" />
                </button>
              </div>
              <p className="text-sm text-slate-500 mt-1 line-clamp-2">{job.description}</p>
              <div className="mt-3 flex flex-wrap gap-1">
                {job.required_skills.slice(0, 5).map((s) => (
                  <Badge key={s} tone="brand">{s}</Badge>
                ))}
                {job.required_skills.length > 5 && (
                  <Badge tone="slate">+{job.required_skills.length - 5}</Badge>
                )}
              </div>
              <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
                <span className="text-sm font-semibold text-slate-600 flex items-center gap-1.5">
                  <Icon name="users" className="w-4 h-4 text-brand-500" />
                  {job.applicant_count} applicant{job.applicant_count !== 1 && "s"}
                </span>
                <span className="text-sm text-brand-600 font-semibold flex items-center gap-1">
                  View <Icon name="chevronRight" className="w-4 h-4" />
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      {showModal && (
        <PostJobModal onClose={() => setShowModal(false)} onCreated={load} />
      )}
    </div>
  );
}
