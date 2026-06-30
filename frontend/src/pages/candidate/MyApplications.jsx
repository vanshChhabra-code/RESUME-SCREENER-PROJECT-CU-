import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../../services/api";
import Icon from "../../components/ui/Icon";
import Badge, { StatusBadge } from "../../components/ui/Badge";
import ScoreRing from "../../components/ui/ScoreRing";
import { PageLoader, EmptyState } from "../../components/ui/Misc";

const STATUS_STEPS = ["applied", "shortlisted"];

function Timeline({ status }) {
  if (status === "rejected") {
    return (
      <div className="flex items-center gap-1.5 text-xs font-medium text-rose-500">
        <Icon name="xCircle" className="w-4 h-4" />
        Not selected this time
      </div>
    );
  }
  const activeIdx = STATUS_STEPS.indexOf(status);
  return (
    <div className="flex items-center gap-1.5">
      {STATUS_STEPS.map((step, i) => (
        <React.Fragment key={step}>
          <div className="flex items-center gap-1.5">
            <span className={`w-2.5 h-2.5 rounded-full ${
              i <= activeIdx ? "bg-emerald-500" : "bg-slate-200"
            }`} />
            <span className={`text-xs font-medium capitalize ${
              i <= activeIdx ? "text-slate-600" : "text-slate-300"
            }`}>{step}</span>
          </div>
          {i < STATUS_STEPS.length - 1 && (
            <span className={`w-6 h-0.5 ${
              i < activeIdx ? "bg-emerald-500" : "bg-slate-200"
            }`} />
          )}
        </React.Fragment>
      ))}
    </div>
  );
}

export default function MyApplications() {
  const [loading, setLoading] = useState(true);
  const [apps, setApps] = useState([]);

  useEffect(() => {
    let ignore = false;
    api.get("/api/resumes/applications/mine")
      .then((res) => { if (!ignore) setApps(res.data.applications); })
      .finally(() => { if (!ignore) setLoading(false); });
    return () => { ignore = true; };
  }, []);

  if (loading) return <PageLoader />;

  const counts = {
    applied: apps.filter((a) => a.status === "applied").length,
    shortlisted: apps.filter((a) => a.status === "shortlisted").length,
    rejected: apps.filter((a) => a.status === "rejected").length,
  };

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">My Applications</h1>
        <p className="text-sm text-slate-500 mt-0.5">
          Track the status of every job you've applied to.
        </p>
      </div>

      {apps.length === 0 ? (
        <div className="card">
          <EmptyState
            icon="briefcase"
            title="No applications yet"
            description="Head to Find Jobs and apply to roles that match your resume."
            action={<Link to="/app/jobs" className="btn-primary">Find Jobs</Link>}
          />
        </div>
      ) : (
        <>
          <div className="grid grid-cols-3 gap-3">
            <div className="card p-4 text-center">
              <p className="text-2xl font-extrabold text-sky-600">{counts.applied}</p>
              <p className="text-xs font-medium text-slate-400">Applied</p>
            </div>
            <div className="card p-4 text-center">
              <p className="text-2xl font-extrabold text-emerald-600">{counts.shortlisted}</p>
              <p className="text-xs font-medium text-slate-400">Shortlisted</p>
            </div>
            <div className="card p-4 text-center">
              <p className="text-2xl font-extrabold text-rose-500">{counts.rejected}</p>
              <p className="text-xs font-medium text-slate-400">Rejected</p>
            </div>
          </div>

          <div className="space-y-3">
            {apps.map((app) => (
              <div key={app.id} className="card p-5 animate-fade-in">
                <div className="flex gap-5">
                  <div className="hidden sm:block shrink-0">
                    <ScoreRing score={app.score} size={76} label="match" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <h3 className="font-bold text-slate-800">{app.job?.title}</h3>
                        <p className="text-xs text-slate-400">
                          Applied {new Date(app.applied_at).toLocaleDateString()}
                        </p>
                      </div>
                      <StatusBadge status={app.status} />
                    </div>

                    <div className="mt-2.5 flex flex-wrap gap-1">
                      {app.matched_skills.slice(0, 6).map((s) => (
                        <Badge key={s} tone="green">{s}</Badge>
                      ))}
                      {app.missing_skills.slice(0, 4).map((s) => (
                        <Badge key={s} tone="red">{s}</Badge>
                      ))}
                    </div>

                    <div className="mt-3 flex items-center justify-between border-t border-slate-100 pt-3">
                      <Timeline status={app.status} />
                      <span className="text-xs text-slate-400 flex items-center gap-1">
                        <Icon name="sparkles" className="w-3.5 h-3.5" />
                        Semantic {app.semantic_score.toFixed(0)}%
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
