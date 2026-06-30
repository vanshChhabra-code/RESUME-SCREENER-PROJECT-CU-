import React, { useEffect, useState } from "react";
import api from "../../services/api";
import Icon from "../../components/ui/Icon";
import Badge from "../../components/ui/Badge";
import { PageLoader, EmptyState, Spinner } from "../../components/ui/Misc";

const ROLE_TONE = { admin: "brand", recruiter: "amber", candidate: "blue" };

function AddUserModal({ onClose, onCreated }) {
  const [form, setForm] = useState({
    name: "", email: "", password: "", role: "candidate",
  });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const update = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      await api.post("/api/admin/users", form);
      onCreated();
      onClose();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to create user");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center">
      <div className="absolute inset-0 bg-slate-900/50" onClick={onClose} />
      <div className="relative bg-white w-full sm:max-w-md sm:rounded-2xl animate-fade-in">
        <div className="border-b border-slate-100 px-6 h-14 flex items-center justify-between">
          <h3 className="font-bold text-slate-800">Add User</h3>
          <button onClick={onClose} className="btn-ghost btn-sm">
            <Icon name="x" className="w-5 h-5" />
          </button>
        </div>
        <form onSubmit={submit} className="p-6 space-y-4">
          <div>
            <label className="label">Full Name</label>
            <input required value={form.name} onChange={update("name")}
                   className="input" placeholder="Jane Doe" />
          </div>
          <div>
            <label className="label">Email</label>
            <input type="email" required value={form.email} onChange={update("email")}
                   className="input" placeholder="jane@example.com" />
          </div>
          <div>
            <label className="label">Password</label>
            <input type="password" required minLength={6} value={form.password}
                   onChange={update("password")} className="input"
                   placeholder="At least 6 characters" />
          </div>
          <div>
            <label className="label">Role</label>
            <select value={form.role} onChange={update("role")} className="input">
              <option value="candidate">Candidate</option>
              <option value="recruiter">Recruiter</option>
              <option value="admin">Admin</option>
            </select>
          </div>
          {error && (
            <div className="flex items-center gap-2 text-sm text-rose-600 bg-rose-50 rounded-xl px-3 py-2">
              <Icon name="xCircle" className="w-4 h-4" /> {error}
            </div>
          )}
          <div className="flex gap-2 justify-end">
            <button type="button" onClick={onClose} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={busy} className="btn-primary">
              {busy ? <Spinner className="w-5 h-5" /> : "Create User"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default function Users() {
  const [loading, setLoading] = useState(true);
  const [users, setUsers] = useState([]);
  const [showModal, setShowModal] = useState(false);

  const load = async (isStale) => {
    const stale = () => (isStale ? isStale() : false);
    try {
      const res = await api.get("/api/admin/users");
      if (!stale()) setUsers(res.data.users);
    } finally {
      if (!stale()) setLoading(false);
    }
  };

  useEffect(() => {
    let ignore = false;
    load(() => ignore);
    return () => { ignore = true; };
  }, []);

  const remove = async (id) => {
    if (!window.confirm("Delete this user? This cannot be undone.")) return;
    try {
      await api.delete(`/api/admin/users/${id}`);
      load();
    } catch (e) {
      alert(e.response?.data?.error || "Delete failed");
    }
  };

  if (loading) return <PageLoader />;

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Users</h1>
          <p className="text-sm text-slate-500 mt-0.5">{users.length} registered users</p>
        </div>
        <button onClick={() => setShowModal(true)} className="btn-primary">
          <Icon name="plus" className="w-4 h-4" /> Add User
        </button>
      </div>

      {users.length === 0 ? (
        <div className="card">
          <EmptyState icon="users" title="No users" />
        </div>
      ) : (
        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs font-semibold text-slate-400 uppercase bg-slate-50">
                  <th className="px-5 py-3">Name</th>
                  <th className="px-5 py-3">Email</th>
                  <th className="px-5 py-3">Role</th>
                  <th className="px-5 py-3">Joined</th>
                  <th className="px-5 py-3"></th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id} className="border-t border-slate-100 hover:bg-slate-50">
                    <td className="px-5 py-3 font-semibold text-slate-700">{u.name}</td>
                    <td className="px-5 py-3 text-slate-500">{u.email}</td>
                    <td className="px-5 py-3">
                      <Badge tone={ROLE_TONE[u.role]} className="capitalize">{u.role}</Badge>
                    </td>
                    <td className="px-5 py-3 text-slate-400">
                      {new Date(u.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-5 py-3 text-right">
                      {u.role !== "admin" && (
                        <button onClick={() => remove(u.id)}
                                className="text-slate-300 hover:text-rose-500 transition">
                          <Icon name="trash" className="w-4 h-4" />
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {showModal && (
        <AddUserModal onClose={() => setShowModal(false)} onCreated={load} />
      )}
    </div>
  );
}
