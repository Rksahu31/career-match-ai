"""HTTP endpoints for the first working release."""

from importlib.resources import files
from pathlib import Path
import os

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .core import analyze_resume, data, recommend, roadmap, score_job, skills_in
from . import storage
from .advisor import answer
from .public import DEMO_NEWS, DEMO_OPPORTUNITIES, live_jobs, tech_news


app = FastAPI(title="CareerMatch AI", version="0.1.0")
FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if (FRONTEND_DIST / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="frontend-assets")
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
                   allow_credentials=False, allow_methods=["GET", "POST", "PUT", "DELETE"],
                   allow_headers=["Authorization", "Content-Type"])
storage.initialize()


class AnalyzeRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    confirmed_skills: list[str] | None = None
    top_k: int = Field(default=10, ge=1, le=50)
    category: str | None = None
    location: str | None = None
    retrieval_mode: str = "auto"


class CompareRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    job_description: str = Field(min_length=1)
    title: str = "Custom job"
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)


class RoadmapRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    job_id: str
    confirmed_skills: list[str] | None = None
    hours_per_week: int = Field(default=5, ge=1, le=80)
    generate_explanation: bool = False
    job: dict | None = None


class Credentials(BaseModel):
    email: str
    password: str


class ProfileUpdate(BaseModel):
    preferred_category: str | None = None
    location: str | None = None
    study_hours: int = Field(default=5, ge=1, le=80)
    resume_text: str = ""
    confirmed_skills: list[str] = Field(default_factory=list)


class ProgressUpdate(BaseModel):
    completed: bool


class FeedbackRequest(BaseModel):
    job_id: str
    rating: int = Field(ge=1, le=5)
    note: str = ""


class AssistantRequest(BaseModel):
    question: str = Field(min_length=1)
    resume_text: str = Field(min_length=1)


class TextResumeRequest(BaseModel):
    filename: str = "Pasted resume"
    resume_text: str = Field(min_length=1)


def current_user(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Sign in required")
    user_id = storage.user_for_token(authorization[7:])
    if user_id is None:
        raise HTTPException(401, "Invalid session")
    return user_id


@app.post("/api/auth/register", status_code=201)
def register(request: Credentials):
    try:
        storage.register(request.email, request.password)
        return {"status": "registered"}
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/auth/login")
def login(request: Credentials):
    try:
        return {"token": storage.login(request.email, request.password), "token_type": "bearer"}
    except ValueError as exc:
        raise HTTPException(401, str(exc)) from exc


@app.post("/api/auth/logout")
def logout(authorization: str | None = Header(default=None), user_id: int = Depends(current_user)):
    storage.logout(authorization[7:])
    return {"status": "signed out"}


@app.get("/api/profile")
def get_profile(user_id: int = Depends(current_user)):
    return storage.profile(user_id)


@app.put("/api/profile")
def put_profile(request: ProfileUpdate, user_id: int = Depends(current_user)):
    return storage.update_profile(user_id, **request.model_dump())


@app.delete("/api/account")
def delete_account(user_id: int = Depends(current_user)):
    storage.delete_account(user_id)
    return {"status": "deleted"}


@app.get("/api/saved-jobs")
def saved_jobs(user_id: int = Depends(current_user)):
    saved = set(storage.saved_jobs(user_id))
    return [job for job in data("jobs") if job["id"] in saved]


@app.put("/api/saved-jobs/{job_id}")
def save_job(job_id: str, user_id: int = Depends(current_user)):
    if not any(job["id"] == job_id for job in data("jobs")):
        raise HTTPException(404, "Job not found")
    storage.save_job(user_id, job_id)
    return {"status": "saved"}


@app.delete("/api/saved-jobs/{job_id}")
def unsave_job(job_id: str, user_id: int = Depends(current_user)):
    storage.unsave_job(user_id, job_id)
    return {"status": "removed"}


@app.get("/api/progress")
def progress(user_id: int = Depends(current_user)):
    return storage.progress(user_id)


@app.put("/api/progress/{skill}")
def put_progress(skill: str, request: ProgressUpdate, user_id: int = Depends(current_user)):
    storage.set_progress(user_id, skill, request.completed)
    return {"skill": skill, "completed": request.completed}


@app.get("/api/history")
def history(user_id: int = Depends(current_user)):
    return storage.history(user_id)


@app.post("/api/feedback", status_code=201)
def feedback(request: FeedbackRequest, user_id: int = Depends(current_user)):
    storage.add_feedback(user_id, request.job_id, request.rating, request.note)
    return {"status": "recorded"}


@app.post("/api/assistant")
def assistant(request: AssistantRequest, user_id: int = Depends(current_user)):
    return answer(request.question, request.resume_text)


@app.get("/", response_class=HTMLResponse)
def home():
    if (FRONTEND_DIST / "index.html").is_file():
        return (FRONTEND_DIST / "index.html").read_text(encoding="utf-8")
    return files("backend").joinpath("web/index.html").read_text(encoding="utf-8")


@app.get("/api/health")
def health():
    return {"status": "ok", "jobs": len(data("jobs"))}


@app.get("/api/public/landing")
def public_landing():
    return {"opportunities": DEMO_OPPORTUNITIES, "news": {"items": DEMO_NEWS, "status": "fallback"}}


@app.get("/api/public/news")
def public_news():
    return tech_news()


@app.get("/api/jobs/live")
def external_jobs(query: str = "internship", where: str = "India", user_id: int = Depends(current_user)):
    return live_jobs(query[:80], where[:80])


@app.get("/api/jobs")
def jobs(category: str | None = None, location: str | None = None):
    catalog = data("jobs")
    return [job for job in catalog if (not category or job["category"].casefold() == category.casefold())
            and (not location or location.casefold() in job.get("location", "").casefold())]


@app.post("/api/analyze")
def analyze(request: AnalyzeRequest, user_id: int = Depends(current_user)):
    try:
        return recommend(request.resume_text, confirmed_skills=request.confirmed_skills,
                         top_k=request.top_k, category=request.category, location=request.location,
                         retrieval_mode=request.retrieval_mode)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/recommendations")
def personalized_recommendations(request: AnalyzeRequest, user_id: int = Depends(current_user)):
    feed = live_jobs("internship", request.location or "India")
    pool = feed["items"] if feed["items"] else None
    try:
        from .agents import run_workflow
        result = run_workflow(request.resume_text, request.confirmed_skills, request.top_k,
                              request.category, request.location, request.retrieval_mode, jobs=pool)
    except ImportError:
        result = analyze(request, user_id)
    result["listing_status"] = "live_india" if pool else "sample"
    storage.record_recommendations(user_id, result)
    return result


@app.post("/api/compare")
def compare(request: CompareRequest, user_id: int = Depends(current_user)):
    profile = analyze_resume(request.resume_text)
    required = request.required_skills or skills_in(request.job_description)
    job = {"id": "custom", "title": request.title, "company": "Custom comparison", "category": "",
           "description": request.job_description, "required_skills": required,
           "preferred_skills": request.preferred_skills, "experience_months": None, "education": "", "apply_url": None}
    return {"profile": profile, "match": score_job(request.resume_text, profile, job)}


@app.post("/api/roadmap")
def learning_plan(request: RoadmapRequest, user_id: int = Depends(current_user)):
    job = next((item for item in data("jobs") if item["id"] == request.job_id), None)
    if job is None and request.job_id.startswith("y4w-"):
        job = next((item for item in live_jobs("internship", "India")["items"]
                    if item["id"] == request.job_id), None)
    if job is None and request.job and request.job.get("id") == request.job_id:
        candidate = request.job
        if (str(candidate.get("id", "")).startswith("y4w-")
                and candidate.get("source") == "Youth4work"
                and str(candidate.get("apply_url", "")).startswith("https://")
                and isinstance(candidate.get("required_skills"), list)
                and isinstance(candidate.get("preferred_skills"), list)
                and all(isinstance(candidate.get(key), str) and len(candidate[key]) <= 3000
                        for key in ("title", "description", "company"))):
            job = candidate
    if job is None:
        raise HTTPException(404, "Job not found")
    profile = analyze_resume(request.resume_text, request.confirmed_skills)
    match = score_job(request.resume_text, profile, job)
    weeks = roadmap(match, request.hours_per_week)
    explanation = None
    if request.generate_explanation:
        from .llm import generate_roadmap_explanation
        explanation = generate_roadmap_explanation(match, weeks)
    return {"job": job, "match": match, "weeks": weeks,
            "generated_explanation": explanation, "generation_mode": ("gemini" if os.getenv("GEMINI_API_KEY") else "ollama") if explanation else "template"}


@app.post("/api/resume/extract")
async def extract_resume(request: Request, user_id: int = Depends(current_user)):
    content_type = request.headers.get("content-type", "").split(";")[0]
    raw = await request.body()
    if len(raw) > 5_000_000:
        raise HTTPException(413, "Resume file exceeds 5 MB")
    if content_type == "application/pdf":
        try:
            import fitz
        except ImportError as exc:
            raise HTTPException(503, "Install the documents extra for PDF support") from exc
        try:
            with fitz.open(stream=raw, filetype="pdf") as document:
                text = "\n".join(page.get_text() for page in document)
        except Exception as exc:
            raise HTTPException(400, "Could not read PDF") from exc
    elif content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        try:
            from docx import Document
            from io import BytesIO
        except ImportError as exc:
            raise HTTPException(503, "Install the documents extra for DOCX support") from exc
        try:
            text = "\n".join(paragraph.text for paragraph in Document(BytesIO(raw)).paragraphs)
        except Exception as exc:
            raise HTTPException(400, "Could not read DOCX") from exc
    elif content_type == "text/plain":
        text = raw.decode("utf-8", errors="replace")
    else:
        raise HTTPException(415, "Upload a PDF, DOCX, or UTF-8 text file")
    if not text.strip():
        raise HTTPException(422, "No text found in resume")
    extracted = analyze_resume(text)
    filename = request.query_params.get("filename", "Uploaded resume")[:180]
    resume_id = storage.save_resume(user_id, filename, text, extracted)
    return {"id": resume_id, "text": text, "profile": extracted}


@app.post("/api/resumes", status_code=201)
def create_text_resume(request: TextResumeRequest, user_id: int = Depends(current_user)):
    extracted = analyze_resume(request.resume_text)
    resume_id = storage.save_resume(user_id, request.filename[:180], request.resume_text, extracted)
    return {"id": resume_id, "profile": extracted}


@app.get("/api/resumes")
def list_resumes(user_id: int = Depends(current_user)):
    return storage.resumes(user_id)


@app.get("/api/resumes/{resume_id}")
def get_resume(resume_id: int, user_id: int = Depends(current_user)):
    found = storage.get_resume(user_id, resume_id)
    if not found:
        raise HTTPException(404, "Resume not found")
    return found


@app.delete("/api/resumes/{resume_id}")
def delete_resume(resume_id: int, user_id: int = Depends(current_user)):
    if not storage.delete_resume(user_id, resume_id):
        raise HTTPException(404, "Resume not found")
    return {"status": "deleted"}
