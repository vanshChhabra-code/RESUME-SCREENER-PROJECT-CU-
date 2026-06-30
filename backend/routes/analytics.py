from collections import Counter
from flask import Blueprint, jsonify
from sqlalchemy import func
from extensions import db
from models import Job, Application, Resume, User
from utils.decorators import role_required, get_current_user

bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")

SCORE_BUCKETS = [
    ("0-20", 0, 20),
    ("20-40", 20, 40),
    ("40-60", 40, 60),
    ("60-80", 60, 80),
    ("80-100", 80, 100.01),
]


def _scoped_data(user):
    """Return (jobs_list, applications_query) scoped to the user's role.

    Jobs are fetched once as a list; applications stay a query so the
    trend endpoint can run a GROUP BY without loading every row.
    """
    if user.role == "admin":
        return Job.query.all(), Application.query
    # recruiter — only their own jobs and the applications to them
    jobs = Job.query.filter_by(recruiter_id=user.id).all()
    job_ids = [j.id for j in jobs] or [-1]
    return jobs, Application.query.filter(Application.job_id.in_(job_ids))


@bp.get("/dashboard")
@role_required("recruiter", "admin")
def dashboard():
    user = get_current_user()
    jobs, apps_q = _scoped_data(user)
    apps = apps_q.all()

    # --- KPIs ---
    scores = [a.score for a in apps]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0
    shortlisted = sum(1 for a in apps if a.status == "shortlisted")

    kpis = {
        "total_jobs": len(jobs),
        "total_applications": len(apps),
        "avg_score": avg_score,
        "shortlisted": shortlisted,
    }
    if user.role == "admin":
        kpis["total_users"] = User.query.count()
        kpis["total_resumes"] = Resume.query.count()
    else:
        # unique applicants for this recruiter
        kpis["total_users"] = len({
            (a.candidate_id or a.applicant_email or a.id) for a in apps
        })
        kpis["total_resumes"] = len({a.resume_id for a in apps})

    # --- Score distribution ---
    score_distribution = []
    for label, lo, hi in SCORE_BUCKETS:
        count = sum(1 for s in scores if lo <= s < hi)
        score_distribution.append({"bucket": label, "count": count})

    # --- Status funnel ---
    status_counts = Counter(a.status for a in apps)
    status_funnel = [
        {"status": s, "count": status_counts.get(s, 0)}
        for s in ("applied", "shortlisted", "rejected")
    ]

    # --- Top demanded skills (from job postings) ---
    skill_counter = Counter()
    for job in jobs:
        for skill in job.skills_list():
            skill_counter[skill] += 1
    top_demanded_skills = [
        {"skill": s, "count": c} for s, c in skill_counter.most_common(10)
    ]

    # --- Applications trend (by day) ---
    trend_rows = (
        apps_q.with_entities(
            func.date(Application.applied_at).label("day"),
            func.count(Application.id).label("count"),
        )
        .group_by(func.date(Application.applied_at))
        .order_by(func.date(Application.applied_at))
        .all()
    )
    applications_trend = [
        {"date": str(row.day), "count": row.count} for row in trend_rows
    ]

    # --- Average score per job (top 8 by applicant volume) ---
    job_perf = []
    for job in jobs:
        job_apps = [a for a in apps if a.job_id == job.id]
        if not job_apps:
            continue
        job_perf.append({
            "job": job.title,
            "applicants": len(job_apps),
            "avg_score": round(
                sum(a.score for a in job_apps) / len(job_apps), 1
            ),
        })
    job_perf.sort(key=lambda j: j["applicants"], reverse=True)

    return jsonify({
        "scope": user.role,
        "kpis": kpis,
        "score_distribution": score_distribution,
        "status_funnel": status_funnel,
        "top_demanded_skills": top_demanded_skills,
        "applications_trend": applications_trend,
        "job_performance": job_perf[:8],
    })
