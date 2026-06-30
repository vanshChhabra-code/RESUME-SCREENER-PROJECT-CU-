from flask import Blueprint, request, jsonify
from extensions import db
from models import Application, Job
from models.application import STATUSES
from utils.decorators import role_required, get_current_user

bp = Blueprint("applications", __name__, url_prefix="/api/applications")


def _load_for_recruiter(application_id):
    """Fetch an application, ensuring the current recruiter owns its job."""
    user = get_current_user()
    application = db.session.get(Application, application_id)
    if not application:
        return None, (jsonify({"error": "application not found"}), 404)
    job = db.session.get(Job, application.job_id)
    if user.role == "recruiter" and (not job or job.recruiter_id != user.id):
        return None, (jsonify({"error": "forbidden"}), 403)
    return application, None


@bp.patch("/<int:application_id>")
@role_required("recruiter", "admin")
def update_application(application_id):
    """Update an application's status and/or recruiter notes."""
    application, err = _load_for_recruiter(application_id)
    if err:
        return err

    data = request.get_json() or {}
    changed = False

    if "status" in data:
        status = (data.get("status") or "").strip().lower()
        if status not in STATUSES:
            return jsonify({"error": f"status must be one of {list(STATUSES)}"}), 400
        application.status = status
        changed = True

    if "recruiter_notes" in data:
        application.recruiter_notes = (data.get("recruiter_notes") or "").strip()
        changed = True

    if not changed:
        return jsonify({"error": "nothing to update"}), 400

    db.session.commit()
    return jsonify({"application": application.to_dict(include_applicant=True)})


@bp.get("/<int:application_id>")
@role_required("recruiter", "admin")
def get_application(application_id):
    application, err = _load_for_recruiter(application_id)
    if err:
        return err
    data = application.to_dict(include_applicant=True, include_job=True)
    return jsonify({"application": data})
