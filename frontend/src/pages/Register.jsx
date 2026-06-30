import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import Icon from "../components/ui/Icon";
import { Spinner } from "../components/ui/Misc";
import ProfileForm from "../components/ProfileForm";

const ROLES = [
  { value: "candidate", label: "Candidate", icon: "file",
    desc: "Find jobs, get matched" },
  { value: "recruiter", label: "Recruiter", icon: "briefcase",
    desc: "Post jobs, screen talent" },
];

function Stepper({ steps, current }) {
  return (
    <div className="flex items-center gap-2 mb-7">
      {steps.map((label, i) => {
        const n = i + 1;
        const done = current > n;
        const active = current === n;
        return (
          <React.Fragment key={label}>
            <div className="flex items-center gap-1.5">
              <span className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold ${
                done ? "bg-emerald-500 text-white"
                  : active ? "bg-brand-600 text-white"
                  : "bg-slate-200 text-slate-400"
              }`}>
                {done ? <Icon name="check" className="w-4 h-4" /> : n}
              </span>
              <span className={`text-xs font-semibold hidden sm:block ${
                active || done ? "text-slate-700" : "text-slate-400"
              }`}>{label}</span>
            </div>
            {i < steps.length - 1 && (
              <span className="flex-1 h-0.5 bg-slate-200 rounded" />
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
}

export default function Register() {
  const { register, updateUser } = useAuth();
  const navigate = useNavigate();

  const [step, setStep] = useState(1);
  const [account, setAccount] = useState({
    name: "", email: "", password: "", role: "candidate",
  });
  const [profile, setProfile] = useState({ desired_titles: [], skills: [] });
  const [resumeFile, setResumeFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const isCandidate = account.role === "candidate";
  const steps = isCandidate
    ? ["Account", "Profile", "Resume"]
    : ["Account", "Company"];

  const setAcc = (k) => (e) => setAccount({ ...account, [k]: e.target.value });

  const submitAccount = async (e) => {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      await register(account);
      setStep(2);
    } catch (err) {
      setError(err.response?.data?.error || "Registration failed");
    } finally {
      setBusy(false);
    }
  };

  const submitProfile = async (e) => {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      const { data } = await api.put("/api/profile", profile);
      updateUser(data.user);
      if (isCandidate) setStep(3);
      else navigate("/app");
    } catch (err) {
      setError(err.response?.data?.error || "Could not save profile");
    } finally {
      setBusy(false);
    }
  };

  const finishWithResume = async () => {
    setError(""); setBusy(true);
    try {
      if (resumeFile) {
        const fd = new FormData();
        fd.append("file", resumeFile);
        await api.post("/api/resumes/upload", fd);
      }
      navigate("/app");
    } catch (err) {
      setError(err.response?.data?.error || "Resume upload failed");
      setBusy(false);
    }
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
            A few quick steps<br />to get started.
          </h2>
          <p className="mt-3 text-brand-100">
            Tell us about yourself so we can match you with the right
            opportunities — powered by AI.
          </p>
        </div>
        <p className="text-sm text-brand-200">AI Resume Screener · MCA Major Project</p>
      </div>

      {/* Form panel */}
      <div className="flex items-center justify-center p-6 overflow-y-auto">
        <div className="w-full max-w-md py-6">
          <Stepper steps={steps} current={step} />

          {/* STEP 1 — Account */}
          {step === 1 && (
            <form onSubmit={submitAccount}>
              <h1 className="text-2xl font-extrabold text-slate-900">Create account</h1>
              <p className="text-sm text-slate-500 mt-1 mb-5">Step 1 — your login details</p>

              <label className="label">I am a...</label>
              <div className="grid grid-cols-2 gap-2.5 mb-4">
                {ROLES.map((r) => (
                  <button type="button" key={r.value}
                    onClick={() => setAccount({ ...account, role: r.value })}
                    className={`text-left rounded-xl border p-3 transition ${
                      account.role === r.value
                        ? "border-brand-500 bg-brand-50 ring-2 ring-brand-100"
                        : "border-slate-200 hover:border-slate-300"
                    }`}>
                    <Icon name={r.icon} className="w-5 h-5 text-brand-600" />
                    <p className="font-semibold text-sm text-slate-800 mt-1.5">{r.label}</p>
                    <p className="text-[11px] text-slate-400 mt-0.5">{r.desc}</p>
                  </button>
                ))}
              </div>

              <div className="space-y-4">
                <div>
                  <label className="label">Full Name</label>
                  <input required className="input" value={account.name}
                         onChange={setAcc("name")} placeholder="Jane Doe" />
                </div>
                <div>
                  <label className="label">Email</label>
                  <input type="email" required className="input" value={account.email}
                         onChange={setAcc("email")} placeholder="you@example.com" />
                </div>
                <div>
                  <label className="label">Password</label>
                  <input type="password" required minLength={6} className="input"
                         value={account.password} onChange={setAcc("password")}
                         placeholder="At least 6 characters" />
                </div>
              </div>

              {error && (
                <div className="flex items-center gap-2 text-sm text-rose-600 bg-rose-50 rounded-xl px-3 py-2 mt-4">
                  <Icon name="xCircle" className="w-4 h-4" /> {error}
                </div>
              )}
              <button type="submit" disabled={busy} className="btn-primary w-full py-3 mt-5">
                {busy ? <Spinner className="w-5 h-5" /> : "Continue"}
              </button>
              <p className="text-sm text-slate-500 mt-5 text-center">
                Already have an account?{" "}
                <Link to="/login" className="text-brand-600 font-semibold">Sign in</Link>
              </p>
            </form>
          )}

          {/* STEP 2 — Profile / Company */}
          {step === 2 && (
            <form onSubmit={submitProfile}>
              <h1 className="text-2xl font-extrabold text-slate-900">
                {isCandidate ? "Your profile" : "Company details"}
              </h1>
              <p className="text-sm text-slate-500 mt-1 mb-5">
                Step 2 — {isCandidate ? "tell us about yourself" : "about your company"}
              </p>

              <ProfileForm role={account.role} data={profile} setData={setProfile} />

              {error && (
                <div className="flex items-center gap-2 text-sm text-rose-600 bg-rose-50 rounded-xl px-3 py-2 mt-4">
                  <Icon name="xCircle" className="w-4 h-4" /> {error}
                </div>
              )}
              <button type="submit" disabled={busy} className="btn-primary w-full py-3 mt-5">
                {busy ? <Spinner className="w-5 h-5" />
                  : isCandidate ? "Continue" : "Finish"}
              </button>
            </form>
          )}

          {/* STEP 3 — Resume (candidate only) */}
          {step === 3 && (
            <div>
              <h1 className="text-2xl font-extrabold text-slate-900">Upload your resume</h1>
              <p className="text-sm text-slate-500 mt-1 mb-5">
                Step 3 — we'll parse it and give you instant feedback
              </p>

              <label className="card border-2 border-dashed border-slate-200 hover:border-brand-300
                                p-8 flex flex-col items-center cursor-pointer transition">
                <input type="file" accept=".pdf" className="hidden"
                       onChange={(e) => setResumeFile(e.target.files[0])} />
                <div className="w-12 h-12 rounded-2xl bg-brand-50 text-brand-600 flex items-center justify-center">
                  <Icon name="upload" className="w-6 h-6" />
                </div>
                <p className="font-semibold text-slate-700 mt-3">
                  {resumeFile ? resumeFile.name : "Click to choose a PDF"}
                </p>
                <p className="text-xs text-slate-400 mt-0.5">PDF only · up to 5MB</p>
              </label>

              {error && (
                <div className="flex items-center gap-2 text-sm text-rose-600 bg-rose-50 rounded-xl px-3 py-2 mt-4">
                  <Icon name="xCircle" className="w-4 h-4" /> {error}
                </div>
              )}
              <button onClick={finishWithResume} disabled={busy}
                      className="btn-primary w-full py-3 mt-5">
                {busy ? <Spinner className="w-5 h-5" />
                  : resumeFile ? "Upload & Finish" : "Finish"}
              </button>
              <button onClick={() => navigate("/app")} disabled={busy}
                      className="btn-ghost w-full mt-2 text-sm">
                Skip for now
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
