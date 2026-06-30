from datetime import datetime
import bcrypt
from extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum("admin", "recruiter", "candidate"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    jobs = db.relationship(
        "Job", backref="recruiter", lazy=True, cascade="all, delete-orphan"
    )
    resumes = db.relationship(
        "Resume", backref="owner", lazy=True, cascade="all, delete-orphan"
    )
    applications = db.relationship(
        "Application", backref="candidate", lazy=True, cascade="all, delete-orphan"
    )
    candidate_profile = db.relationship(
        "CandidateProfile", backref="user", uselist=False,
        cascade="all, delete-orphan"
    )
    recruiter_profile = db.relationship(
        "RecruiterProfile", backref="user", uselist=False,
        cascade="all, delete-orphan"
    )

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(
            password.encode("utf-8"), self.password_hash.encode("utf-8")
        )

    def has_profile(self) -> bool:
        if self.role == "candidate":
            return self.candidate_profile is not None
        if self.role == "recruiter":
            return self.recruiter_profile is not None
        return True  # admins have no profile to complete

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "has_profile": self.has_profile(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
