import os
import uuid
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from werkzeug.utils import secure_filename
from sqlalchemy.orm import joinedload
from extensions import db
from models import Resume, Job, Application
from ml.semantic_scorer import calculate_match, score_resume_against_jobs
from ml.resume_parser import parse_resume
from ml.ats import evaluate_ats
from ml.llm import tailor_resume
from utils.decorators import role_required, get_current_user
from utils.pdf_parser import extract_text_from_pdf, allowed_file

DEFAULT_FILENAME = "resume.pdf"

bp = Blueprint("resumes", __name__, url_prefix="/api/resumes")


def _save_and_parse(file, owner_id):
    """Persist an uploaded PDF, extract text, parse it, and return a Resume.

    Returns (resume, None) on success or (None, (json, status)) on failure.
    The Resume is added to the session but NOT committed.
    """
    allowed = current_app.config["ALLOWED_EXTENSIONS"]
    if not allowed_file(file.filename, allowed):
        return None, (jsonify({"error": f"only {sorted(allowed)} files allowed"}), 400)

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)

    original = secure_filename(file.filename) or DEFAULT_FILENAME
    unique_name = f"{uuid.uuid4().hex}_{original}"
    save_path = os.path.join(upload_folder, unique_name)
    file.save(save_path)

    try:
        parsed_text = extract_text_from_pdf(save_path)
    except Exception as e:  # noqa: BLE001
        os.remove(save_path)
        return None, (jsonify({"error": f"failed to parse PDF: {e}"}), 400)

    if not parsed_text.strip():
        os.remove(save_path)
        return None, (jsonify({"error": "could not extract any text from PDF"}), 400)

    parsed = parse_resume(parsed_text)
    report = evaluate_ats(parsed, parsed_text)

    resume = Resume(
        owner_id=owner_id,
        file_path=save_path,
        original_filename=original,
        parsed_text=parsed_text,
        full_name=parsed["full_name"],
        email=parsed["email"],
        phone=parsed["phone"],
        extracted_skills=",".join(parsed["skills"]),
        education=",".join(parsed["education"]),
        experience_years=parsed["experience_years"],
        ats_score=report["ats_score"],
    )
    db.session.add(resume)
    return resume, None


@bp.post("/upload")
@role_required("candidate")
def upload_resume():
    user = get_current_user()
    if "file" not in request.files:
        return jsonify({"error": "file field is required"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "no file selected"}), 400

    resume, err = _save_and_parse(file, owner_id=user.id)
    if err:
        return err

    db.session.commit()
    return jsonify({"resume": resume.to_dict()}), 201


@bp.get("/mine")
@role_required("candidate")
def my_resumes():
    user = get_current_user()
    resumes = (
        Resume.query.filter_by(owner_id=user.id)
        .order_by(Resume.uploaded_at.desc())
        .all()
    )
    return jsonify({"resumes": [r.to_dict() for r in resumes]})


@bp.get("/<int:resume_id>/insights")
@role_required("candidate")
def resume_insights(resume_id):
    """Structured parse + quality analysis + improvement suggestions.

    Optional ?job_id=N folds in skills missing for that specific job.
    """
    user = get_current_user()
    resume = db.session.get(Resume, resume_id)
    if not resume:
        return jsonify({"error": "resume not found"}), 404
    if resume.owner_id != user.id:
        return jsonify({"error": "forbidden"}), 403

    parsed = parse_resume(resume.parsed_text)

    match = None
    job = None
    job_id = request.args.get("job_id", type=int)
    if job_id:
        job = db.session.get(Job, job_id)
        if job:
            match = calculate_match(
                resume.parsed_text, job.description, job.skills_list()
            )

    report = evaluate_ats(parsed, resume.parsed_text, job)

    return jsonify({
        "resume": resume.to_dict(),
        "parsed": parsed,
        "ats": report,
        "match": match,
    })


@bp.get("/recommendations")
@role_required("candidate")
def job_recommendations():
    """Rank every open job by how well the candidate's best resume fits."""
    user = get_current_user()
    resume = (
        Resume.query.filter_by(owner_id=user.id)
        .order_by(Resume.uploaded_at.desc())
        .first()
    )
    if not resume:
        return jsonify({"recommendations": [], "resume": None,
                        "message": "Upload a resume to get job recommendations"})

    jobs = Job.query.order_by(Job.created_at.desc()).all()
    applied_job_ids = {
        row.job_id for row in
        Application.query.with_entities(Application.job_id)
        .filter_by(candidate_id=user.id).all()
    }

    # Single batched encode for the resume against every job
    matches = score_resume_against_jobs(resume.parsed_text, jobs)

    recs = []
    for job, match in zip(jobs, matches):
        recs.append({
            "job": job.to_dict(include_recruiter=True),
            "score": match["score"],
            "semantic_score": match["semantic_score"],
            "skill_match_score": match["skill_match_score"],
            "matched_skills": match["matched_skills"],
            "missing_skills": match["missing_skills"],
            "already_applied": job.id in applied_job_ids,
        })

    recs.sort(key=lambda r: r["score"], reverse=True)
    return jsonify({
        "recommendations": recs,
        "resume": resume.to_dict(),
    })


@bp.post("/apply")
@role_required("candidate")
def apply_to_job():
    """Score a resume against a job and save the application."""
    user = get_current_user()
    data = request.get_json() or {}
    resume_id = data.get("resume_id")
    job_id = data.get("job_id")

    if not resume_id or not job_id:
        return jsonify({"error": "resume_id and job_id are required"}), 400

    resume = db.session.get(Resume, resume_id)
    if not resume:
        return jsonify({"error": "resume not found"}), 404
    job = db.session.get(Job, job_id)
    if not job:
        return jsonify({"error": "job not found"}), 404
    if resume.owner_id != user.id:
        return jsonify({"error": "this resume does not belong to you"}), 403

    # If the candidate tailored their resume, score and store that version
    tailored_text = (data.get("tailored_text") or "").strip()
    score_text = tailored_text or resume.parsed_text

    result = calculate_match(score_text, job.description, job.skills_list())
    existing = Application.query.filter_by(
        candidate_id=user.id, job_id=job.id
    ).first()

    if existing:
        application = existing
    else:
        application = Application(candidate_id=user.id, job_id=job.id, source="self")
        db.session.add(application)

    application.resume_id = resume.id
    application.applicant_name = resume.full_name or user.name
    application.applicant_email = resume.email or user.email
    application.score = result["score"]
    application.semantic_score = result["semantic_score"]
    application.skill_match_score = result["skill_match_score"]
    application.matched_skills = ",".join(result["matched_skills"])
    application.missing_skills = ",".join(result["missing_skills"])
    application.tailored_resume_text = tailored_text or None

    db.session.commit()
    return jsonify({
        "application": application.to_dict(include_job=True),
        "method": result["method"],
    }), 201


@bp.post("/tailor")
@role_required("candidate")
def tailor():
    """AI-rewrite a resume to better fit a specific job (Ollama LLM)."""
    user = get_current_user()
    data = request.get_json() or {}
    resume_id = data.get("resume_id")
    job_id = data.get("job_id")
    if not resume_id or not job_id:
        return jsonify({"error": "resume_id and job_id are required"}), 400

    resume = db.session.get(Resume, resume_id)
    if not resume:
        return jsonify({"error": "resume not found"}), 404
    job = db.session.get(Job, job_id)
    if not job:
        return jsonify({"error": "job not found"}), 404
    if resume.owner_id != user.id:
        return jsonify({"error": "this resume does not belong to you"}), 403

    match = calculate_match(resume.parsed_text, job.description, job.skills_list())
    result = tailor_resume(
        resume.parsed_text, job.title, job.description, match["missing_skills"]
    )
    return jsonify({
        "tailored_text": result["tailored_text"],
        "original_text": resume.parsed_text,
        "method": result["method"],
    })


@bp.get("/applications/mine")
@role_required("candidate")
def my_applications():
    user = get_current_user()
    apps = (
        Application.query.options(joinedload(Application.job))
        .filter_by(candidate_id=user.id)
        .order_by(Application.applied_at.desc())
        .all()
    )
    return jsonify({"applications": [a.to_dict(include_job=True) for a in apps]})


@bp.get("/<int:resume_id>/download")
@role_required("candidate", "recruiter", "admin")
def download_resume(resume_id):
    user = get_current_user()
    resume = db.session.get(Resume, resume_id)
    if not resume:
        return jsonify({"error": "resume not found"}), 404

    if user.role == "candidate":
        if resume.owner_id != user.id:
            return jsonify({"error": "forbidden"}), 403
    elif user.role == "recruiter":
        # Allowed if this resume is attached to an application on the
        # recruiter's own jobs.
        linked = (
            db.session.query(Application.id)
            .join(Job, Application.job_id == Job.id)
            .filter(Application.resume_id == resume.id,
                    Job.recruiter_id == user.id)
            .first()
        )
        if not linked:
            return jsonify({"error": "forbidden"}), 403
    # admin: unrestricted

    directory, filename = os.path.split(resume.file_path)
    return send_from_directory(
        directory, filename, as_attachment=True,
        download_name=resume.original_filename or DEFAULT_FILENAME,
    )
