"""
Resume Parser
=============
Extracts structured data from raw resume text:
name, email, phone, links, skills, education, and years of experience.

Pure regex + dictionary matching — fast, offline, deterministic.
"""
import re
from typing import List

from ml.scorer import _normalize_for_match
from ml.skills_db import ALL_SKILLS, category_of

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{3,5}\)?[\s\-]?)\d{3}[\s\-]?\d{3,4}")
LINKEDIN_RE = re.compile(r"(?:linkedin\.com/in/[A-Za-z0-9_\-]+)", re.IGNORECASE)
GITHUB_RE = re.compile(r"(?:github\.com/[A-Za-z0-9_\-]+)", re.IGNORECASE)

# "5 years", "5+ years", "5 yrs of experience"
EXPERIENCE_RE = re.compile(
    r"(\d{1,2})\s*\+?\s*(?:years?|yrs?)(?:\s+(?:of\s+)?experience)?",
    re.IGNORECASE,
)

DEGREE_PATTERNS = {
    "PhD": r"\b(ph\.?\s?d|doctorate)\b",
    "MCA": r"\bm\.?\s?c\.?\s?a\b",
    "BCA": r"\bb\.?\s?c\.?\s?a\b",
    "M.Tech": r"\bm\.?\s?tech\b",
    "B.Tech": r"\bb\.?\s?tech\b",
    "B.E": r"\bb\.?\s?e\b",
    "M.E": r"\bm\.?\s?e\b",
    "MBA": r"\bm\.?\s?b\.?\s?a\b",
    "M.Sc": r"\bm\.?\s?sc\b",
    "B.Sc": r"\bb\.?\s?sc\b",
    "M.Com": r"\bm\.?\s?com\b",
    "B.Com": r"\bb\.?\s?com\b",
    "Master's": r"\bmaster(?:'?s)?\b",
    "Bachelor's": r"\bbachelor(?:'?s)?\b",
    "Diploma": r"\bdiploma\b",
}

SECTION_HEADERS = {
    "education", "experience", "skills", "projects", "summary",
    "objective", "certifications", "achievements", "contact",
}

_NAME_STOPWORDS = {
    "resume", "curriculum", "vitae", "cv", "profile", "contact",
}


def extract_email(text: str) -> str:
    m = EMAIL_RE.search(text)
    return m.group(0).strip() if m else ""


def extract_phone(text: str) -> str:
    for m in PHONE_RE.finditer(text):
        candidate = m.group(0).strip()
        digits = re.sub(r"\D", "", candidate)
        if 10 <= len(digits) <= 13:
            return candidate
    return ""


def extract_links(text: str) -> dict:
    linkedin = LINKEDIN_RE.search(text)
    github = GITHUB_RE.search(text)
    return {
        "linkedin": linkedin.group(0) if linkedin else "",
        "github": github.group(0) if github else "",
    }


def extract_name(text: str) -> str:
    """Heuristic: the candidate's name is usually one of the first lines."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for line in lines[:6]:
        if "@" in line or any(ch.isdigit() for ch in line):
            continue
        low = line.lower()
        if low in SECTION_HEADERS or any(w in low for w in _NAME_STOPWORDS):
            continue
        words = line.split()
        if not (2 <= len(words) <= 4):
            continue
        # Mostly alphabetic words, each capitalized or all-caps
        if all(re.fullmatch(r"[A-Za-z][A-Za-z.\-']*", w) for w in words):
            return " ".join(w.capitalize() for w in words)
    return ""


# Precompile a whole-word matcher for every known skill, once at import.
# Deduplicated by normalized form (e.g. "Node.js" / "Node js" collapse).
def _build_skill_matchers():
    matchers, seen = [], set()
    for skill in ALL_SKILLS:
        norm = _normalize_for_match(skill)
        if not norm or norm in seen:
            continue
        seen.add(norm)
        matchers.append((skill, re.compile(r"\b" + re.escape(norm) + r"\b")))
    return matchers


_SKILL_MATCHERS = _build_skill_matchers()


def extract_skills(text: str) -> List[str]:
    """Return all known skills found in the resume (separator-insensitive)."""
    normalized = _normalize_for_match(text)
    found = [skill for skill, pattern in _SKILL_MATCHERS if pattern.search(normalized)]
    return sorted(found)


def extract_education(text: str) -> List[str]:
    """Return detected degrees, most-advanced first (deduplicated)."""
    low = text.lower()
    found = []
    for degree, pattern in DEGREE_PATTERNS.items():
        if re.search(pattern, low):
            found.append(degree)
    # Drop generic "Master's"/"Bachelor's" if a specific degree is present
    specific = {d for d in found if d not in {"Master's", "Bachelor's"}}
    if specific:
        found = [d for d in found if d not in {"Master's", "Bachelor's"}]
    return found


def extract_experience_years(text: str) -> float:
    """Return the largest explicit 'N years experience' figure, else 0."""
    years = [int(m.group(1)) for m in EXPERIENCE_RE.finditer(text)]
    valid = [y for y in years if 0 < y <= 50]
    return float(max(valid)) if valid else 0.0


def detect_sections(text: str) -> List[str]:
    """Which standard resume sections are present (by header keyword)."""
    low = text.lower()
    return sorted(h for h in SECTION_HEADERS if re.search(rf"\b{h}\b", low))


def parse_resume(text: str) -> dict:
    """Full structured parse of a resume's raw text."""
    text = text or ""
    skills = extract_skills(text)
    skills_by_category: dict = {}
    for s in skills:
        skills_by_category.setdefault(category_of(s), []).append(s)

    return {
        "full_name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "links": extract_links(text),
        "skills": skills,
        "skills_by_category": skills_by_category,
        "education": extract_education(text),
        "experience_years": extract_experience_years(text),
        "sections": detect_sections(text),
        "word_count": len(text.split()),
    }
