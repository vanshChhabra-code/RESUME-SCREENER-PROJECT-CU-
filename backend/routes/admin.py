from flask import Blueprint, jsonify, request
from sqlalchemy import func
from extensions import db
from models import User, Job, Resume, Application
from utils.decorators import role_required

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@bp.get("/users")
@role_required("admin")
def list_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify({"users": [u.to_dict() for u in users]})


@bp.delete("/users/<int:user_id>")
@role_required("admin")
def delete_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "user not found"}), 404
    if user.role == "admin":
        return jsonify({"error": "cannot delete another admin"}), 400
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "user deleted"})


@bp.get("/stats")
@role_required("admin")
def stats():
    total_users = User.query.count()
    total_candidates = User.query.filter_by(role="candidate").count()
    total_recruiters = User.query.filter_by(role="recruiter").count()
    total_jobs = Job.query.count()
    total_resumes = Resume.query.count()
    total_applications = Application.query.count()
    avg_score = db.session.query(func.coalesce(func.avg(Application.score), 0.0)).scalar()

    return jsonify({
        "total_users": total_users,
        "total_candidates": total_candidates,
        "total_recruiters": total_recruiters,
        "total_jobs": total_jobs,
        "total_resumes": total_resumes,
        "total_applications": total_applications,
        "average_score": round(float(avg_score), 2),
    })


@bp.get("/jobs")
@role_required("admin")
def all_jobs():
    jobs = Job.query.order_by(Job.created_at.desc()).all()
    return jsonify({"jobs": [j.to_dict(include_recruiter=True) for j in jobs]})


@bp.post("/users")
@role_required("admin")
def create_user():
    """Admin-only endpoint to create new users (including other admins)."""
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    role = (data.get("role") or "").strip().lower()

    if not all([name, email, password, role]):
        return jsonify({"error": "name, email, password, role are required"}), 400
    if role not in {"admin", "recruiter", "candidate"}:
        return jsonify({"error": "invalid role"}), 400
    if len(password) < 6:
        return jsonify({"error": "password must be at least 6 characters"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "email already registered"}), 409

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify({"user": user.to_dict()}), 201
