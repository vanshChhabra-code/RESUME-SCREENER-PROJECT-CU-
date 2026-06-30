from datetime import datetime
from extensions import db


def _as_list(value):
    if not value:
        return []
    return [s.strip() for s in value.split(",") if s.strip()]


class CandidateProfile(db.Model):
    __tablename__ = "candidate_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"),
                        unique=True, nullable=False)

    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    address = db.Column(db.String(300))

    # Education
    highest_qualification = db.Column(db.String(60))   # e.g. "Master's"
    bachelors_degree = db.Column(db.String(150))
    bachelors_year = db.Column(db.Integer)
    masters_degree = db.Column(db.String(150))
    masters_year = db.Column(db.Integer)

    total_experience_years = db.Column(db.Float, default=0.0)
    desired_titles = db.Column(db.Text)   # comma-separated job titles wanted
    skills = db.Column(db.Text)           # comma-separated self-declared skills

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow)

    def desired_titles_list(self) -> list:
        return _as_list(self.desired_titles)

    def skills_list(self) -> list:
        return _as_list(self.skills)

    def to_dict(self) -> dict:
        return {
            "age": self.age,
            "gender": self.gender,
            "address": self.address,
            "highest_qualification": self.highest_qualification,
            "bachelors_degree": self.bachelors_degree,
            "bachelors_year": self.bachelors_year,
            "masters_degree": self.masters_degree,
            "masters_year": self.masters_year,
            "total_experience_years": self.total_experience_years or 0.0,
            "desired_titles": self.desired_titles_list(),
            "skills": self.skills_list(),
        }
