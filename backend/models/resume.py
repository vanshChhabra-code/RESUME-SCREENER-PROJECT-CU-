import os
from datetime import datetime
from sqlalchemy import event
from sqlalchemy.dialects.mysql import LONGTEXT
from extensions import db

# Generic TEXT everywhere, but LONGTEXT on MySQL so large resumes aren't truncated.
ResumeText = db.Text().with_variant(LONGTEXT, "mysql")


def _as_list(value):
    if not value:
        return []
    return [s.strip() for s in value.split(",") if s.strip()]


class Resume(db.Model):
    __tablename__ = "resumes"

    id = db.Column(db.Integer, primary_key=True)
    # The user who uploaded this resume (a candidate, or a recruiter for bulk).
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    file_path = db.Column(db.String(500), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    parsed_text = db.Column(ResumeText, nullable=False)

    # --- Structured data extracted by the resume parser ---
    full_name = db.Column(db.String(200))
    email = db.Column(db.String(200))
    phone = db.Column(db.String(60))
    extracted_skills = db.Column(db.Text)        # comma-separated
    education = db.Column(db.Text)               # comma-separated
    experience_years = db.Column(db.Float, default=0.0)
    ats_score = db.Column(db.Float, default=0.0)

    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship(
        "Application", backref="resume", lazy=True, cascade="all, delete-orphan"
    )

    def skills_list(self) -> list:
        return _as_list(self.extracted_skills)

    def education_list(self) -> list:
        return _as_list(self.education)

    def to_dict(self, include_text: bool = False) -> dict:
        data = {
            "id": self.id,
            "owner_id": self.owner_id,
            "original_filename": self.original_filename,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "skills": self.skills_list(),
            "education": self.education_list(),
            "experience_years": self.experience_years or 0.0,
            "ats_score": round(self.ats_score or 0.0, 1),
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
        }
        if include_text:
            data["parsed_text"] = self.parsed_text
        return data


@event.listens_for(Resume, "after_delete")
def _remove_resume_file(mapper, connection, target):
    """Delete the resume's PDF from disk when its row is removed.

    Fires for direct deletes and cascade deletes (e.g. when a user is
    deleted), so uploads/ doesn't accumulate orphaned files.
    """
    path = target.file_path
    if path and os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass
