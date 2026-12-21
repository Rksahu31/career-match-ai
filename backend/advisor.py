"""Source-grounded career guidance over jobs and learning resources."""
import os
from .core import recommend
from .rag import retrieve
from .llm import generate_advice
from .public import live_jobs


def answer(question, resume_text, top_k=3):
    if not question.strip():
        raise ValueError("Question is empty")
    feed = live_jobs("internship", "India")
    result = recommend(resume_text, jobs=feed["items"] or None, top_k=top_k)
    jobs = result["matches"]
    gaps = list(dict.fromkeys(skill for match in jobs[:2] for skill in match["missing_required"]))
    retrieved = retrieve(question, result["profile"]["skills"] + gaps, k=top_k + 2,
                         jobs=feed["items"] or None)
    top_job = jobs[0] if jobs else None
    if top_job:
        advice = f"Your closest listed role is {top_job['job']['title']} ({top_job['score']}% compatibility)."
        if gaps:
            advice += " Prioritize " + ", ".join(gaps[:3]) + "."
        else:
            advice += " Its required skills are already present in your confirmed profile."
    else:
        advice = "There are no jobs in the current catalog for this question."
    if not result["profile"]["sections"].get("projects"):
        advice += " Add a project section with concrete outcomes to make your resume evidence clearer."
    sources = [{"number": index, **hit["source"]} for index, hit in enumerate(retrieved["hits"], 1)]
    generated = generate_advice(question, result["profile"]["skills"], retrieved["hits"],
                                result["profile"]["sections"])
    return {"answer": generated or advice, "sources": sources, "suggested_skills": gaps,
            "generation_mode": ("gemini" if os.getenv("GEMINI_API_KEY") else "ollama") if generated else "template", "retrieval_mode": retrieved["mode"]}
