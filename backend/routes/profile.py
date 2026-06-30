from flask import Blueprint, request, jsonify
from extensions import db
from models import CandidateProfile, RecruiterProfile
from utils.decorators import role_required, get_current_user

bp = Blueprint("profile", __name__, url_prefix="/api/profile")


def _csv(value):
    """Normalize a list-or-string into a comma-separated string."""
    if isinstance(value, list):
        return ",".join(str(v).strip() for v in value if str(v).strip())
    return str(value or "").strip()


def _int(value):
    try:
        return int(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _float(value):
    try:
        return float(value) if value not in (None, "") else 0.0
    except (TypeError, ValueError):
        return 0.0


def _clean(value):
    return (str(value).strip() or None) if value not in (None, "") else None


@bp.get("")
@role_required("candidate", "recruiter")
def get_profile():
    user = get_current_user()
    profile = (
        user.candidate_profile if user.role == "candidate"
        else user.recruiter_profile
    )
    return jsonify({
        "user": user.to_dict(),
        "profile": profile.to_dict() if profile else None,
    })


@bp.put("")
@role_required("candidate", "recruiter")
def update_profile():
    """Create the profile on first call, update it thereafter."""
    user = get_current_user()
    data = request.get_json() or {}

    if user.role == "candidate":
        profile = user.candidate_profile
        if not profile:
            profile = CandidateProfile(user_id=user.id)
            db.session.add(profile)
        profile.age = _int(data.get("age"))
        profile.gender = _clean(data.get("gender"))
        profile.address = _clean(data.get("address"))
        profile.highest_qualification = _clean(data.get("highest_qualification"))
        profile.bachelors_degree = _clean(data.get("bachelors_degree"))
        profile.bachelors_year = _int(data.get("bachelors_year"))
        profile.masters_degree = _clean(data.get("masters_degree"))
        profile.masters_year = _int(data.get("masters_year"))
        profile.total_experience_years = _float(data.get("total_experience_years"))
        profile.desired_titles = _csv(data.get("desired_titles"))
        profile.skills = _csv(data.get("skills"))
    else:
        profile = user.recruiter_profile
        if not profile:
            profile = RecruiterProfile(user_id=user.id)
            db.session.add(profile)
        profile.company_name = _clean(data.get("company_name"))
        profile.company_type = _clean(data.get("company_type"))
        profile.company_website = _clean(data.get("company_website"))
        profile.company_description = _clean(data.get("company_description"))
        profile.designation = _clean(data.get("designation"))

    db.session.commit()
    return jsonify({"profile": profile.to_dict(), "user": user.to_dict()})
