# Intelligent Job Matching and Career Recommendation System

## 1. Problem and goal

Students often search across many internship sites without knowing which roles fit their current skills. Job descriptions are inconsistent, and a student may not know whether a missing skill matters or what to learn next. This project brings resume analysis, internship matching, skill-gap analysis, and a learning plan into one application focused on India.

The application answers five practical questions:

1. **What skills do I have?** It extracts known skills from a resume and lets the student correct the result.
2. **Which internships suit me?** It ranks available listings against the resume.
3. **How well do I match a job?** It shows a compatibility score and its component factors.
4. **What am I missing?** It compares the profile with the skills recognized in a listing.
5. **What should I learn or build?** It creates a weekly plan and can explain that plan with Gemini.

The score is a comparison aid, **not** a probability of being hired or a decision about eligibility.

## 2. What the current system actually does

A visitor sees sample opportunity cards and technology news. After registering and logging in, a candidate can upload a PDF, DOCX, or text resume, or paste resume text. The backend extracts text, detects skills, and stores resumes and profile data in a database. The candidate can correct skills, request ranked internship matches, inspect the matched and missing skills for a role, open the listing on its source site, compare a pasted job description, build a roadmap, track progress, and ask the career assistant questions.

The deployed app requests Indian internships from the public Youth4work feed. When that feed is unavailable or empty, it uses a **clearly labeled synthetic catalog** for demonstration. The feed currently uses the search result's title and listed skills; it does not fetch every full job description. Sparse listings therefore yield incomplete skill-gap estimates. The assistant retrieves relevant job and learning-resource records before asking Gemini to answer. If Gemini is unavailable, a limited template response is returned.

### Implemented outcome

- A working web app is deployed on Vercel, with Neon Postgres for persistent account and resume data.
- Live India internship cards show the employer and link to the source posting when the feed responds.
- The app produces an explainable compatibility ranking, visible skill gaps, and at least three project-planning/build/evidence weeks for a role with no recognized gaps. Skill-learning steps are added before the project weeks when gaps exist.
- Gemini has produced working career answers and roadmap explanations in the deployed app.
- Automated tests cover the matching, storage, cloud integration, feed mapping, and roadmap paths.

### What has **not** been established

- No real student or recruiter study has measured whether recommendations improve applications, interviews, or placements.
- There is no production-trained ranking or recommendation model learning from user outcomes. Production ranking uses a weighted formula and semantic similarity.
- The live feed is a limited source, and a listing may expire after it is shown. Opening its source page is the way to check availability and apply.
- Resume parsing and Gemini answers can make mistakes. The student should verify extracted skills and source-linked claims.

## 3. How the system works

```text
Resume PDF/DOCX/TXT → text extraction → skill and section detection
                                        ↓
Youth4work listings → skill extraction → semantic similarity + weighted score
                                        ↓
                          ranked roles + matched/missing skills
                                        ↓
                     weekly roadmap + learning resources
                                        ↓
                  retrieved evidence → Gemini career answer
```

The matching formula has nominal weights of **40% required-skill coverage, 30% semantic or text similarity, 15% project similarity, 10% experience, and 5% education**. A factor is included only when the required data exists; the remaining weights are normalized. A high score therefore means the available evidence matches the listing, not that all hiring requirements are known.

## 4. Technology use in the actual project

“Use level” describes the role in the current implementation, not an invented percentage of total code. **Core production** means the deployed workflow relies on it. **Conditional production** means it runs for a particular action or if data is present. **Optional/local** means code exists but the main Vercel deployment does not require it.

| Technology | Use level | What it does here |
| --- | --- | --- |
| **Python** | Core production | Backend API, parsing, ranking, retrieval, roadmap, database access, and evaluation scripts. |
| **FastAPI + Pydantic** | Core production | HTTP endpoints and request validation for authentication, resumes, recommendations, comparisons, roadmaps, and assistant questions. |
| **React + JavaScript** | Core production | Landing page, signed-in dashboard, forms, job cards, roadmap, progress controls, and assistant display. |
| **Vite, Node.js, npm** | Build time | Install frontend packages and build the React assets deployed with FastAPI. Node.js is not the backend server. |
| **Vercel** | Core production hosting | Serves the frontend and runs the FastAPI deployment. |
| **Neon Postgres + psycopg** | Core production storage | Persists users, password hashes, sessions, profiles, resumes, saved jobs, progress, feedback, and recommendation history. |
| **SQLite** | Local development | Provides the same application's local database when `DATABASE_URL` is absent. |
| **Youth4work public API** | Core production job source, availability dependent | Supplies India internship search results, employer names, listed skills, and links to the source posting. The first results page is used. |
| **Hacker News API** | Conditional production | Supplies landing-page technology news when reachable; reading links are the fallback. It is not the current India internship source. |
| **Gemini generation API** | Conditional production | Answers career questions and explains roadmaps after a user asks. The key stays server-side. |
| **Gemini Embedding API** | Conditional production | Converts a resume query and job/resource text into vectors for semantic ranking and retrieval. Lexical retrieval is the fallback if this fails. |
| **Custom NLP rules and regex** | Core production | Detect resume sections, contact fields, known skill phrases, and aliases. Also handles the fallback when spaCy is absent. |
| **RapidFuzz** | Conditional production | Normalizes a skill name when an exact alias match is not found. |
| **PyMuPDF / python-docx** | Conditional production | Extracts text when a user uploads a PDF or DOCX. Plain text requires neither. |
| **RAG pipeline** | Conditional production | Builds job/resource records, retrieves relevant ones, passes them to Gemini, and returns numbered sources. This is application code, not a separate hosted vector database. |
| **Scikit-learn** | Optional/local | Provides TF-IDF similarity fallback and a script for training a job category classifier. The trained classifier is used only when a model path is configured; production normally uses title/description rules for classification. |
| **spaCy** | Optional/local | PhraseMatcher for skills and a small entity pipeline when installed and usable. Vercel does not install it in the core dependencies, so production uses the rule/regex path. |
| **Sentence Transformers + FAISS + NumPy** | Optional/local | Local embeddings and vector search when the ML extras and model are available. Production semantic search uses Gemini instead. NumPy supports this local vector path. |
| **LangGraph** | Optional/local | Defines resume-analysis, job-discovery, gap, learning-plan, and advice nodes. If absent, the same stages run directly; the Vercel core dependencies do not include LangGraph. |
| **LangChain Core** | Optional/local | Wraps retrieved records as `Document` objects if installed. Retrieval also works with plain dictionaries. |
| **Pandas** | Offline utility | Reads CSV files in the job-import script. It is also a skill the app recognizes and a linked learning topic; it is not required for ordinary production requests. |
| **Ollama** | Optional local LLM | Runs a local model when no Gemini API key is configured. It is not used by the deployed Gemini setup. |
| **Recharts / Lucide React** | Frontend presentation | Draws compatibility charts and icons. |

**Adzuna** has an optional feed adapter, but it needs API credentials and is not the configured source. It should not be described as an active deployed integration.

## 5. Evaluation and evidence

The repository implements Precision@K, NDCG@K, pairwise ranking accuracy, and skill-extraction F1. Running `python -m scripts.evaluate` on **six synthetic resumes** produced Precision@5 **0.300**, NDCG@5 **0.994**, pairwise accuracy **0.961**, and skill F1 **1.000**. These are smoke-test figures from a small constructed dataset, **not** a real-world accuracy claim. The low Precision@5 also reflects dividing by five even when a case has fewer than five highly relevant jobs.

The project currently has **15 passing automated tests** and a successful production frontend build. The deployed browser flow was checked with a live listing: matching returned a real employer, the roadmap showed Weeks 1–3, and Gemini generated a separate explanation. This confirms functional behavior for that path, not overall recommendation quality.

## 6. Interview questions with short answers

1. **What problem does this project solve?**
   It helps students turn a resume into a ranked set of internships, understand the evidence behind each match, identify recognized skill gaps, and choose concrete next steps.

2. **How is a resume parsed?**
   PDF text comes from PyMuPDF, DOCX text from python-docx, and plain text is read directly. Python code detects sections and known skill aliases; spaCy can enhance phrase and entity extraction locally. Students can correct the detected skills.

3. **How is the compatibility score calculated?**
   The backend combines required-skill coverage, semantic or lexical similarity, project similarity, experience, and education. It normalizes the weights of available factors and shows those factors with each match. The score is not a hiring probability.

4. **Why use embeddings as well as keyword matching?**
   Keyword matching recognizes explicit skills such as Python or SQL. Embeddings help compare the meaning of resume evidence and job text even when the wording differs. Skill coverage remains visible so the score is explainable.

5. **What happens if Gemini or the job feed fails?**
   Matching can use TF-IDF or lexical similarity, advice can use a limited template, and clearly labeled sample roles can be shown if live listings are unavailable. The fallback avoids presenting synthetic employers as open vacancies.

6. **Where is RAG used?**
   The assistant retrieves the most relevant job and learning-resource records, gives those records to Gemini, and returns numbered source links. Retrieval grounds the answer, although the generated text still needs verification.

7. **Are LangGraph and FAISS running in production?**
   No. Their integrations exist as optional local paths. The deployed app uses direct workflow execution and Gemini embeddings; it does not require local FAISS or Sentence Transformers.

8. **How do you protect account and resume data?**
   Production data is stored in Neon Postgres. Passwords use salted `scrypt` hashes, sessions store a hash of the bearer token, and resume endpoints require login. Gemini receives confirmed skills and limited resume excerpts with email and phone patterns redacted; other personal details could still appear in free text, so privacy work remains important.

9. **What do the evaluation numbers prove?**
   They show that metrics and pipeline behavior work on six synthetic labeled examples. They do not prove quality on real resumes or predict placement outcomes. A real evaluation needs permissioned resumes, job relevance labels, skill annotations, and held-out testing.

10. **What would you improve next?**
    Fetch full descriptions for live listings, expand the licensed job sources, validate skill extraction with real annotations, collect explicit relevance feedback, evaluate ranking on a held-out dataset, and test advice quality with human review.
