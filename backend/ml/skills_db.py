"""
Curated skill dictionary used by the resume parser and scorer.

Grouped by category. Multi-word skills are matched separator-insensitively
(e.g. "machine learning" matches "machine-learning").
"""

SKILL_CATEGORIES = {
    "Programming Languages": [
        "Python", "Java", "JavaScript", "TypeScript", "C", "C++", "C#", "Go",
        "Rust", "Ruby", "PHP", "Swift", "Kotlin", "Scala", "R", "MATLAB",
        "Perl", "Dart", "Objective-C",
    ],
    "Web Frontend": [
        "React", "Angular", "Vue", "Next.js", "Redux", "HTML", "CSS",
        "Tailwind", "Bootstrap", "jQuery", "SASS", "Webpack", "Vite",
    ],
    "Web Backend": [
        "Node.js", "Express", "Flask", "Django", "FastAPI", "Spring",
        "Spring Boot", "Laravel", "Rails", "ASP.NET", "GraphQL", "REST API",
    ],
    "Databases": [
        "MySQL", "PostgreSQL", "MongoDB", "SQLite", "Oracle", "Redis",
        "Cassandra", "DynamoDB", "Firebase", "Elasticsearch", "SQL", "NoSQL",
    ],
    "Cloud & DevOps": [
        "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Jenkins", "Terraform",
        "Ansible", "CI/CD", "Git", "GitHub", "GitLab", "Linux", "Nginx",
    ],
    "Data Science & ML": [
        "Machine Learning", "Deep Learning", "NLP", "Computer Vision",
        "TensorFlow", "PyTorch", "Keras", "scikit-learn", "Pandas", "NumPy",
        "Data Analysis", "Data Visualization", "Tableau", "Power BI",
        "Statistics", "Big Data", "Spark", "Hadoop",
    ],
    "Mobile": [
        "Android", "iOS", "React Native", "Flutter", "Xamarin",
    ],
    "Testing & Tools": [
        "Selenium", "Jest", "JUnit", "Pytest", "Cypress", "Postman",
        "Jira", "Agile", "Scrum",
    ],
    "Soft Skills": [
        "Communication", "Leadership", "Teamwork", "Problem Solving",
        "Time Management", "Critical Thinking", "Adaptability",
        "Project Management",
    ],
}

# Flat list of all known skills
ALL_SKILLS = sorted(
    {skill for skills in SKILL_CATEGORIES.values() for skill in skills},
    key=lambda s: -len(s),  # longer skills first so multi-word match wins
)


def category_of(skill: str) -> str:
    """Return the category a skill belongs to, or 'Other'."""
    skill_lower = skill.strip().lower()
    for category, skills in SKILL_CATEGORIES.items():
        if any(s.lower() == skill_lower for s in skills):
            return category
    return "Other"
