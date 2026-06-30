from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from extensions import db
from models import User


def _user_from_jwt():
    """Resolve the User row for the current JWT identity (stored as string)."""
    raw = get_jwt_identity()
    if raw is None:
        return None
    try:
        user_id = int(raw)
    except (TypeError, ValueError):
        return None
    return db.session.get(User, user_id)


def role_required(*allowed_roles):
    """Restrict a route to one or more user roles."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user = _user_from_jwt()
            if not user:
                return jsonify({"error": "User not found"}), 404
            if user.role not in allowed_roles:
                return jsonify({"error": "Forbidden: insufficient permissions"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def get_current_user():
    return _user_from_jwt()
