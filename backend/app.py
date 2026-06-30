import os
from flask import Flask, jsonify
from config import Config
from extensions import db, jwt, cors


def create_app(config_class: type = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Import models so SQLAlchemy registers them before create_all
    from models import (  # noqa: F401
        User, Job, Resume, Application, CandidateProfile, RecruiterProfile,
    )

    # Register blueprints
    from routes.auth import bp as auth_bp
    from routes.jobs import bp as jobs_bp
    from routes.resumes import bp as resumes_bp
    from routes.admin import bp as admin_bp
    from routes.applications import bp as applications_bp
    from routes.analytics import bp as analytics_bp
    from routes.profile import bp as profile_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(resumes_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(applications_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(profile_bp)

    # Ensure tables exist regardless of how the app is launched
    # (python app.py, flask run, gunicorn, etc.)
    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        return jsonify({"name": "Resume Screener API", "status": "ok"})

    @app.get("/api/health")
    def health():
        return jsonify({"status": "healthy"})

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "resource not found"}), 404

    @app.errorhandler(413)
    def too_large(e):
        return jsonify({"error": "file too large (max 5MB)"}), 413

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "internal server error"}), 500

    return app


app = create_app()


if __name__ == "__main__":
    import threading
    from ml.embeddings import warmup

    debug = os.getenv("FLASK_ENV", "production").lower() == "development"
    # Default 5001 — port 5000 is taken by AirPlay Receiver on macOS
    port = int(os.getenv("PORT", 5001))

    # Warm the embedding model in a background thread so the first scoring
    # request isn't stalled by a cold load. In debug mode the reloader
    # spawns a monitor + worker; only warm up in the worker.
    if not debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        threading.Thread(target=warmup, daemon=True).start()

    app.run(host="0.0.0.0", port=port, debug=debug, threaded=True)
