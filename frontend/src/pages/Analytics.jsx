import React, { useEffect, useState } from "react";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid,
  AreaChart, Area, PieChart, Pie, Cell, Legend,
} from "recharts";
import api from "../services/api";
import StatCard from "../components/ui/StatCard";
import { PageLoader, EmptyState } from "../components/ui/Misc";
import Icon from "../components/ui/Icon";

const STATUS_COLORS = { applied: "#0ea5e9", shortlisted: "#10b981", rejected: "#f43f5e" };

function ChartCard({ title, icon, children, empty }) {
  return (
    <div className="card p-5">
      <div className="flex items-center gap-2 mb-4">
        <span className="text-brand-600"><Icon name={icon} className="w-4 h-4" /></span>
        <h3 className="font-bold text-slate-800 text-sm">{title}</h3>
      </div>
      {empty ? (
        <div className="h-[240px] flex items-center justify-center text-sm text-slate-300">
          No data yet
        </div>
      ) : (
        children
      )}
    </div>
  );
}

export default function Analytics() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState(null);

  useEffect(() => {
    let ignore = false;
    api.get("/api/analytics/dashboard")
      .then((res) => { if (!ignore) setData(res.data); })
      .finally(() => { if (!ignore) setLoading(false); });
    return () => { ignore = true; };
  }, []);

  if (loading) return <PageLoader label="Crunching the numbers..." />;
  if (!data) return <EmptyState icon="chart" title="No analytics available" />;

  const k = data.kpis;
  const isAdmin = data.scope === "admin";

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">Analytics</h1>
        <p className="text-sm text-slate-500 mt-0.5">
          {isAdmin ? "Platform-wide" : "Your"} hiring insights at a glance.
        </p>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon="briefcase" tone="brand" label="Active Jobs" value={k.total_jobs} />
        <StatCard icon="users" tone="blue" label="Applications" value={k.total_applications} />
        <StatCard icon="target" tone="amber" label="Avg Match Score"
                  value={`${k.avg_score}%`} />
        <StatCard icon="award" tone="green" label="Shortlisted" value={k.shortlisted} />
      </div>

      {/* Trend + funnel */}
      <div className="grid lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2">
          <ChartCard title="Applications Over Time" icon="trending"
                     empty={data.applications_trend.length === 0}>
            <ResponsiveContainer width="100%" height={240}>
              <AreaChart data={data.applications_trend}>
                <defs>
                  <linearGradient id="grad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#6366f1" stopOpacity={0.35} />
                    <stop offset="100%" stopColor="#6366f1" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#94a3b8" }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#94a3b8" }} />
                <Tooltip />
                <Area type="monotone" dataKey="count" stroke="#4f46e5"
                      strokeWidth={2} fill="url(#grad)" name="Applications" />
              </AreaChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        <ChartCard title="Hiring Funnel" icon="filter"
                   empty={data.status_funnel.every((s) => s.count === 0)}>
          <ResponsiveContainer width="100%" height={240}>
            <PieChart>
              <Pie data={data.status_funnel} dataKey="count" nameKey="status"
                   cx="50%" cy="50%" innerRadius={50} outerRadius={85} paddingAngle={3}>
                {data.status_funnel.map((s) => (
                  <Cell key={s.status} fill={STATUS_COLORS[s.status]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend iconType="circle" wrapperStyle={{ fontSize: 12, textTransform: "capitalize" }} />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      {/* Score dist + top skills */}
      <div className="grid lg:grid-cols-2 gap-4">
        <ChartCard title="Match Score Distribution" icon="chart"
                   empty={data.score_distribution.every((s) => s.count === 0)}>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data.score_distribution}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="bucket" tick={{ fontSize: 11, fill: "#94a3b8" }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#94a3b8" }} />
              <Tooltip cursor={{ fill: "#f8fafc" }} />
              <Bar dataKey="count" fill="#6366f1" radius={[6, 6, 0, 0]} name="Applicants" />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Most In-Demand Skills" icon="sparkles"
                   empty={data.top_demanded_skills.length === 0}>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data.top_demanded_skills} layout="vertical"
                      margin={{ left: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" horizontal={false} />
              <XAxis type="number" allowDecimals={false}
                     tick={{ fontSize: 11, fill: "#94a3b8" }} />
              <YAxis type="category" dataKey="skill" width={90}
                     tick={{ fontSize: 11, fill: "#64748b" }} />
              <Tooltip cursor={{ fill: "#f8fafc" }} />
              <Bar dataKey="count" fill="#10b981" radius={[0, 6, 6, 0]} name="Jobs" />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      {/* Job performance */}
      <div className="card p-5">
        <div className="flex items-center gap-2 mb-4">
          <span className="text-brand-600"><Icon name="briefcase" className="w-4 h-4" /></span>
          <h3 className="font-bold text-slate-800 text-sm">Job Performance</h3>
        </div>
        {data.job_performance.length === 0 ? (
          <p className="text-sm text-slate-300 py-8 text-center">No data yet</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs font-semibold text-slate-400 uppercase">
                  <th className="pb-2">Job</th>
                  <th className="pb-2">Applicants</th>
                  <th className="pb-2">Avg Score</th>
                </tr>
              </thead>
              <tbody>
                {data.job_performance.map((j, i) => (
                  <tr key={i} className="border-t border-slate-100">
                    <td className="py-2.5 font-medium text-slate-700">{j.job}</td>
                    <td className="py-2.5 text-slate-500">{j.applicants}</td>
                    <td className="py-2.5">
                      <span className={`font-bold ${
                        j.avg_score >= 70 ? "text-emerald-600"
                          : j.avg_score >= 40 ? "text-amber-600" : "text-rose-500"
                      }`}>{j.avg_score}%</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
