import React, { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import ProfileForm from "../components/ProfileForm";
import Icon from "../components/ui/Icon";
import { PageLoader, Spinner } from "../components/ui/Misc";

export default function Profile() {
  const { user, updateUser } = useAuth();
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState({ desired_titles: [], skills: [] });
  const [busy, setBusy] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;
    api.get("/api/profile")
      .then((res) => {
        if (ignore) return;
        const p = res.data.profile;
        if (p) {
          setData({
            ...p,
            desired_titles: p.desired_titles || [],
            skills: p.skills || [],
          });
        }
      })
      .finally(() => { if (!ignore) setLoading(false); });
    return () => { ignore = true; };
  }, []);

  const save = async (e) => {
    e.preventDefault();
    setError(""); setSaved(false); setBusy(true);
    try {
      const res = await api.put("/api/profile", data);
      updateUser(res.data.user);
      setSaved(true);
    } catch (err) {
      setError(err.response?.data?.error || "Could not save profile");
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <PageLoader />;

  const isRecruiter = user.role === "recruiter";

  return (
    <div className="max-w-2xl space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">
          {isRecruiter ? "Company Profile" : "My Profile"}
        </h1>
        <p className="text-sm text-slate-500 mt-0.5">
          Keep your details up to date for better matches.
        </p>
      </div>

      {!user.has_profile && (
        <div className="flex items-center gap-2.5 text-sm text-amber-700 bg-amber-50
                        border border-amber-200 rounded-xl px-4 py-3">
          <Icon name="bulb" className="w-5 h-5 shrink-0" />
          Complete your profile to get the most out of ResumeRank.
        </div>
      )}

      <form onSubmit={save} className="card p-6">
        <ProfileForm role={user.role} data={data} setData={setData} />

        {error && (
          <div className="flex items-center gap-2 text-sm text-rose-600 bg-rose-50 rounded-xl px-3 py-2 mt-4">
            <Icon name="xCircle" className="w-4 h-4" /> {error}
          </div>
        )}
        {saved && (
          <div className="flex items-center gap-2 text-sm text-emerald-600 bg-emerald-50 rounded-xl px-3 py-2 mt-4">
            <Icon name="checkCircle" className="w-4 h-4" /> Profile saved
          </div>
        )}

        <button type="submit" disabled={busy} className="btn-primary mt-5">
          {busy ? <Spinner className="w-5 h-5" /> : "Save Changes"}
        </button>
      </form>
    </div>
  );
}
