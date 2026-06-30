"""
ML Scoring Engine for Resume Screener
=====================================
Uses TF-IDF vectorization + cosine similarity to score resume relevance.
Skill gap analysis compares required skills with skills found in resume text.

Everything runs locally — no external API calls.
"""
import re
import string
from typing import Iterable, List, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Lightweight built-in stopword list so the engine works without an
# NLTK download. Add more as needed.
_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "while", "with", "without",
    "of", "at", "by", "for", "to", "from", "in", "on", "is", "are", "was",
    "were", "be", "been", "being", "have", "has", "had", "do", "does", "did",
    "as", "it", "its", "this", "that", "these", "those", "i", "you", "he",
    "she", "we", "they", "them", "our", "your", "their", "my", "me",
}


def clean_text(text: str) -> str:
    """Lowercase, strip punctuation/digits, drop stopwords, collapse whitespace."""
    if not text:
        return ""
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    text = re.sub(r"\d+", " ", text)
    tokens = [t for t in text.split() if t and t not in _STOPWORDS and len(t) > 1]
    return " ".join(tokens)


def _normalize_for_match(text: str) -> str:
    """Lowercase and collapse separators (-, _, /, multiple spaces) to a single space.

    This lets 'Machine-Learning', 'machine_learning', and 'machine learning' all
    match the required skill 'machine learning' equivalently.
    """
    text = text.lower()
    text = re.sub(r"[-_/]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def find_matched_skills(resume_text: str, required_skills: Iterable[str]) -> Tuple[List, List]:
    """
    Return (matched, missing) skills by checking which required skills
    appear as whole-word matches in the resume text. Separator-insensitive.
    """
    if not resume_text:
        return [], [s.strip() for s in required_skills if s.strip()]

    resume_norm = _normalize_for_match(resume_text)
    matched, missing = [], []

    for raw_skill in required_skills:
        skill_norm = _normalize_for_match(raw_skill)
        if not skill_norm:
            continue
        # Word-boundary match so "java" doesn't match "javascript"
        pattern = r"\b" + re.escape(skill_norm) + r"\b"
        if re.search(pattern, resume_norm):
            matched.append(raw_skill.strip())
        else:
            missing.append(raw_skill.strip())

    return matched, missing


def similarity_score(resume_text: str, job_description: str) -> float:
    """
    Compute cosine similarity between cleaned resume and job description.
    Returns a percentage in [0, 100].
    """
    cleaned_resume = clean_text(resume_text)
    cleaned_jd = clean_text(job_description)

    if not cleaned_resume or not cleaned_jd:
        return 0.0

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    try:
        tfidf_matrix = vectorizer.fit_transform([cleaned_resume, cleaned_jd])
    except ValueError:
        # Happens when text is empty after cleaning
        return 0.0

    score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    return round(float(score) * 100, 2)


def calculate_score(
    resume_text: str,
    job_description: str,
    required_skills: Iterable[str],
    text_weight: float = 0.6,
    skill_weight: float = 0.4,
) -> dict:
    """
    Combined scoring: weighted blend of TF-IDF similarity and skill match ratio.

    Returns {score, similarity_score, skill_match_score, matched_skills, missing_skills}.
    """
    required_skills = list(required_skills)

    sim_score = similarity_score(resume_text, job_description)
    matched, missing = find_matched_skills(resume_text, required_skills)

    total_required = len(required_skills)
    skill_score = (len(matched) / total_required * 100.0) if total_required else 0.0

    final_score = round(sim_score * text_weight + skill_score * skill_weight, 2)

    return {
        "score": final_score,
        "similarity_score": sim_score,
        "skill_match_score": round(skill_score, 2),
        "matched_skills": matched,
        "missing_skills": missing,
    }
