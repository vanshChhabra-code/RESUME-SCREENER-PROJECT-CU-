from datetime import datetime
from extensions import db


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    recruiter_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    required_skills = db.Column(db.Text, nullable=False)  # comma-separated
    experience_required = db.Column(db.String(60))        # e.g. "2-4 years"
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship("Application", backref="job", lazy=True, cascade="all, delete-orphan")

    def skills_list(self) -> list:
        return [s.strip() for s in self.required_skills.split(",") if s.strip()]

    def to_dict(self, include_recruiter: bool = False) -> dict:
        data = {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "required_skills": self.skills_list(),
            "experience_required": self.experience_required,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_recruiter and self.recruiter:
            data["recruiter"] = {"id": self.recruiter.id, "name": self.recruiter.name}
            if self.recruiter.recruiter_profile:
                data["recruiter"]["company"] = (
                    self.recruiter.recruiter_profile.company_name
                )
        return data
