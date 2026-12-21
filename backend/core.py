"""Deterministic prototype: extraction, classification, hybrid ranking and roadmap."""

import json
import math
import os
import re
import logging
from collections import Counter
from importlib.resources import files
from pathlib import Path


ALIASES = {
    "Python": ["python", "python 3"], "SQL": ["sql", "postgresql", "mysql"],
    "Pandas": ["pandas"], "NumPy": ["numpy"], "Machine Learning": ["machine learning"],
    "Scikit-learn": ["scikit-learn", "scikit learn", "sklearn"], "Git": ["git", "github"],
    "Power BI": ["power bi", "powerbi"], "Statistics": ["statistics", "statistical analysis"],
    "FastAPI": ["fastapi"], "Docker": ["docker"], "JavaScript": ["javascript"],
    "React": ["react", "react.js"], "HTML": ["html"], "CSS": ["css"],
    "TypeScript": ["typescript"], "AWS": ["aws", "amazon web services"],
    "Linux": ["linux"], "CI/CD": ["ci/cd", "continuous integration"],
    "Testing": ["unit testing", "pytest", "unittest"],
}


def data(name):
    if name == "jobs" and os.getenv("CAREER_MATCH_JOBS_FILE"):
        return json.loads(Path(os.environ["CAREER_MATCH_JOBS_FILE"]).read_text(encoding="utf-8"))
    return json.loads(files("backend").joinpath(f"data/{name}.json").read_text(encoding="utf-8"))


def normalize_skill(value):
    key = value.strip().casefold()
    exact = next((name for name, aliases in ALIASES.items() if key == name.casefold() or key in aliases), None)
    if exact:
        return exact
    try:
        from .nlp import fuzzy_normalize
        return fuzzy_normalize(value, ALIASES)
    except ImportError:
        return value.strip()


def skills_in(text):
    try:
        from .nlp import extract_skills
        return extract_skills(text, ALIASES)
    except ImportError:
        return [name for name, aliases in ALIASES.items() if any(
            re.search(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", text, re.I) for alias in aliases)]


def sections(text):
    found = {}
    current = "summary"
    found[current] = []
    for line in text.splitlines():
        label = line.strip().rstrip(":").casefold()
        if label in {"education", "projects", "experience", "skills", "certifications"}:
            current = label
            found.setdefault(current, [])
        else:
            found[current].append(line)
    return {key: "\n".join(value).strip() for key, value in found.items()}


def analyze_resume(text, confirmed_skills=None):
    if not text.strip():
        raise ValueError("Resume text is empty")
    parts = sections(text)
    detected = skills_in(text)
    confirmed = [normalize_skill(skill) for skill in confirmed_skills] if confirmed_skills is not None else detected
    confirmed = list(dict.fromkeys(confirmed))
    email = re.search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", text)
    phone = re.search(r"(?<!\d)(?:\+\d{1,3}[-. ]?)?(?:\(?\d{3}\)?[-. ]?)\d{3}[-. ]?\d{4}(?!\d)", text)
    months = re.search(r"(\d+)\s+(?:months?|mos?)\s+(?:of\s+)?experience", text, re.I)
    try:
        from .nlp import extract_entities
        entities = extract_entities(text)
    except ImportError:
        entities = []
    return {"skills": confirmed, "detected_skills": detected, "email": email.group() if email else None,
            "phone": phone.group() if phone else None, "sections": parts,
            "experience_months": int(months.group(1)) if months else None,
            "education": parts.get("education", ""), "entities": entities}


def _tokens(text):
    return Counter(re.findall(r"[a-z][a-z0-9+#.-]*", text.casefold()))


def similarity(a, b):
    left, right = _tokens(a), _tokens(b)
    denom = math.sqrt(sum(v*v for v in left.values()) * sum(v*v for v in right.values()))
    return sum(value * right[word] for word, value in left.items()) / denom if denom else 0.0


def classify_job(job):
    if job.get("category"):
        return job["category"]
    text = (job["title"] + " " + job["description"]).casefold()
    classifier_path = os.getenv("CAREER_MATCH_CLASSIFIER")
    if classifier_path:
        from .advanced import load_classifier
        return str(load_classifier(classifier_path).predict([text])[0])
    rules = [("Machine Learning", ["machine learning", "scikit-learn", "model training"]),
             ("Data Analytics", ["analyst", "dashboard", "power bi"]),
             ("Frontend Development", ["frontend", "react", "javascript"]),
             ("DevOps", ["devops", "cloud", "deployment"]),
             ("Backend Development", ["backend", "api", "database"])]
    best = max(rules, key=lambda rule: sum(term in text for term in rule[1]))
    return best[0] if any(term in text for term in best[1]) else "Other"


def score_job(resume_text, profile, job, semantic_value=None, tfidf_value=None):
    skills = set(profile["skills"])
    required = {normalize_skill(s) for s in job.get("required_skills", [])}
    preferred = {normalize_skill(s) for s in job.get("preferred_skills", [])}
    project_text = profile["sections"].get("projects", "")
    # Contact details never enter matching. Only skills, project and education sections do.
    candidate_text = " ".join(profile["skills"]) + " " + project_text + " " + profile["sections"].get("experience", "")
    factors = {}
    if required:
        factors["skills"] = (len(required & skills) / len(required), .40)
    if semantic_value is not None:
        factors["semantic_similarity"] = (semantic_value, .30)
    elif tfidf_value is not None:
        factors["tfidf_similarity"] = (tfidf_value, .30)
    else:
        factors["text_similarity"] = (similarity(candidate_text, job["description"]), .30)
    if project_text:
        factors["projects"] = (similarity(project_text, job["description"]), .15)
    if job.get("experience_months") is not None and profile["experience_months"] is not None:
        needed = job["experience_months"]
        factors["experience"] = (min(1, profile["experience_months"] / needed) if needed else 1, .10)
    if job.get("education") and profile["education"]:
        factors["education"] = (similarity(profile["education"], job["education"]), .05)
    weight_total = sum(weight for _, weight in factors.values())
    score = sum(value * weight for value, weight in factors.values()) / weight_total
    return {"job": {**job, "category": classify_job(job)}, "score": round(100*score, 1),
            "factors": {key: round(100*value, 1) for key, (value, _) in factors.items()},
            "matched_required": sorted(required & skills), "missing_required": sorted(required - skills),
            "matched_preferred": sorted(preferred & skills), "missing_preferred": sorted(preferred - skills),
            "required_coverage": round(100 * len(required & skills) / len(required), 1) if required else None}


def recommend(text, jobs=None, confirmed_skills=None, top_k=10, category=None, location=None, retrieval_mode="auto"):
    if top_k < 1:
        raise ValueError("top_k must be positive")
    profile = analyze_resume(text, confirmed_skills)
    pool = jobs if jobs is not None else data("jobs")
    if category:
        pool = [job for job in pool if classify_job(job).casefold() == category.casefold()]
    if location:
        pool = [job for job in pool if location.casefold() in job.get("location", "").casefold()]
    semantic = None
    if retrieval_mode not in {"auto", "lexical", "semantic"}:
        raise ValueError("retrieval_mode must be auto, lexical, or semantic")
    from .advanced import semantic_runtime_available
    semantic_available = semantic_runtime_available()
    if retrieval_mode == "semantic" and not semantic_available:
        raise RuntimeError("Semantic search needs the ml extra and an available model")
    if retrieval_mode != "lexical" and pool and semantic_available:
        try:
            from .advanced import semantic_search
            query = " ".join(profile["skills"]) + " " + profile["sections"].get("projects", "")
            hits = semantic_search(query, [job["title"] + " " + job["description"] for job in pool], k=len(pool))
            semantic = {pool[hit["index"]]["id"]: max(0.0, hit["score"]) for hit in hits}
        except Exception as exc:
            if retrieval_mode == "semantic":
                raise RuntimeError("Semantic search needs the ml extra and an available model") from exc
            logging.getLogger(__name__).warning("Semantic retrieval unavailable; using lexical scoring: %s", exc)
    tfidf = None
    if not semantic and pool:
        try:
            from .advanced import tfidf_similarities
            query = " ".join(profile["skills"]) + " " + profile["sections"].get("projects", "")
            values = tfidf_similarities(query, [job["title"] + " " + job["description"] for job in pool])
            tfidf = {job["id"]: value for job, value in zip(pool, values)}
        except ImportError:
            pass
    matches = sorted((score_job(text, profile, job, semantic_value=semantic.get(job["id"]) if semantic else None,
                                tfidf_value=tfidf.get(job["id"]) if tfidf else None)
                      for job in pool), key=lambda item: (-item["score"], item["job"]["id"]))[:top_k]
    return {"profile": profile, "matches": matches, "retrieval_mode": "semantic" if semantic else "tfidf" if tfidf else "lexical"}


def roadmap(match, hours_per_week=5):
    if hours_per_week < 1:
        raise ValueError("hours_per_week must be positive")
    resources = {item["skill"]: item for item in data("resources")}
    plan = []
    week = 1
    for skill in match["missing_required"] + match["missing_preferred"]:
        resource = resources.get(skill) or {"skill": skill, "title": f"Study {skill} fundamentals",
                                           "url": None, "level": "Beginner", "weeks": 1,
                                           "task": f"Build a small project demonstrating {skill}"}
        duration = max(1, math.ceil(resource["weeks"] * 5 / hours_per_week))
        plan.append({"week_start": week, "week_end": week + duration - 1, "skill": skill,
                     "resource": resource, "practical_task": resource["task"]})
        week += duration
    title = match["job"]["title"]
    demonstrated = ", ".join(match["matched_required"][:3]) or "your current skills"
    project_stages = [
        ("Project planning", f"Choose a small problem relevant to {title}. Define the input, the outcome, "
                             f"and how you will measure success using {demonstrated}."),
        ("Project implementation", f"Build the project for {title} using {demonstrated}. "
                                   "Keep the code and a short record of your decisions."),
        ("Project evidence", "Test or evaluate the result, document what worked and what you would improve, "
                             "and prepare a concise portfolio summary for applications."),
    ]
    for skill, task in project_stages:
        plan.append({"week_start": week, "week_end": week, "skill": skill,
                     "resource": {"skill": skill, "title": "Apply your skills in a portfolio project",
                                  "url": None, "level": "Intermediate", "weeks": 1, "task": task},
                     "practical_task": task})
        week += 1
    return plan
