"""
ATS (Applicant Tracking System) Evaluation Engine
=================================================
Rates how well a resume will perform in automated screening and produces
actionable, prioritized improvement guidance.

Pure rule-based + dictionary matching — deterministic, fast, offline and
fully explainable (important for an academic project).

The ATS score is intentionally job-INDEPENDENT (it measures the resume's
intrinsic quality). When a target job is supplied, the report additionally
lists the keywords missing for that specific job.
"""
import re
from typing import Optional

from ml.scorer import find_matched_skills
from ml.skills_db import category_of

# Strong resume action verbs recruiters and ATS systems reward
ACTION_VERBS = {
    "led", "built", "designed", "developed", "implemented", "managed",
    "created", "improved", "increased", "reduced", "launched", "delivered",
    "achieved", "optimized", "automated", "architected", "engineered",
    "spearheaded", "streamlined", "established", "coordinated", "mentored",
    "analyzed", "deployed", "migrated", "scaled", "drove", "owned",
    "shipped", "modernized", "refactored",
}

# Weak phrases → stronger, ATS-friendly alternatives
WEAK_PHRASES = {
    "worked on": "developed / built / engineered",
    "responsible for": "led / owned / managed",
    "responsible of": "led / owned / managed",
    "duties included": "delivered / achieved / drove",
    "helped with": "contributed to / supported / drove",
    "helped to": "contributed to / enabled",
    "good knowledge of": "proficient in",
    "familiar with": "experienced in",
    "good at": "skilled in",
    "team player": "show it with a concrete team achievement",
    "hard working": "show it with measurable results",
    "hardworking": "show it with measurable results",
    "go-getter": "show it with a specific achievement",
    "detail oriented": "show it with an example of precision",
    "detail-oriented": "show it with an example of precision",
    "think outside the box": "give a specific example of innovation",
}

# Standard sections an ATS expects, with their score weight
SECTION_WEIGHTS = {
    "experience": 8,
    "education": 6,
    "skills": 6,
    "summary": 3,   # summary OR objective
    "projects": 2,
}

MIN_WORDS = 250
MAX_WORDS = 1100


def _band(score: int) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Good"
    if score >= 50:
        return "Fair"
    return "Needs Work"


def _suggestion(severity, category, title, detail):
    return {"severity": severity, "category": category,
            "title": title, "detail": detail}


def _score_contact(parsed, suggestions, strengths):
    """Contact info — max 15."""
    score = 0
    if parsed.get("email"):
        score += 8
        strengths.append("Contact email is present")
    else:
        suggestions.append(_suggestion(
            "high", "Contact", "Add an email address",
            "ATS systems key off a clear email at the top of the resume."))
    if parsed.get("phone"):
        score += 4
    else:
        suggestions.append(_suggestion(
            "medium", "Contact", "Add a phone number",
            "Include a reachable phone number in the header."))
    links = parsed.get("links", {})
    if links.get("linkedin") or links.get("github"):
        score += 3
        strengths.append("Includes professional profile links")
    else:
        suggestions.append(_suggestion(
            "low", "Contact", "Add LinkedIn or GitHub links",
            "Professional links help recruiters verify your work."))
    return score


def _score_sections(parsed, suggestions, strengths):
    """Section structure — max 25."""
    present = set(parsed.get("sections", []))
    score = 0
    missing_named = []
    for section, weight in SECTION_WEIGHTS.items():
        has = section in present
        if section == "summary":
            has = has or "objective" in present
        if has:
            score += weight
        else:
            missing_named.append(section)
    if {"experience", "education", "skills"} <= present:
        strengths.append("Has all the core resume sections")
    for section in missing_named:
        sev = "high" if section == "experience" else \
              "low" if section in ("summary", "projects") else "medium"
        suggestions.append(_suggestion(
            sev, "Structure", f"Add a clear '{section.capitalize()}' section",
            f"A dedicated, clearly-labelled {section} section helps ATS "
            "software parse your resume correctly."))
    return score


def _score_content(raw_text, parsed, suggestions, strengths):
    """Content quality — max 25 (length 8, metrics 9, action verbs 8)."""
    score = 0
    words = parsed.get("word_count", len(raw_text.split()))

    if MIN_WORDS <= words <= MAX_WORDS:
        score += 8
        strengths.append("Resume length is well-balanced")
    elif words < MIN_WORDS:
        score += max(0, round(8 * words / MIN_WORDS))
        suggestions.append(_suggestion(
            "high", "Content", "Resume is too short",
            f"At ~{words} words it looks thin. Aim for {MIN_WORDS}-{MAX_WORDS} "
            "— expand on projects, responsibilities and measurable results."))
    else:
        score += 5
        suggestions.append(_suggestion(
            "medium", "Content", "Resume is too long",
            f"At ~{words} words it may lose the reader. Trim to the most "
            "relevant, recent and impressive items."))

    if re.search(r"\b\d+\s?%|\b\d{2,}\b", raw_text):
        score += 9
        strengths.append("Uses quantified, measurable achievements")
    else:
        suggestions.append(_suggestion(
            "high", "Impact", "Quantify your achievements",
            "Add numbers — e.g. 'reduced load time by 40%' or 'handled 500+ "
            "users'. Metrics make accomplishments credible to recruiters."))

    verbs = ACTION_VERBS & set(re.findall(r"[a-z]+", raw_text.lower()))
    if len(verbs) >= 5:
        score += 8
        strengths.append("Uses strong action verbs")
    else:
        score += round(8 * len(verbs) / 5)
        suggestions.append(_suggestion(
            "medium", "Wording", "Use stronger action verbs",
            "Start bullet points with verbs like 'developed', 'led', "
            "'optimized' instead of 'worked on' or 'responsible for'."))
    return score


def _score_skills(parsed, suggestions, strengths):
    """Skills coverage — max 20 (count 12, diversity 8)."""
    skills = parsed.get("skills", [])
    score = min(12, round(12 * len(skills) / 10))
    if len(skills) >= 8:
        strengths.append(f"Lists {len(skills)} recognised skills")
    elif len(skills) < 5:
        suggestions.append(_suggestion(
            "medium", "Skills", "List more relevant skills",
            "We detected fewer than 5 recognised skills. Add a clear skills "
            "section with the technologies and tools you know."))

    categories = {category_of(s) for s in skills}
    score += min(8, round(8 * len(categories) / 4))
    return min(20, score)


def _score_formatting(raw_text, parsed, suggestions, strengths):
    """Formatting / parseability — max 15."""
    score = 0
    words = parsed.get("word_count", len(raw_text.split()))

    if words >= 120:
        score += 8
    elif words >= 60:
        score += 4
        suggestions.append(_suggestion(
            "medium", "Formatting", "Resume text barely extracted",
            "Little text was read from the PDF — avoid scanned images, "
            "multi-column layouts or text inside graphics."))
    else:
        suggestions.append(_suggestion(
            "high", "Formatting", "Resume could not be parsed well",
            "Very little text was extracted. Use a simple single-column, "
            "text-based PDF — ATS software cannot read images or columns."))

    # Special-character density — fancy formatting confuses ATS
    if raw_text:
        weird = sum(1 for c in raw_text if ord(c) > 0x2122)
        density = weird / max(len(raw_text), 1)
        if density < 0.01:
            score += 4
        elif density < 0.03:
            score += 2
        else:
            suggestions.append(_suggestion(
                "low", "Formatting", "Reduce special characters / icons",
                "Unusual symbols and icon fonts can break ATS parsing. "
                "Stick to standard text and simple bullet points."))

    # Reasonable line structure
    lines = [ln for ln in raw_text.splitlines() if ln.strip()]
    if len(lines) >= 8:
        score += 3
    return min(15, score)


def _keyword_replacements(raw_text: str) -> list:
    """Find weak phrases in the resume and suggest stronger replacements."""
    low = raw_text.lower()
    found = []
    for phrase, better in WEAK_PHRASES.items():
        if re.search(r"\b" + re.escape(phrase) + r"\b", low):
            found.append({"found": phrase, "suggestion": better})
    return found


def evaluate_ats(parsed: dict, raw_text: str, job: Optional[object] = None) -> dict:
    """Produce a full ATS report for a parsed resume.

    Args:
        parsed:   output of ml.resume_parser.parse_resume
        raw_text: the resume's raw extracted text
        job:      optional Job model — enables job-specific missing keywords
    """
    raw_text = raw_text or ""
    suggestions: list = []
    strengths: list = []

    contact = _score_contact(parsed, suggestions, strengths)
    sections = _score_sections(parsed, suggestions, strengths)
    content = _score_content(raw_text, parsed, suggestions, strengths)
    skills = _score_skills(parsed, suggestions, strengths)
    formatting = _score_formatting(raw_text, parsed, suggestions, strengths)

    categories = [
        {"name": "Contact Info", "score": contact, "max": 15},
        {"name": "Section Structure", "score": sections, "max": 25},
        {"name": "Content Quality", "score": content, "max": 25},
        {"name": "Skills Coverage", "score": skills, "max": 20},
        {"name": "Formatting", "score": formatting, "max": 15},
    ]
    ats_score = sum(c["score"] for c in categories)

    # Section present/missing breakdown
    present = set(parsed.get("sections", []))
    standard = ["summary", "experience", "education", "skills", "projects"]
    section_report = {
        "present": [s for s in standard if s in present
                    or (s == "summary" and "objective" in present)],
        "missing": [s for s in standard if s not in present
                    and not (s == "summary" and "objective" in present)],
    }

    # Job-specific missing keywords
    missing_keywords = []
    if job is not None:
        _, missing = find_matched_skills(raw_text, job.skills_list())
        missing_keywords = missing
        if missing_keywords:
            preview = ", ".join(missing_keywords[:6])
            suggestions.append(_suggestion(
                "high", "Job Match", "Close the keyword gap for this job",
                f"This job expects keywords your resume is missing: {preview}. "
                "Add them where you genuinely have the experience."))

    keyword_replacements = _keyword_replacements(raw_text)
    if keyword_replacements:
        suggestions.append(_suggestion(
            "medium", "Wording", "Replace weak phrases",
            f"Found {len(keyword_replacements)} weak phrase(s) that recruiters "
            "and ATS systems score poorly. See the replacements list below."))

    order = {"high": 0, "medium": 1, "low": 2}
    suggestions.sort(key=lambda s: order[s["severity"]])

    return {
        "ats_score": ats_score,
        "rating": _band(ats_score),
        "categories": categories,
        "sections": section_report,
        "missing_keywords": missing_keywords,
        "keyword_replacements": keyword_replacements,
        "suggestions": suggestions,
        "strengths": strengths,
    }
