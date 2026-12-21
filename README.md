# CareerMatch AI

Project overview, technology use, actual outcomes, limitations, and interview questions: [Project report](docs/project-report.md).

The production app is at [resume-rakesh-c931.vercel.app](https://resume-rakesh-c931.vercel.app/). Deployment details: [Vercel, Neon and Gemini guide](docs/deploy-vercel.md).

Implementation of the [supplied design](docs/project-specification.md), targeted at internships in India. The bundled jobs, resumes and labels are synthetic examples. Match scores measure compatibility according to the current model; they are not hiring probabilities.

## Run now

```powershell
.\scripts\start-app.cmd
```

The launcher uses the project's `.venv`, starts the local Ollama service and opens the API on port 8765. Keep the terminal open, then visit <http://127.0.0.1:8765/>. To install on another machine, run `python -m venv .venv` and `.\.venv\Scripts\python.exe -m pip install -e ".[documents,ml,agents]"`, then run `python -m scripts.download_models`. Download the [gemma3:1b model](https://ollama.com/library/gemma3%3A1b) with `ollama pull gemma3:1b` after installing Ollama. This workspace already contains the project-local Ollama runtime and models.

Keep PowerShell open and visit <http://127.0.0.1:8765/>. FastAPI serves the built React app at this address. Visitors see a public landing page with labeled sample internship and placement cards plus [Hacker News](https://github.com/HackerNews/API) technology stories. After registering or logging in, candidates can upload a resume, save pasted text, view matching results and use the dashboard. The API reference is at <http://127.0.0.1:8765/docs>. Install `python -m pip install -e ".[documents]"` for PDF and DOCX upload.

Node.js v26.15.1 and npm are installed inside `.tools/` for this project. To rebuild the React dashboard after editing it, run:

```powershell
.\scripts\build-frontend.cmd
```

The React build completed successfully. Its files are in `frontend/dist/`; FastAPI serves them automatically. The first dependency installation created `frontend/package-lock.json` for repeatable builds.

## Current implementation

| Design module | Implementation |
|---|---|
| Resume analysis | Text, PDF, DOCX; sections, contact details, experience months, skill aliases; students can correct skills. |
| Job data | Synthetic India catalog, category/location filter, CSV import for licensed data. |
| Job classification | Catalog labels and rule fallback; training script for a TF-IDF logistic regression classifier with held-out accuracy and macro F1. |
| Matching | 40/30/15/10/5 skill, text or semantic, project, experience and education factors; missing factors redistribute their weight. |
| Retrieval | Lexical default. With the `ml` extra, Sentence Transformers and FAISS are used automatically for semantic retrieval. |
| Skill gaps and roadmap | Required and preferred gaps; per-job weekly plan with resources and practical tasks. |
| RAG and advisor | Job and learning-resource retrieval, source references, Gemini on Vercel or local Ollama, and a template fallback. |
| Agents | Optional LangGraph stages for resume analysis, job discovery, gaps, learning plan and advice. |
| User features | Local account registration, login, stored resumes, profiles, saved jobs, learning progress, recommendation history, feedback and account deletion. Resume upload and personal analysis require login. |
| Opportunity feeds | Public sample cards; signed-in matching uses current India internships from the [Youth4work public API](https://blogs.youth4work.com/knowledgebase/free-jobs-api-india/) when available, with real employer names and application links. Optional [Adzuna](https://developer.adzuna.com/overview) credentials are also supported. |
| Frontend | Built React landing page and candidate dashboard served by FastAPI. The signed in results answer five questions about skills, suitable roles, match score, missing skills and learning steps. |

Local account and resume data use an excluded SQLite file (`career_match.db`). Production uses Neon Postgres through `DATABASE_URL`. The local server is intended for development only.

The signed-in dashboard requests India internships from Youth4work without an API key. If the provider is unavailable or returns no listings, it shows clearly labeled example roles with no application link. Optional Adzuna credentials can provide another feed. Sample landing cards never show fake apply buttons.

## Datasets and models

`data/synthetic_resumes.json` contains six synthetic examples for pipeline checks. Run:

```powershell
python -m scripts.evaluate
python -m unittest discover -s tests -v
```

The synthetic metrics confirm wiring and do not estimate real world accuracy. For actual quality claims, collect consented or licensed resumes, internships, skill annotations and human relevance judgments. Split by resume and deduplicate job descriptions across training and test sets.

To import a licensed job CSV with `id,title,company,description,category,location,type,required_skills,preferred_skills,experience_months,education,apply_url` columns, separate skills with `|`:

```powershell
python -m scripts.import_jobs .\jobs.csv .\data\processed_jobs.json
$env:CAREER_MATCH_JOBS_FILE = (Resolve-Path .\data\processed_jobs.json).Path
```

The `ml` extra installs spaCy, scikit-learn, Sentence Transformers, FAISS, Pandas, NumPy and RapidFuzz. The project-local `all-MiniLM-L6-v2` model is used when available. API requests can set `retrieval_mode` to `lexical`, `semantic` or `auto`. On this Windows setup, Smart App Control currently blocks native PyTorch, spaCy and a LangGraph dependency, so the running app uses regex skill extraction, scikit-learn TF-IDF ranking and the direct recommendation path. Semantic embedding search, spaCy entity recognition and LangGraph orchestration are integrated in code but cannot run until Windows permits those libraries. FAISS itself imports successfully. The app remains usable without changing the system security setting.

For a labeled classifier dataset with at least 20 jobs and four per class:

```powershell
python -m scripts.train_classifier .\labeled_jobs.csv .\trained_models\job_classifier.joblib
$env:CAREER_MATCH_CLASSIFIER = (Resolve-Path .\trained_models\job_classifier.joblib).Path
```

Only load classifier files you trained or trust. The model script writes a held-out accuracy and macro F1 report next to the model file.

## Remaining design work

The full specification proposes a much larger research and deployment project. The current code does not yet include a large verified learning corpus, a learned resume-job ranker, PostgreSQL migrations, production authentication controls, or deployment. The evaluation targets in the specification are goals, not achieved results. Those parts require data, credentials, infrastructure and separate validation.
