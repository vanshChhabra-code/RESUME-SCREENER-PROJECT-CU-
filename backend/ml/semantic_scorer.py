"""
Semantic Matching Engine
========================
Scores a resume against a job description using sentence-embedding
similarity (sentence-transformers) instead of pure keyword overlap.

Why this matters: TF-IDF only rewards exact word matches, so a resume
saying "built REST APIs" scores 0 against a JD asking for "web services".
Embeddings capture meaning, so semantically related phrases score high —
this defeats keyword-stuffing and surfaces genuinely relevant candidates.

Performance design
------------------
`model.encode()` carries fixed per-call overhead and is far faster on a
single large batch than on many small calls. So encoding is separated
from scoring:

  - encode step  -> one batched model.encode() call
  - score step   -> pure NumPy (cheap), reusable across many comparisons

This makes the 1-resume x N-jobs (recommendations) and N-resumes x 1-job
(bulk upload) paths do exactly ONE model.encode() call each, instead of
one per pair.

Falls back gracefully to TF-IDF if the embedding model is unavailable.
"""
from typing import Iterable, List

import numpy as np

from ml.embeddings import get_model
from ml.scorer import (
    find_matched_skills,
    similarity_score as tfidf_similarity,
)

# Blend weights for the final score
SEMANTIC_WEIGHT = 0.55
SKILL_WEIGHT = 0.45

# Resume chunking — encode windows so long resumes aren't truncated
WORDS_PER_CHUNK = 120

# Chunk-blend weights: peak relevance vs overall fit
PEAK_WEIGHT = 0.7
MEAN_WEIGHT = 0.3


# --------------------------------------------------------------------------
# Low-level helpers
# --------------------------------------------------------------------------
def _chunk_text(text: str, words_per_chunk: int = WORDS_PER_CHUNK) -> List[str]:
    """Split text into word windows so long resumes fit the model context."""
    words = (text or "").split()
    if not words:
        return []
    return [
        " ".join(words[i:i + words_per_chunk])
        for i in range(0, len(words), words_per_chunk)
    ]


def _embed(texts: List[str]) -> np.ndarray:
    """Batch-encode texts into an (n, dim) array of normalized embeddings."""
    model = get_model()
    if model is None or not texts:
        return np.zeros((0, 0), dtype=np.float32)
    return np.asarray(model.encode(texts, normalize_embeddings=True))


def _blend(chunk_embs: np.ndarray, jd_emb: np.ndarray) -> float:
    """Similarity (0-100) between resume chunk embeddings and one JD embedding.

    Blends the best-matching chunk (peak relevance) with the mean across
    chunks (overall fit). Cosine similarity == dot product here because all
    embeddings are L2-normalized.
    """
    if chunk_embs.ndim != 2 or chunk_embs.shape[0] == 0:
        return 0.0
    sims = chunk_embs @ jd_emb
    best = float(np.max(sims))
    avg = float(np.mean(sims))
    blended = PEAK_WEIGHT * best + MEAN_WEIGHT * avg
    return round(max(0.0, min(1.0, blended)) * 100, 2)


def _skill_breakdown(resume_text: str, required_skills: List[str]):
    """Return (matched, missing, skill_score 0-100)."""
    matched, missing = find_matched_skills(resume_text, required_skills)
    total = len(required_skills)
    skill_score = (len(matched) / total * 100.0) if total else 0.0
    return matched, missing, skill_score


def _result(sem_score, skill_score, matched, missing, method) -> dict:
    """Assemble the standard scoring result dict."""
    final = round(sem_score * SEMANTIC_WEIGHT + skill_score * SKILL_WEIGHT, 2)
    return {
        "score": final,
        "semantic_score": round(sem_score, 2),
        "skill_match_score": round(skill_score, 2),
        "matched_skills": matched,
        "missing_skills": missing,
        "method": method,
    }


# --------------------------------------------------------------------------
# Public scoring API
# --------------------------------------------------------------------------
def calculate_match(
    resume_text: str,
    job_description: str,
    required_skills: Iterable[str],
) -> dict:
    """Score one resume against one job. One model.encode() call."""
    required_skills = list(required_skills)
    matched, missing, skill_score = _skill_breakdown(resume_text, required_skills)

    model = get_model()
    if model is None:
        sem = tfidf_similarity(resume_text, job_description)
        return _result(sem, skill_score, matched, missing, "tfidf")

    chunks = _chunk_text(resume_text)
    if not chunks or not job_description:
        return _result(0.0, skill_score, matched, missing, "semantic")

    # Encode JD + all resume chunks together in a single batched call
    embs = _embed([job_description] + chunks)
    sem = _blend(embs[1:], embs[0])
    return _result(sem, skill_score, matched, missing, "semantic")


def score_resume_against_jobs(resume_text: str, jobs: list) -> List[dict]:
    """Score one resume against many jobs — for job recommendations.

    `jobs` is a list of Job models (need `.description` and `.skills_list()`).
    Does ONE model.encode() call total: resume chunks + every JD batched.
    """
    jobs = list(jobs)
    if not jobs:
        return []

    model = get_model()
    if model is None:
        return [
            calculate_match(resume_text, j.description, j.skills_list())
            for j in jobs
        ]

    chunks = _chunk_text(resume_text)
    jd_texts = [j.description for j in jobs]

    # Single batched encode: [chunk_0..chunk_k, jd_0..jd_n]
    embs = _embed(chunks + jd_texts)
    n_chunks = len(chunks)
    chunk_embs = embs[:n_chunks]
    jd_embs = embs[n_chunks:]

    results = []
    for i, job in enumerate(jobs):
        skills = job.skills_list()
        matched, missing, skill_score = _skill_breakdown(resume_text, skills)
        sem = _blend(chunk_embs, jd_embs[i])
        results.append(_result(sem, skill_score, matched, missing, "semantic"))
    return results


def score_resumes_against_job(
    resume_texts: Iterable[str],
    job_description: str,
    required_skills: Iterable[str],
) -> List[dict]:
    """Score many resumes against one job — for recruiter bulk upload.

    Does ONE model.encode() call total: the JD + every resume's chunks
    batched, with per-resume chunk spans tracked for scoring.
    """
    resume_texts = list(resume_texts)
    required_skills = list(required_skills)
    if not resume_texts:
        return []

    model = get_model()
    if model is None:
        return [
            calculate_match(rt, job_description, required_skills)
            for rt in resume_texts
        ]

    # Flatten all chunks, remembering each resume's [start, end) span
    spans = []
    all_chunks: List[str] = []
    for rt in resume_texts:
        ch = _chunk_text(rt)
        spans.append((len(all_chunks), len(all_chunks) + len(ch)))
        all_chunks.extend(ch)

    # Single batched encode: [jd, chunk_0, chunk_1, ...]
    embs = _embed([job_description] + all_chunks)
    jd_emb = embs[0]
    chunk_all = embs[1:]

    results = []
    for i, rt in enumerate(resume_texts):
        start, end = spans[i]
        matched, missing, skill_score = _skill_breakdown(rt, required_skills)
        sem = _blend(chunk_all[start:end], jd_emb)
        results.append(_result(sem, skill_score, matched, missing, "semantic"))
    return results
