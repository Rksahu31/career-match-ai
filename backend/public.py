"""Public landing content and optional external feeds."""
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

from .core import skills_in


DEMO_OPPORTUNITIES = [
    {"id": "demo-intern-1", "title": "Data Analyst Internship", "company": "Sample Analytics", "location": "Bengaluru, India", "kind": "Internship", "summary": "Practice SQL, Python and dashboards on sample business data.", "apply_url": None, "is_demo": True},
    {"id": "demo-intern-2", "title": "Software Engineering Internship", "company": "Sample Systems", "location": "Hyderabad, India", "kind": "Internship", "summary": "Build APIs and collaborate on software projects.", "apply_url": None, "is_demo": True},
    {"id": "demo-placement-1", "title": "Graduate Developer Placement", "company": "Sample Tech", "location": "Pune, India", "kind": "Placement", "summary": "Entry level software development and training program.", "apply_url": None, "is_demo": True},
    {"id": "demo-placement-2", "title": "Cloud Engineer Placement", "company": "Sample Cloud", "location": "Remote, India", "kind": "Placement", "summary": "Cloud automation and deployment practice.", "apply_url": None, "is_demo": True},
]

DEMO_NEWS = [
    {"title": "Explore current technology stories", "source": "Hacker News", "url": "https://news.ycombinator.com/", "is_demo": True},
    {"title": "Read developer learning updates", "source": "MDN", "url": "https://developer.mozilla.org/", "is_demo": True},
]


def _json(url, timeout=5):
    request = urllib.request.Request(url, headers={"User-Agent": "CareerMatchAI/0.1 (+student project)", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def _post_json(url, payload, timeout=8):
    request = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


@lru_cache(maxsize=16)
def _india_internships_for_window(query, city, window):
    payload = {"query": query or "internship", "type": "internship", "page": 1}
    if city and city.casefold() not in {"india", "remote"}:
        payload["city"] = city.split(",")[0].strip()
    response = _post_json("https://mcp.youth4work.com/api/v1/public/tools/search_jobs", payload)
    jobs = []
    for item in response.get("results", []):
        title = html.unescape(str(item.get("title") or "")).strip()
        company = html.unescape(str(item.get("company") or "")).strip()
        url = str(item.get("url") or "")
        if not (item.get("id") and title and company and url.startswith("https://")):
            continue
        listed_skills = item.get("skills") or ""
        if isinstance(listed_skills, list):
            listed_skills = ", ".join(str(value) for value in listed_skills)
        description = f"{title}. Listed skills: {listed_skills}. {item.get('type', 'internship')} at {company}."
        jobs.append({"id": "y4w-" + str(item["id"]), "title": title, "company": company,
                     "location": (str(item.get("city") or "India").strip() + ", India"),
                     "kind": "Internship", "summary": description, "description": description,
                     "required_skills": skills_in(title + " " + listed_skills), "preferred_skills": [],
                     "apply_url": url, "source": "Youth4work", "posted": item.get("posted"),
                     "is_demo": False})
    return jobs


@lru_cache(maxsize=8)
def _news_for_window(window):
    base = "https://hacker-news.firebaseio.com/v0/"
    ids = _json(base + "topstories.json")[:15]
    with ThreadPoolExecutor(max_workers=5) as pool:
        items = list(pool.map(lambda item_id: _json(base + f"item/{item_id}.json"), ids))
    return [{"title": html.unescape(item.get("title", "")), "source": "Hacker News",
             "url": item.get("url") or f"https://news.ycombinator.com/item?id={item['id']}", "is_demo": False}
            for item in items if item and item.get("type") == "story" and item.get("title")][:6]


def tech_news():
    try:
        items = _news_for_window(int(time.time() // 900))
        return {"items": items or DEMO_NEWS, "status": "live" if items else "fallback"}
    except (OSError, ValueError, KeyError):
        return {"items": DEMO_NEWS, "status": "fallback"}


@lru_cache(maxsize=8)
def _hn_jobs_for_window(window):
    base = "https://hacker-news.firebaseio.com/v0/"
    ids = _json(base + "jobstories.json")[:20]
    with ThreadPoolExecutor(max_workers=5) as pool:
        items = list(pool.map(lambda item_id: _json(base + f"item/{item_id}.json"), ids))
    jobs = []
    for item in items:
        if not item or item.get("type") != "job" or not item.get("title"):
            continue
        title = html.unescape(item["title"])
        description = html.unescape(re.sub(r"<[^>]+>", " ", item.get("text", "")))
        jobs.append({"id": "hn-" + str(item["id"]), "title": title, "company": title.split(" is hiring")[0],
                     "location": "See posting", "kind": "Job", "summary": description[:300] or title,
                     "description": description or title, "required_skills": skills_in(description + " " + title),
                     "preferred_skills": [], "apply_url": item.get("url") or f"https://news.ycombinator.com/item?id={item['id']}",
                     "source": "Hacker News", "is_demo": False})
    return jobs[:10]


@lru_cache(maxsize=16)
def _adzuna_for_window(query, where, window):
    app_id, app_key = os.getenv("ADZUNA_APP_ID"), os.getenv("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        return []
    params = urllib.parse.urlencode({"app_id": app_id, "app_key": app_key, "results_per_page": 20,
                                    "what": query, "where": where, "content-type": "application/json"})
    payload = _json("https://api.adzuna.com/v1/api/jobs/in/search/1?" + params, timeout=8)
    results = []
    for item in payload.get("results", []):
        description = html.unescape(re.sub(r"<[^>]+>", " ", item.get("description", "")))
        results.append({"id": "adzuna-" + str(item["id"]), "title": item.get("title", ""),
                        "company": item.get("company", {}).get("display_name", ""),
                        "location": item.get("location", {}).get("display_name", "India"),
                        "kind": "Internship" if "intern" in item.get("title", "").casefold() else "Job",
                        "summary": description[:300], "description": description,
                        "required_skills": skills_in(description), "preferred_skills": [],
                        "apply_url": item.get("redirect_url"), "source": "Adzuna", "is_demo": False})
    return results


def live_jobs(query="internship", where="India"):
    if not os.getenv("ADZUNA_APP_ID") or not os.getenv("ADZUNA_APP_KEY"):
        try:
            return {"items": _india_internships_for_window(query, where, int(time.time() // 900)),
                    "status": "live_india"}
        except (OSError, ValueError, KeyError):
            return {"items": [], "status": "unavailable"}
    try:
        return {"items": _adzuna_for_window(query, where, int(time.time() // 1800)), "status": "live"}
    except (OSError, ValueError, KeyError):
        return {"items": [], "status": "unavailable"}
