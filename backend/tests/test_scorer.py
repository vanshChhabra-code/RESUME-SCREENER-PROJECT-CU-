"""
Unit tests for the ML scoring engine.

Run with:
    cd backend
    pytest tests/ -v
"""
import pytest

from ml.scorer import (
    calculate_score,
    find_matched_skills,
    similarity_score,
    clean_text,
    _normalize_for_match,
)


# ---------- clean_text ----------

def test_clean_text_basic():
    out = clean_text("Hello, World! This is a TEST 123.")
    assert "hello" in out
    assert "world" in out
    assert "test" in out
    assert "the" not in out  # stopword
    assert "123" not in out  # digits removed

def test_clean_text_empty():
    assert clean_text("") == ""
    assert clean_text(None) == ""


# ---------- _normalize_for_match ----------

def test_normalize_separators():
    assert _normalize_for_match("Machine-Learning") == "machine learning"
    assert _normalize_for_match("machine_learning") == "machine learning"
    assert _normalize_for_match("machine/learning") == "machine learning"
    assert _normalize_for_match("Machine   Learning") == "machine learning"


# ---------- find_matched_skills ----------

def test_skills_all_matched():
    resume = "I am experienced in Python, SQL, and Flask."
    matched, missing = find_matched_skills(resume, ["Python", "SQL", "Flask"])
    assert set(matched) == {"Python", "SQL", "Flask"}
    assert missing == []

def test_skills_none_matched():
    resume = "I love cooking and gardening."
    matched, missing = find_matched_skills(resume, ["Python", "Java"])
    assert matched == []
    assert set(missing) == {"Python", "Java"}

def test_skills_partial_match():
    resume = "Skilled in Python and SQL development."
    matched, missing = find_matched_skills(resume, ["Python", "SQL", "Docker"])
    assert set(matched) == {"Python", "SQL"}
    assert missing == ["Docker"]

def test_word_boundary_no_false_positive():
    # "java" required should NOT match "javascript" in resume
    resume = "I write Javascript every day."
    matched, missing = find_matched_skills(resume, ["Java"])
    assert matched == []
    assert missing == ["Java"]

def test_multi_word_skill_separator_variants():
    resume = "Strong background in machine-learning research."
    matched, _ = find_matched_skills(resume, ["Machine Learning"])
    assert matched == ["Machine Learning"]

    resume2 = "Worked on machine_learning models."
    matched2, _ = find_matched_skills(resume2, ["Machine Learning"])
    assert matched2 == ["Machine Learning"]

def test_empty_resume():
    matched, missing = find_matched_skills("", ["Python"])
    assert matched == []
    assert missing == ["Python"]


# ---------- similarity_score ----------

def test_similarity_identical_text():
    text = "Python developer with Flask and SQL experience."
    score = similarity_score(text, text)
    assert score > 90  # near 100 (small differences from stopword removal)

def test_similarity_completely_different():
    score = similarity_score(
        "Python developer with Flask experience.",
        "Pastry chef specializing in French cuisine.",
    )
    assert score < 20

def test_similarity_empty_inputs():
    assert similarity_score("", "Python developer") == 0.0
    assert similarity_score("Python developer", "") == 0.0


# ---------- calculate_score (the main entry point) ----------

def test_calculate_score_perfect_match():
    resume = "Senior Python developer with Flask, SQL, and Docker experience."
    job_desc = "Looking for a Python developer who knows Flask, SQL, and Docker."
    result = calculate_score(resume, job_desc, ["Python", "Flask", "SQL", "Docker"])

    # All 4 skills matched → skill component = 100. The text-similarity
    # component is lower for short sentences, so final lands in the 60s.
    assert result["score"] > 60
    assert result["skill_match_score"] == 100.0
    assert set(result["matched_skills"]) == {"Python", "Flask", "SQL", "Docker"}
    assert result["missing_skills"] == []

def test_calculate_score_no_skills_match():
    resume = "I am a chef with 10 years of experience in fine dining."
    job_desc = "Looking for a Python developer with cloud experience."
    result = calculate_score(resume, job_desc, ["Python", "AWS", "Docker"])

    assert result["skill_match_score"] == 0.0
    assert result["matched_skills"] == []
    assert set(result["missing_skills"]) == {"Python", "AWS", "Docker"}

def test_calculate_score_partial():
    resume = "Backend engineer with Python and PostgreSQL skills."
    job_desc = "Need Python, PostgreSQL, Docker, Kubernetes experts."
    result = calculate_score(
        resume, job_desc, ["Python", "PostgreSQL", "Docker", "Kubernetes"]
    )

    assert result["skill_match_score"] == 50.0
    assert set(result["matched_skills"]) == {"Python", "PostgreSQL"}
    assert set(result["missing_skills"]) == {"Docker", "Kubernetes"}

def test_calculate_score_empty_skill_list():
    result = calculate_score("Python developer", "Python role", [])
    assert result["skill_match_score"] == 0.0
    assert result["matched_skills"] == []
    assert result["missing_skills"] == []
    # score still computed from similarity portion
    assert 0 <= result["score"] <= 100

def test_calculate_score_weights():
    """Final score is a weighted blend of similarity (60%) + skill match (40%)."""
    result = calculate_score("Python expert", "Python expert", ["Python"])
    # sim_score ~100, skill_score 100 → final ~100
    assert result["score"] > 95


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
