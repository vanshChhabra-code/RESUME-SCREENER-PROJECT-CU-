from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from sqlalchemy.orm import joinedload
from extensions import db
from models import Job, Application
from ml.semantic_scorer import score_resumes_against_job
from ml.llm import generate_job_description
from utils.decorators import role_required, get_current_user

bp = Blueprint("jobs", __name__, url_prefix="/api/jobs")


def _get_job_or_404(job_id):
    job = db.session.get(Job, job_id)
    if not job:
        return None, (jsonify({"error": "job not found"}), 404)
    return job, None


@bp.get("")
@jwt_required()
def list_jobs():
    """All users can browse available jobs."""
    jobs = Job.query.order_by(Job.created_at.desc()).all()
    return jsonify({"jobs": [j.to_dict(include_recruiter=True) for j in jobs]})


@bp.get("/mine")
@role_required("recruiter")
def my_jobs():
    user = get_current_user()
    jobs = (
        Job.query.filter_by(recruiter_id=user.id)
        .order_by(Job.created_at.desc())
        .all()
    )
    # Single GROUP BY query for all applicant counts (avoids N+1)
    job_ids = [j.id for j in jobs]
    counts = dict(
        db.session.query(Application.job_id, func.count(Application.id))
        .filter(Application.job_id.in_(job_ids or [-1]))
        .group_by(Application.job_id)
        .all()
    )
    result = []
    for job in jobs:
        data = job.to_dict()
        data["applicant_count"] = counts.get(job.id, 0)
        result.append(data)
    return jsonify({"jobs": result})


def _skills_to_str(skills):
    if isinstance(skills, list):
        return ",".join(str(s).strip() for s in skills if str(s).strip())
    return str(skills or "").strip()


@bp.post("")
@role_required("recruiter")
def create_job():
    user = get_current_user()
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    skills_str = _skills_to_str(data.get("required_skills"))

    if not title or not description or not skills_str:
        return jsonify({"error": "title, description and required_skills are required"}), 400

    job = Job(
        recruiter_id=user.id,
        title=title,
        description=description,
        required_skills=skills_str,
        experience_required=(data.get("experience_required") or "").strip() or None,
    )
    db.session.add(job)
    db.session.commit()
    return jsonify({"job": job.to_dict()}), 201


@bp.post("/generate-description")
@role_required("recruiter")
def generate_description():
    """AI-draft a job description from the recruiter's inputs (Ollama LLM)."""
    user = get_current_user()
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 400

    skills = data.get("required_skills") or []
    company = user.recruiter_profile
    result = generate_job_description(
        title=title,
        experience=(data.get("experience_required") or "").strip() or None,
        skills=skills if isinstance(skills, list) else [],
        company_name=company.company_name if company else None,
        company_type=company.company_type if company else None,
        notes=(data.get("notes") or "").strip() or None,
    )
    return jsonify(result)


@bp.get("/<int:job_id>")
@jwt_required()
def get_job(job_id):
    job, err = _get_job_or_404(job_id)
    if err:
        return err
    return jsonify({"job": job.to_dict(include_recruiter=True)})


@bp.delete("/<int:job_id>")
@role_required("recruiter", "admin")
def delete_job(job_id):
    user = get_current_user()
    job, err = _get_job_or_404(job_id)
    if err:
        return err
    if user.role == "recruiter" and job.recruiter_id != user.id:
        return jsonify({"error": "you can only delete your own jobs"}), 403
    db.session.delete(job)
    db.session.commit()
    return jsonify({"message": "job deleted"})


@bp.get("/<int:job_id>/applicants")
@role_required("recruiter", "admin")
def list_applicants(job_id):
    """Ranked applicants for a job, with optional filtering.

    Query params: ?status=shortlisted  &min_score=50  &sort=score|date
    """
    user = get_current_user()
    job, err = _get_job_or_404(job_id)
    if err:
        return err
    if user.role == "recruiter" and job.recruiter_id != user.id:
        return jsonify({"error": "you can only view applicants for your own jobs"}), 403

    # joinedload the candidate so to_dict() doesn't trigger a query per row
    query = (
        Application.query.options(joinedload(Application.candidate))
        .filter_by(job_id=job.id)
    )

    status = request.args.get("status")
    if status in ("applied", "shortlisted", "rejected"):
        query = query.filter_by(status=status)

    min_score = request.args.get("min_score", type=float)
    if min_score is not None:
        query = query.filter(Application.score >= min_score)

    sort = request.args.get("sort", "score")
    if sort == "date":
        query = query.order_by(Application.applied_at.desc())
    else:
        query = query.order_by(Application.score.desc())

    apps = query.all()
    return jsonify({
        "job": job.to_dict(),
        "applicants": [a.to_dict(include_applicant=True) for a in apps],
        "total": len(apps),
    })


@bp.post("/<int:job_id>/bulk-upload")
@role_required("recruiter")
def bulk_upload(job_id):
    """Upload multiple resume PDFs at once; auto-parse, score and rank them."""
    from routes.resumes import _save_and_parse  # local import avoids cycle

    user = get_current_user()
    job, err = _get_job_or_404(job_id)
    if err:
        return err
    if job.recruiter_id != user.id:
        return jsonify({"error": "you can only upload to your own jobs"}), 403

    files = request.files.getlist("files")
    if not files:
        return jsonify({"error": "no files provided (field name: 'files')"}), 400

    # Pass 1 — save and parse every uploaded file
    saved, errors = [], []
    for file in files:
        if not file or file.filename == "":
            continue
        resume, ferr = _save_and_parse(file, owner_id=user.id)
        if ferr:
            body, _status = ferr
            errors.append({"filename": file.filename,
                           "error": body.get_json().get("error")})
            continue
        saved.append((file.filename, resume))

    db.session.flush()  # assign resume IDs

    # Pass 2 — one batched encode scores every resume against this job
    matches = score_resumes_against_job(
        [resume.parsed_text for _, resume in saved],
        job.description,
        job.skills_list(),
    )

    created = []
    for (filename, resume), result in zip(saved, matches):
        application = Application(
            candidate_id=None,
            job_id=job.id,
            resume_id=resume.id,
            applicant_name=resume.full_name or filename,
            applicant_email=resume.email or "",
            score=result["score"],
            semantic_score=result["semantic_score"],
            skill_match_score=result["skill_match_score"],
            matched_skills=",".join(result["matched_skills"]),
            missing_skills=",".join(result["missing_skills"]),
            status="applied",
            source="bulk",
        )
        db.session.add(application)
        db.session.flush()
        created.append(application.to_dict(include_applicant=True))

    db.session.commit()
    created.sort(key=lambda a: a["score"], reverse=True)
    return jsonify({
        "processed": len(created),
        "failed": len(errors),
        "applications": created,
        "errors": errors,
    }), 201
