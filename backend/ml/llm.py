"""
Local LLM Client (Ollama)
=========================
Generative AI tasks that an embedding model cannot do:
  - generate_job_description : draft a job description from a few inputs
  - tailor_resume            : rewrite a resume to fit a specific job

Runs fully offline against a local Ollama server (no API key, no cloud).
Every public function degrades gracefully to a deterministic fallback if
Ollama is unreachable — the app never breaks.
"""
import logging
import re

import requests

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434"
MODEL = "llama3.2:3b"
TIMEOUT = 180   # CPU generation of a full resume can take a while


def is_available() -> bool:
    """True if the Ollama server is reachable."""
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        return r.status_code == 200
    except requests.RequestException:
        return False


def _generate(prompt, system=None, temperature=0.7, max_tokens=800):
    """Low-level Ollama call. Returns generated text, or None on any failure."""
    try:
        payload = {
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        }
        if system:
            payload["system"] = system
        r = requests.post(f"{OLLAMA_URL}/api/generate", json=payload, timeout=TIMEOUT)
        r.raise_for_status()
        return (r.json().get("response") or "").strip()
    except (requests.RequestException, ValueError) as e:  # noqa: BLE001
        logger.warning("Ollama generation failed: %s", e)
        return None


def _strip_preamble(text: str) -> str:
    """Drop a leading 'Here is ...' / 'Sure ...' line some models add."""
    lines = text.splitlines()
    if lines and re.match(r"^\s*(here is|here's|sure[,!]|certainly)",
                          lines[0], re.IGNORECASE):
        lines = lines[1:]
    return "\n".join(lines).strip()


# --------------------------------------------------------------------------
# Job description generation
# --------------------------------------------------------------------------
def _jd_template(title, experience, skills, company_name, company_type, notes):
    """Deterministic fallback when the LLM is unavailable."""
    skills_str = ", ".join(skills) if skills else "relevant technical skills"
    company = company_name or "Our company"
    ctype = company_type or "growing"
    parts = [
        f"{company} is looking for a talented {title} to join our {ctype} team.",
        f"As a {title}, you will work hands-on with {skills_str} to design, "
        "build and deliver high-quality solutions. You will collaborate with "
        "cross-functional teams and own projects from concept to deployment.",
        "Key Responsibilities:\n"
        f"- Build and maintain solutions using {skills_str}\n"
        "- Collaborate with team members to deliver features on time\n"
        "- Write clean, well-tested and maintainable code\n"
        "- Participate in code reviews and continuous improvement",
        "Requirements:\n"
        f"- {experience or 'Relevant'} experience in a similar role\n"
        f"- Strong hands-on skills in {skills_str}\n"
        "- Good problem-solving ability and clear communication",
    ]
    if notes:
        parts.append(notes.strip())
    parts.append("We offer a collaborative environment, real growth "
                 "opportunities, and the chance to work on meaningful problems.")
    return "\n\n".join(parts)


def generate_job_description(title, experience=None, skills=None,
                             company_name=None, company_type=None, notes=None):
    """Generate a job description. Returns {description, method}."""
    skills = skills or []
    skills_str = ", ".join(skills) if skills else "relevant skills"

    system = ("You are an expert technical recruiter who writes clear, "
              "professional and engaging job descriptions.")
    prompt = (
        f"Write a professional job description.\n\n"
        f"Company: {company_name or 'A technology company'} "
        f"({company_type or 'product-based'})\n"
        f"Job Title: {title}\n"
        f"Experience Required: {experience or 'Not specified'}\n"
        f"Key Skills: {skills_str}\n"
        f"Additional Notes: {notes or 'None'}\n\n"
        "Write 3-4 short sections: an engaging role overview, key "
        "responsibilities (as bullet points), required skills and "
        "qualifications (as bullet points), and what the company offers. "
        "Keep it concise (around 200-280 words). Do NOT include a title "
        "heading, salary, or any preamble. Output only the description text."
    )

    text = _generate(prompt, system=system, temperature=0.7, max_tokens=600)
    if text:
        return {"description": _strip_preamble(text), "method": "llm"}

    return {
        "description": _jd_template(title, experience, skills,
                                    company_name, company_type, notes),
        "method": "template",
    }


# --------------------------------------------------------------------------
# Resume tailoring
# --------------------------------------------------------------------------
def _tailor_fallback(resume_text, job_title, missing_skills):
    """Deterministic fallback — prepend a targeted summary to the resume."""
    miss = ", ".join(missing_skills[:6]) if missing_skills else ""
    summary = (
        f"PROFILE SUMMARY (tailored for {job_title})\n"
        f"Motivated professional targeting a {job_title} role, bringing "
        "relevant hands-on experience and a track record of delivering "
        "results. Eager to apply existing strengths to this position"
    )
    if miss:
        summary += f" while actively developing skills in {miss}."
    else:
        summary += "."
    return summary + "\n\n" + resume_text.strip()


def tailor_resume(resume_text, job_title, job_description, missing_skills=None):
    """Rewrite a resume to better fit a job. Returns {tailored_text, method}."""
    missing_skills = missing_skills or []

    system = ("You are an expert resume coach. You improve resumes to match a "
              "target job WITHOUT inventing any false experience, skills or "
              "qualifications.")
    prompt = (
        "Rewrite the candidate's resume below so it is better aligned with "
        "the target job.\n\n"
        f"=== CANDIDATE RESUME ===\n{resume_text.strip()}\n\n"
        f"=== TARGET JOB ===\nTitle: {job_title}\n{job_description.strip()}\n\n"
        "Guidelines:\n"
        "- Keep every fact truthful. Do NOT invent jobs, degrees or skills.\n"
        "- Emphasize the experience and skills most relevant to this job.\n"
        "- Use strong action verbs and keep quantified achievements.\n"
        "- Naturally include relevant keywords from the job where the "
        "candidate genuinely has that experience.\n"
        "- Keep a clear structure: contact, summary, skills, experience, "
        "education.\n"
        "Output ONLY the rewritten resume text, no preamble or commentary."
    )

    text = _generate(prompt, system=system, temperature=0.5, max_tokens=900)
    if text:
        return {"tailored_text": _strip_preamble(text), "method": "llm"}

    return {
        "tailored_text": _tailor_fallback(resume_text, job_title, missing_skills),
        "method": "template",
    }
