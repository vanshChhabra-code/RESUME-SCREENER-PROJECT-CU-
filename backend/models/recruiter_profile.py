from datetime import datetime
from extensions import db


class RecruiterProfile(db.Model):
    __tablename__ = "recruiter_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"),
                        unique=True, nullable=False)

    company_name = db.Column(db.String(200))
    company_type = db.Column(db.String(60))   # Product-based / Service-based / ...
    company_website = db.Column(db.String(200))
    company_description = db.Column(db.Text)
    designation = db.Column(db.String(120))   # the recruiter's own role

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "company_name": self.company_name,
            "company_type": self.company_type,
            "company_website": self.company_website,
            "company_description": self.company_description,
            "designation": self.designation,
        }
