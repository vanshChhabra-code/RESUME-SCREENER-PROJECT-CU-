import React, { useState } from "react";
import { NavLink, useNavigate, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import Icon from "./ui/Icon";

const NAV = {
  candidate: [
    { to: "/app/jobs", label: "Find Jobs", icon: "target" },
    { to: "/app/resumes", label: "My Resumes", icon: "file" },
    { to: "/app/applications", label: "Applications", icon: "briefcase" },
    { to: "/app/profile", label: "My Profile", icon: "users" },
  ],
  recruiter: [
    { to: "/app/jobs", label: "My Jobs", icon: "briefcase" },
    { to: "/app/analytics", label: "Analytics", icon: "chart" },
    { to: "/app/profile", label: "Company Profile", icon: "building" },
  ],
  admin: [
    { to: "/app/analytics", label: "Analytics", icon: "chart" },
    { to: "/app/users", label: "Users", icon: "users" },
  ],
};

function initials(name = "") {
  return name.split(" ").map((w) => w[0]).slice(0, 2).join("").toUpperCase();
}

function SidebarContent({ items, onNavigate }) {
  return (
    <>
      <div className="flex items-center gap-2.5 px-5 h-16 border-b border-slate-100">
        <div className="w-9 h-9 rounded-xl bg-brand-600 text-white flex items-center justify-center">
          <Icon name="layers" className="w-5 h-5" />
        </div>
        <div>
          <p className="font-extrabold text-slate-800 leading-tight">ResumeRank</p>
          <p className="text-[10px] font-medium text-slate-400">AI Resume Screener</p>
        </div>
      </div>
      <nav className="p-3 space-y-1">
        {items.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            onClick={onNavigate}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-semibold transition ${
                isActive
                  ? "bg-brand-50 text-brand-700"
                  : "text-slate-500 hover:bg-slate-50 hover:text-slate-700"
              }`
            }
          >
            <Icon name={item.icon} className="w-5 h-5" />
            {item.label}
          </NavLink>
        ))}
      </nav>
    </>
  );
}

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const items = NAV[user?.role] || [];

  const onLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen flex bg-slate-50">
      {/* Desktop sidebar */}
      <aside className="hidden md:flex md:flex-col w-64 bg-white border-r border-slate-100 fixed inset-y-0 left-0">
        <SidebarContent items={items} />
      </aside>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="md:hidden fixed inset-0 z-40">
          <div className="absolute inset-0 bg-slate-900/40" onClick={() => setMobileOpen(false)} />
          <aside className="absolute inset-y-0 left-0 w-64 bg-white shadow-xl">
            <SidebarContent items={items} onNavigate={() => setMobileOpen(false)} />
          </aside>
        </div>
      )}

      {/* Main column */}
      <div className="flex-1 md:ml-64 flex flex-col min-h-screen">
        <header className="h-16 bg-white border-b border-slate-100 flex items-center justify-between px-5 sticky top-0 z-30">
          <button
            className="md:hidden btn-ghost btn-sm"
            onClick={() => setMobileOpen(true)}
          >
            <Icon name="menu" className="w-5 h-5" />
          </button>
          <div className="hidden md:block" />
          <div className="flex items-center gap-3">
            <div className="text-right hidden sm:block">
              <p className="text-sm font-semibold text-slate-700 leading-tight">
                {user?.name}
              </p>
              <p className="text-xs text-slate-400 capitalize">{user?.role}</p>
            </div>
            <div className="w-9 h-9 rounded-full bg-brand-100 text-brand-700 font-bold text-sm flex items-center justify-center">
              {initials(user?.name)}
            </div>
            <button onClick={onLogout} className="btn-ghost btn-sm" title="Log out">
              <Icon name="logout" className="w-4 h-4" />
            </button>
          </div>
        </header>

        <main className="flex-1 p-5 sm:p-7 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
