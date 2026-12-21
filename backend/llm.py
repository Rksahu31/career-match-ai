"""Local Ollama generation. No resume contact details are sent to the model."""
import json
import logging
import os
import re
import urllib.error
import urllib.request


def _generate(prompt):
    if os.getenv("GEMINI_API_KEY"):
        return _generate_gemini(prompt)
    host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "gemma3:1b")
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False,
                          "options": {"temperature": 0.2, "num_predict": 350}}).encode()
    request = urllib.request.Request(host + "/api/generate", data=payload,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=int(os.getenv("OLLAMA_TIMEOUT", "40"))) as response:
            result = json.load(response)
    except (urllib.error.URLError, TimeoutError, ValueError):
        return None
    return result.get("response", "").strip() or None


def _generate_gemini(prompt):
    key = os.environ["GEMINI_API_KEY"]
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                          "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1200,
                                               "thinkingConfig": {"thinkingLevel": "minimal" if model == "gemini-3.5-flash-lite" else "low"}}}).encode()
    request = urllib.request.Request(url, data=payload, headers={
        "Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        logging.getLogger(__name__).warning("Gemini generation returned HTTP %s for model %s", exc.code, model)
        return None
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        logging.getLogger(__name__).warning("Gemini generation failed: %s", type(exc).__name__)
        return None
    generated = "\n".join(part.get("text", "") for candidate in result.get("candidates", [])
                          for part in candidate.get("content", {}).get("parts", [])).strip()
    if not generated:
        reasons = [candidate.get("finishReason", "unknown") for candidate in result.get("candidates", [])]
        logging.getLogger(__name__).warning("Gemini generation returned no text: finish reasons %s", reasons)
    return generated or None


def generate_advice(question, skills, retrieved, resume_sections=None):
    context = "\n".join(f"[{index}] {hit['text']}" for index, hit in enumerate(retrieved, 1))
    sections = resume_sections or {}
    resume_context = []
    for key in ("projects", "experience", "education"):
        excerpt = sections.get(key, "")[:700]
        if not excerpt:
            continue
        excerpt = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[email]", excerpt)
        excerpt = re.sub(r"(?<!\d)(?:\+\d{1,3}[-. ]?)?(?:\(?\d{3}\)?[-. ]?)\d{3}[-. ]?\d{4}(?!\d)",
                         "[phone]", excerpt)
        resume_context.append(f"{key.title()}: {excerpt}")
    prompt = ("You are a career advisor for students in India. Answer the student's actual question directly, "
              "whether it concerns suitable roles, resume strengths, projects, interviews, applications, "
              "skill gaps, or a learning plan. Use the confirmed skills and numbered sources as evidence. "
              "Cite [1], [2], etc. for claims about a specific listed job or learning resource. "
              "Do not invent vacancies, employers, skills in the resume, or hiring probabilities. "
              "If the sources cannot answer a specific factual question, say what is unknown and offer a useful next step. "
              "Write in plain text with short paragraphs and, only when helpful, a short numbered list. "
              "Avoid Markdown symbols such as **, #, and *; keep the answer under 180 words.\n"
              f"Confirmed skills: {', '.join(skills)}\nResume evidence (contact details omitted):\n{' '.join(resume_context)}\n"
              f"Question: {question}\nSources:\n{context}\nAnswer:")
    return _generate(prompt)


def generate_roadmap_explanation(match, weeks):
    if not weeks:
        return None
    context = "\n".join(f"Week {item['week_start']}-{item['week_end']}: {item['skill']}; "
                        f"task: {item['practical_task']}; source: {item['resource']['url'] or 'not listed'}"
                        for item in weeks)
    prompt = ("Explain this student's learning roadmap in 2-3 short paragraphs. Use only the listed steps and resources. "
              "Do not invent courses, links or hiring guarantees.\n"
              f"Role: {match['job']['title']}\nMissing required skills: {', '.join(match['missing_required'])}\n"
              f"Plan:\n{context}\nExplanation:")
    return _generate(prompt)
