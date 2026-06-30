"""
Demo data seeder for the Resume Screener.

Wipes the database, then creates a realistic set of users, jobs, resumes
(as actual generated PDFs), applications, and recruiter workflow states.

Run:  ./venv/bin/python seed.py
"""
import os
import warnings

warnings.filterwarnings("ignore")

from fpdf import FPDF  # noqa: E402

from app import app  # noqa: E402
from extensions import db  # noqa: E402
from models import (  # noqa: E402
    User, Job, Resume, Application, CandidateProfile, RecruiterProfile,
)
from ml.resume_parser import parse_resume  # noqa: E402
from ml.ats import evaluate_ats  # noqa: E402
from ml.semantic_scorer import calculate_match  # noqa: E402

UPLOAD_DIR = app.config["UPLOAD_FOLDER"]


# --------------------------------------------------------------------------
# Resume content (realistic, parseable text)
# --------------------------------------------------------------------------
RESUMES = {
    "aarav": """Aarav Sharma
aarav.sharma@email.com | +91 98765 43210 | linkedin.com/in/aaravsharma | github.com/aaravsharma

Summary
Machine Learning Engineer with 4 years of experience building and deploying
production ML systems. Specialized in natural language processing and predictive
modeling, with a focus on turning data into measurable business impact.

Skills
Python, Machine Learning, Deep Learning, TensorFlow, PyTorch, NLP, scikit-learn,
Pandas, NumPy, SQL, Data Analysis, Data Visualization, Git, Docker, AWS, Statistics

Experience
Senior ML Engineer - InsightAI (2022 - Present)
- Developed an NLP pipeline that improved document classification accuracy by 32%
- Built and deployed 6 machine learning models serving 500000 daily predictions
- Led a team of 3 engineers and mentored 2 junior data scientists
- Optimized model inference latency by 45% using quantization techniques

ML Engineer - DataWorks (2020 - 2022)
- Implemented a recommendation engine that increased user engagement by 18%
- Automated data preprocessing, reducing pipeline runtime by 60%
- Designed A/B testing framework adopted across 4 product teams

Education
Master of Computer Applications (MCA) - 2020
Bachelor of Computer Applications (BCA) - 2018

Projects
- Resume screening system using TF-IDF and transformer embeddings
- Sentiment analysis dashboard analyzing over 1 million customer reviews
""",
    "priya": """Priya Patel
priya.patel@email.com | +91 91234 56789 | linkedin.com/in/priyapatel

Summary
Frontend Developer with 3 years of experience crafting responsive, accessible
web interfaces. Strong eye for design systems and component architecture.

Skills
React, JavaScript, TypeScript, Redux, HTML, CSS, Tailwind, Next.js, Bootstrap,
Webpack, Git, Jest, Figma

Experience
Frontend Developer - PixelCraft (2021 - Present)
- Built a component library used across 12 internal applications
- Improved Lighthouse performance score from 64 to 95
- Migrated a legacy jQuery codebase to React, cutting bundle size by 40%
- Implemented responsive layouts increasing mobile conversions by 22%

Junior Frontend Developer - WebNest (2020 - 2021)
- Developed reusable UI components and integrated REST APIs
- Collaborated with designers to deliver pixel-perfect interfaces

Education
Bachelor of Technology (B.Tech) in Computer Science - 2020

Projects
- E-commerce storefront built with Next.js and Tailwind
- Real-time dashboard with interactive data visualization
""",
    "rohan": """Rohan Verma
rohan.verma@email.com | +91 99887 76655 | github.com/rohanverma

Summary
Full Stack Developer with 5 years of experience delivering end-to-end web
applications. Comfortable across frontend, backend, and cloud infrastructure.

Skills
Python, Flask, Django, React, JavaScript, PostgreSQL, MongoDB, Docker, AWS,
Git, REST API, Redis, Linux, CI/CD

Experience
Full Stack Developer - CloudByte (2021 - Present)
- Designed and shipped 3 customer-facing products from scratch
- Built REST APIs handling 2 million requests per day
- Reduced infrastructure costs by 35% by containerizing services with Docker
- Set up CI/CD pipelines cutting deployment time from 2 hours to 15 minutes

Software Engineer - AppForge (2019 - 2021)
- Developed booking platform serving 50000 active users
- Implemented payment integration and improved checkout completion by 27%

Education
Bachelor of Technology (B.Tech) in Information Technology - 2019

Projects
- Job board platform with role-based access control
- Inventory management system with real-time analytics
""",
    "sneha": """Sneha Reddy
sneha.reddy@email.com | +91 90011 22334 | linkedin.com/in/snehareddy

Summary
Backend Developer with 2 years of experience building scalable Java services
and REST APIs. Keen interest in microservices and clean architecture.

Skills
Java, Spring Boot, MySQL, REST API, Git, Docker, Postman, Agile

Experience
Backend Developer - FinServe Solutions (2022 - Present)
- Built REST APIs for a banking application processing 100000 transactions daily
- Developed microservices with Spring Boot, improving system reliability
- Wrote unit tests achieving 85% code coverage

Education
Master of Computer Applications (MCA) - 2022
Bachelor of Science (B.Sc) in Computer Science - 2020

Projects
- Library management system with Spring Boot and MySQL
- Online quiz application with REST API backend
""",
    "karan": """Karan Singh
karan.singh@email.com

Objective
Looking for a job in software development.

Skills
HTML, CSS, Python

Education
Bachelor of Computer Applications (BCA) - 2024

Projects
- College website made with HTML and CSS
""",
}

# External resumes for the recruiter bulk-upload demo
BULK_RESUMES = {
    "vikram": """Vikram Joshi
vikram.joshi@email.com | +91 98000 11122

Summary
Data Scientist with 3 years of experience in machine learning and analytics.

Skills
Python, Machine Learning, Pandas, NumPy, SQL, TensorFlow, NLP, Data Analysis,
Data Visualization, Statistics

Experience
Data Scientist - QuantEdge (2021 - Present)
- Built predictive models improving forecast accuracy by 28%
- Created NLP models for text classification across 200000 documents

Education
Master of Computer Applications (MCA) - 2021
""",
    "neha": """Neha Gupta
neha.gupta@email.com | +91 97000 33344

Summary
Junior Machine Learning enthusiast with strong Python fundamentals.

Skills
Python, Pandas, NumPy, SQL, Machine Learning, scikit-learn

Experience
ML Intern - StartupX (2023 - 2024)
- Assisted in building data pipelines and training basic models
- Performed exploratory data analysis on customer datasets

Education
Bachelor of Technology (B.Tech) in Computer Science - 2023
""",
}


def make_pdf(text: str, path: str) -> None:
    """Render resume text into a simple PDF file."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    for line in text.split("\n"):
        if line.strip():
            # new_x=LMARGIN / new_y=NEXT so the cursor returns to the
            # left margin on the next line between multi_cell calls.
            pdf.multi_cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.ln(3)
    pdf.output(path)


def create_resume(owner, key, text) -> Resume:
    """Generate a PDF, parse it, and persist a Resume row."""
    filename = f"{key}_resume.pdf"
    path = os.path.join(UPLOAD_DIR, f"seed_{filename}")
    make_pdf(text, path)

    parsed = parse_resume(text)
    report = evaluate_ats(parsed, text)
    resume = Resume(
        owner_id=owner.id,
        file_path=path,
        original_filename=filename,
        parsed_text=text,
        full_name=parsed["full_name"],
        email=parsed["email"],
        phone=parsed["phone"],
        extracted_skills=",".join(parsed["skills"]),
        education=",".join(parsed["education"]),
        experience_years=parsed["experience_years"],
        ats_score=report["ats_score"],
    )
    db.session.add(resume)
    db.session.flush()
    return resume


def apply(candidate, resume, job, source="self", status="applied"):
    """Score a resume against a job and create an Application."""
    result = calculate_match(resume.parsed_text, job.description, job.skills_list())
    application = Application(
        candidate_id=candidate.id if candidate else None,
        job_id=job.id,
        resume_id=resume.id,
        applicant_name=resume.full_name,
        applicant_email=resume.email,
        score=result["score"],
        semantic_score=result["semantic_score"],
        skill_match_score=result["skill_match_score"],
        matched_skills=",".join(result["matched_skills"]),
        missing_skills=",".join(result["missing_skills"]),
        status=status,
        source=source,
    )
    db.session.add(application)
    db.session.flush()
    return application


def run():
    with app.app_context():
        print("Resetting database...")
        db.drop_all()
        db.create_all()

        # Clear previously generated/uploaded PDFs so uploads/ stays tidy
        for fname in os.listdir(UPLOAD_DIR):
            if fname.lower().endswith(".pdf"):
                try:
                    os.remove(os.path.join(UPLOAD_DIR, fname))
                except OSError:
                    pass

        # --- Users ---
        admin = User(name="System Admin", email="admin@demo.com", role="admin")
        admin.set_password("admin123")

        rec1 = User(name="Meera Iyer", email="meera@techcorp.com", role="recruiter")
        rec1.set_password("pass123")
        rec2 = User(name="Arjun Nair", email="arjun@datalabs.com", role="recruiter")
        rec2.set_password("pass123")

        candidates = {}
        cand_info = [
            ("aarav", "Aarav Sharma", "aarav@demo.com"),
            ("priya", "Priya Patel", "priya@demo.com"),
            ("rohan", "Rohan Verma", "rohan@demo.com"),
            ("sneha", "Sneha Reddy", "sneha@demo.com"),
            ("karan", "Karan Singh", "karan@demo.com"),
        ]
        for key, name, email in cand_info:
            u = User(name=name, email=email, role="candidate")
            u.set_password("pass123")
            candidates[key] = u
            db.session.add(u)

        db.session.add_all([admin, rec1, rec2])
        db.session.commit()
        print(f"Created {2 + len(candidates) + 1} users")

        # --- Recruiter company profiles ---
        db.session.add(RecruiterProfile(
            user_id=rec1.id, company_name="TechCorp",
            company_type="Product-based", company_website="techcorp.example.com",
            designation="Talent Acquisition Lead",
            company_description="A product company building developer tools.",
        ))
        db.session.add(RecruiterProfile(
            user_id=rec2.id, company_name="DataLabs",
            company_type="Software", company_website="datalabs.example.com",
            designation="Senior Technical Recruiter",
            company_description="A software firm specialising in data platforms.",
        ))

        # --- Candidate profiles ---
        profiles = {
            "aarav": dict(age=27, gender="Male", address="Bengaluru, India",
                          highest_qualification="Master's",
                          bachelors_degree="BCA", bachelors_year=2018,
                          masters_degree="MCA", masters_year=2020,
                          total_experience_years=4,
                          desired_titles="Machine Learning Engineer,Data Scientist",
                          skills="Python,Machine Learning,NLP,TensorFlow,SQL"),
            "priya": dict(age=25, gender="Female", address="Pune, India",
                          highest_qualification="Bachelor's",
                          bachelors_degree="B.Tech Computer Science",
                          bachelors_year=2020, total_experience_years=3,
                          desired_titles="Frontend Developer,UI Engineer",
                          skills="React,JavaScript,TypeScript,CSS,Redux"),
            "rohan": dict(age=28, gender="Male", address="Hyderabad, India",
                          highest_qualification="Bachelor's",
                          bachelors_degree="B.Tech Information Technology",
                          bachelors_year=2019, total_experience_years=5,
                          desired_titles="Full Stack Developer,Backend Developer",
                          skills="Python,Flask,React,PostgreSQL,Docker,AWS"),
            "sneha": dict(age=24, gender="Female", address="Chennai, India",
                          highest_qualification="Master's",
                          bachelors_degree="B.Sc Computer Science",
                          bachelors_year=2020, masters_degree="MCA",
                          masters_year=2022, total_experience_years=2,
                          desired_titles="Java Backend Developer,Software Engineer",
                          skills="Java,Spring Boot,MySQL,REST API"),
            "karan": dict(age=22, gender="Male", address="New Delhi, India",
                          highest_qualification="Bachelor's",
                          bachelors_degree="BCA", bachelors_year=2024,
                          total_experience_years=0,
                          desired_titles="Frontend Developer",
                          skills="HTML,CSS,Python"),
        }
        for key, fields in profiles.items():
            db.session.add(CandidateProfile(user_id=candidates[key].id, **fields))
        db.session.commit()
        print(f"Created {2 + len(profiles)} profiles")

        # --- Jobs ---
        jobs_data = [
            (rec1, "Machine Learning Engineer", "3-5 years",
             "We are hiring a Machine Learning Engineer to design, train and "
             "deploy predictive models. You will work on natural language "
             "processing, build data pipelines, and ship models to production. "
             "Strong Python and a solid grasp of deep learning frameworks are "
             "essential. Experience with NLP and model deployment is a big plus.",
             ["Python", "Machine Learning", "TensorFlow", "NLP", "Pandas", "SQL"]),
            (rec1, "Senior Frontend Developer", "4-6 years",
             "Join our product team as a Senior Frontend Developer. You will "
             "build responsive, accessible user interfaces, own our component "
             "library, and mentor junior developers. We value clean React code, "
             "strong TypeScript skills, and an eye for design and performance.",
             ["React", "JavaScript", "TypeScript", "Redux", "CSS", "HTML"]),
            (rec1, "Full Stack Developer", "3-6 years",
             "We need a Full Stack Developer comfortable across the entire web "
             "stack. You will build REST APIs with Flask, craft React frontends, "
             "manage PostgreSQL databases, and deploy containerized services to "
             "AWS. Ownership and end-to-end delivery are what we look for.",
             ["Python", "Flask", "React", "PostgreSQL", "Docker", "AWS"]),
            (rec2, "Java Backend Developer", "1-3 years",
             "Looking for a Java Backend Developer to build scalable banking "
             "services. You will design REST APIs, develop microservices with "
             "Spring Boot, and work with MySQL databases. Clean architecture "
             "and reliable, well-tested code are top priorities.",
             ["Java", "Spring Boot", "MySQL", "REST API", "Microservices"]),
            (rec2, "Data Analyst", "2-4 years",
             "We are seeking a Data Analyst to turn raw data into actionable "
             "insight. You will write SQL queries, analyze datasets with Python "
             "and Pandas, and build dashboards. Strong statistics knowledge and "
             "data visualization skills with Tableau are required.",
             ["SQL", "Python", "Pandas", "Data Visualization", "Tableau", "Statistics"]),
            (rec2, "DevOps Engineer", "3-5 years",
             "Hiring a DevOps Engineer to own our cloud infrastructure and "
             "delivery pipelines. You will manage Docker and Kubernetes, "
             "automate CI/CD with Jenkins, provision infrastructure with "
             "Terraform, and keep our Linux-based AWS environment healthy.",
             ["Docker", "Kubernetes", "AWS", "CI/CD", "Jenkins", "Linux", "Terraform"]),
        ]
        jobs = {}
        for recruiter, title, experience, desc, skills in jobs_data:
            job = Job(recruiter_id=recruiter.id, title=title,
                      description=desc, required_skills=",".join(skills),
                      experience_required=experience)
            db.session.add(job)
            db.session.flush()
            jobs[title] = job
        db.session.commit()
        print(f"Created {len(jobs)} jobs")

        # --- Resumes ---
        resumes = {}
        for key, text in RESUMES.items():
            resumes[key] = create_resume(candidates[key], key, text)
        db.session.commit()
        print(f"Created {len(resumes)} candidate resumes")

        # --- Self applications ---
        plan = [
            ("aarav", "Machine Learning Engineer", "shortlisted"),
            ("aarav", "Data Analyst", "applied"),
            ("aarav", "Full Stack Developer", "applied"),
            ("priya", "Senior Frontend Developer", "shortlisted"),
            ("priya", "Full Stack Developer", "applied"),
            ("rohan", "Full Stack Developer", "shortlisted"),
            ("rohan", "DevOps Engineer", "applied"),
            ("rohan", "Machine Learning Engineer", "applied"),
            ("sneha", "Java Backend Developer", "shortlisted"),
            ("sneha", "Full Stack Developer", "applied"),
            ("karan", "Senior Frontend Developer", "rejected"),
            ("karan", "Full Stack Developer", "applied"),
        ]
        for cand_key, job_title, status in plan:
            apply(candidates[cand_key], resumes[cand_key], jobs[job_title],
                  source="self", status=status)
        db.session.commit()
        print(f"Created {len(plan)} self-applications")

        # --- Bulk-uploaded (recruiter-sourced) applications ---
        ml_job = jobs["Machine Learning Engineer"]
        bulk_count = 0
        for key, text in BULK_RESUMES.items():
            resume = create_resume(rec1, key, text)
            apply(None, resume, ml_job, source="bulk", status="applied")
            bulk_count += 1
        db.session.commit()
        print(f"Created {bulk_count} bulk-uploaded applications")

        print("\n" + "=" * 52)
        print("  SEED COMPLETE - login credentials")
        print("=" * 52)
        print("  Admin      : admin@demo.com        / admin123")
        print("  Recruiter  : meera@techcorp.com    / pass123")
        print("  Recruiter  : arjun@datalabs.com    / pass123")
        print("  Candidate  : aarav@demo.com        / pass123")
        print("  Candidate  : priya@demo.com        / pass123")
        print("  Candidate  : rohan@demo.com        / pass123")
        print("  Candidate  : sneha@demo.com        / pass123")
        print("  Candidate  : karan@demo.com        / pass123")
        print("=" * 52)


if __name__ == "__main__":
    run()
