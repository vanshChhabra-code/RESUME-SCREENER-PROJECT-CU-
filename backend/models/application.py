from datetime import datetime
from extensions import db

STATUSES = ("applied", "shortlisted", "rejected")
SOURCES = ("self", "bulk")


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    # Set when a registered candidate self-applies; NULL for recruiter
    # bulk-uploaded resumes of external candidates.
    candidate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id"), nullable=False)

    # Denormalized applicant identity (from resume parse) — used when there
    # is no linked candidate account (bulk uploads).
    applicant_name = db.Column(db.String(200))
    applicant_email = db.Column(db.String(200))

    # --- Scoring breakdown ---
    score = db.Column(db.Float, nullable=False, default=0.0)
    semantic_score = db.Column(db.Float, default=0.0)
    skill_match_score = db.Column(db.Float, default=0.0)
    matched_skills = db.Column(db.Text)          # comma-separated
    missing_skills = db.Column(db.Text)          # comma-separated

    # --- Recruiter workflow ---
    status = db.Column(db.Enum(*STATUSES), nullable=False, default="applied")
    recruiter_notes = db.Column(db.Text)
    source = db.Column(db.Enum(*SOURCES), nullable=False, default="self")

    # AI-tailored resume text used for this application (if the candidate
    # chose to tailor their resume to the job before applying).
    tailored_resume_text = db.Column(db.Text)

    applied_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("candidate_id", "job_id", name="uq_candidate_job"),
    )

    @staticmethod
    def _as_list(value):
        if not value:
            return []
        return [s.strip() for s in value.split(",") if s.strip()]

    def display_name(self) -> str:
        if self.candidate:
            return self.candidate.name
        return self.applicant_name or "Unknown Applicant"

    def display_email(self) -> str:
        if self.candidate:
            return self.candidate.email
        return self.applicant_email or ""

    def to_dict(self, include_job: bool = False, include_applicant: bool = False) -> dict:
        data = {
            "id": self.id,
            "job_id": self.job_id,
            "candidate_id": self.candidate_id,
            "resume_id": self.resume_id,
            "score": round(self.score, 2),
            "semantic_score": round(self.semantic_score or 0.0, 2),
            "skill_match_score": round(self.skill_match_score or 0.0, 2),
            "matched_skills": self._as_list(self.matched_skills),
            "missing_skills": self._as_list(self.missing_skills),
            "status": self.status,
            "recruiter_notes": self.recruiter_notes or "",
            "source": self.source,
            "is_tailored": bool(self.tailored_resume_text),
            "applied_at": self.applied_at.isoformat() if self.applied_at else None,
        }
        if include_job and self.job:
            data["job"] = {"id": self.job.id, "title": self.job.title}
        if include_applicant:
            data["applicant"] = {
                "name": self.display_name(),
                "email": self.display_email(),
                "is_registered": self.candidate_id is not None,
            }
        return data
