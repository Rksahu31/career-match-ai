# 2. Intelligent Job Matching & Career Recommendation System

We will build this as an **end-to-end AI-powered career recommendation platform** that helps students find suitable internships, understand their skill gaps, and receive personalized learning roadmaps.

Before writing any code, we should finalize the system architecture, datasets, features, technical requirements, and development procedure.

---

## 1. Project objective

The system should answer five important questions for a student.

- What skills do I currently have?
- Which internships or jobs are suitable for me?
- How well does my resume match a particular job?
- What skills am I missing?
- What should I learn to become eligible for that job?

### Example

Suppose a student uploads a resume containing the following skills.

**Python, SQL, Pandas, NumPy, Machine Learning, Git**

The system might generate the following illustrative recommendations.

| Recommended internship | Match score | Missing skills |
|---|---:|---|
| Data Analyst Intern | 92% | Power BI |
| Machine Learning Intern | 85% | Scikit-learn, Model Deployment |
| Data Science Intern | 81% | Statistics, Tableau |
| Python Developer Intern | 74% | Django, REST APIs |
| AI Engineer Intern | 65% | PyTorch, Transformers |

When the student selects Machine Learning Intern, the system generates a personalized learning roadmap.

| Week | Topic | Practical task |
|---|---|---|
| 1 | Scikit-learn fundamentals | Build a classification model |
| 2 | Model evaluation | Compare multiple ML models |
| 3 | FastAPI | Create a prediction API |
| 4 | Model deployment | Deploy an ML application |

These scores are illustrative compatibility scores. They do not represent hiring probabilities.

---

# 2. Features required in the system

We can divide the system into eight major modules.

| Module | Functionality | Technology |
|---|---|---|
| Resume Analyzer | Extract information from resumes | spaCy, PyMuPDF |
| Skill Extraction | Identify technical and relevant soft skills | NLP, spaCy, Skill taxonomy |
| Job Discovery | Search available jobs and internships | APIs, FAISS |
| Job Classification | Categorize job descriptions | Scikit-learn |
| Job Matching | Rank jobs according to resume compatibility | Sentence Transformers, ML |
| Skill Gap Analyzer | Identify missing required skills | NLP, Skill mapping |
| Learning Recommender | Recommend courses and learning materials | RAG, FAISS |
| AI Career Assistant | Generate personalized explanations and roadmaps | LangGraph, LLM |

### Additional platform features

- User registration and login
- Resume upload in PDF and DOCX formats
- Student profile management
- Job search and filtering
- Resume-to-job comparison
- Match score visualization
- Saved jobs
- Personalized learning dashboard
- Learning progress tracking
- Resume improvement suggestions
- AI career chatbot
- Recommendation history

---

# 3. Complete system architecture

```text
                  STUDENT / USER
                        │
                        ▼
              ┌──────────────────┐
              │ Frontend Web App │
              │ React / Next.js  │
              └────────┬─────────┘
                       │
                       ▼
              ┌──────────────────┐
              │ FastAPI Backend  │
              └────────┬─────────┘
                       │
        ┌──────────────┴──────────────┐
        ▼                             ▼
 ┌─────────────────┐         ┌─────────────────┐
 │ Resume Upload   │         │ Job Collection  │
 │ PDF / DOCX      │         │ Dataset / APIs  │
 └────────┬────────┘         └────────┬────────┘
          │                           │
          ▼                           ▼
 ┌─────────────────┐         ┌─────────────────┐
 │ Resume Parsing  │         │ Job Description │
 │ NLP + spaCy     │         │ Processing      │
 └────────┬────────┘         └────────┬────────┘
          │                           │
          ▼                           ▼
 ┌─────────────────┐         ┌─────────────────┐
 │ Candidate       │         │ Job Skills and  │
 │ Skill Profile   │         │ Requirements    │
 └────────┬────────┘         └────────┬────────┘
          │                           │
          └─────────────┬─────────────┘
                        ▼
             ┌─────────────────────┐
             │ Sentence Transformer│
             │ Embedding Generation│
             └──────────┬──────────┘
                        ▼
             ┌─────────────────────┐
             │ FAISS Vector Search │
             └──────────┬──────────┘
                        ▼
             ┌─────────────────────┐
             │ ML Ranking Engine   │
             │ Compatibility Score │
             └──────────┬──────────┘
                        ▼
             ┌─────────────────────┐
             │ Skill Gap Analysis  │
             └──────────┬──────────┘
                        ▼
             ┌─────────────────────┐
             │ RAG Knowledge Base  │
             │ Learning Resources  │
             └──────────┬──────────┘
                        ▼
             ┌─────────────────────┐
             │ LangGraph AI Agents │
             └──────────┬──────────┘
                        ▼
             ┌─────────────────────┐
             │ Personalized Results│
             │ Jobs + Roadmap      │
             └─────────────────────┘
```

PostgreSQL will store structured application data, while FAISS will handle vector similarity searches.

---

# 4. Technical stack

I recommend the following complete technology stack.

## A. Frontend

| Technology | Purpose |
|---|---|
| React.js or Next.js | Web application |
| Tailwind CSS | UI styling |
| Recharts | Analytics and visualizations |
| Axios or Fetch API | Backend communication |
| Lucide React | Icons |

## B. Backend

| Technology | Purpose |
|---|---|
| Python 3.11 | Main programming language |
| FastAPI | REST APIs |
| Uvicorn | Application server |
| Pydantic | Data validation |
| SQLAlchemy | Database interaction |
| Alembic | Database migrations |
| JWT | Authentication |

## C. AI, ML and NLP

| Technology | Purpose |
|---|---|
| spaCy | NLP and entity recognition |
| Scikit-learn | Classification, ranking and evaluation |
| Sentence Transformers | Semantic embeddings |
| FAISS | Vector similarity search |
| LangGraph | AI agent orchestration |
| LangChain | Optional RAG integrations |
| Pandas | Data processing |
| NumPy | Numerical calculations |
| PyMuPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| RapidFuzz | Skill name normalization |
| LLM | Career advice and roadmap generation |

## D. Database and deployment

| Technology | Purpose |
|---|---|
| PostgreSQL | Main database |
| FAISS | Vector indexes |
| Local storage or S3 | Resume storage |
| Docker | Containerization |
| GitHub | Version control |
| Vercel | Frontend deployment option |
| Render or Railway | Backend deployment option |

---

# 5. Datasets required before building

**This is one of the most important parts of the project.** The quality of our recommendations will depend heavily on the quality of our datasets.

We need five types of datasets.

## Dataset 1 — Resume dataset

Used for resume parsing, skill extraction and profile analysis.

Potential sources include

- [Kaggle Resume Dataset](https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset)
- [Kaggle Updated Resume Dataset](https://www.kaggle.com/datasets/gauravduttakiit/resume-dataset)
- Synthetic student resumes
- Anonymized resumes collected with consent

Required information

```json
{
  "resume_id": 101,
  "education": "B.Tech Computer Science",
  "skills": ["Python", "SQL", "Pandas"],
  "experience_months": 3,
  "projects": ["House Price Prediction"],
  "certifications": ["Machine Learning"],
  "preferred_role": "Data Scientist"
}
```

## Dataset 2 — Job description dataset

Used for classification, semantic search and job matching.

Potential sources include

- [LinkedIn Job Postings Dataset](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings)
- [Adzuna API](https://developer.adzuna.com/)
- [Remotive API](https://remotive.com/api/remote-jobs)
- Company career pages with permitted access
- Manually curated internship descriptions

Required information

```json
{
  "job_id": 501,
  "title": "Machine Learning Intern",
  "company": "Example Technologies",
  "location": "Bangalore",
  "job_type": "Internship",
  "required_skills": ["Python", "Scikit-learn", "SQL"],
  "preferred_skills": ["Docker", "FastAPI"],
  "experience_months": 0,
  "description": "Develop and evaluate ML models",
  "apply_url": "https://example.com/jobs/501"
}
```

## Dataset 3 — Skill knowledge base

Used to standardize skill names and identify relationships between skills.

Recommended sources

- [ESCO Skills Database](https://esco.ec.europa.eu/en)
- [O*NET Database](https://www.onetcenter.org/database.html)
- Manually curated technical skills

Example

| Skill | Alternative names | Category |
|---|---|---|
| Python | Python3, Python 3 | Programming |
| JavaScript | JS, ECMAScript | Programming |
| Machine Learning | ML | Artificial Intelligence |
| Scikit-learn | sklearn, scikit learn | ML Framework |
| PostgreSQL | Postgres | Database |
| Natural Language Processing | NLP | Artificial Intelligence |

This prevents the system from treating `sklearn` and `Scikit-learn` as different skills.

## Dataset 4 — Learning resource dataset

Used for RAG-based learning recommendations.

Potential sources

- official documentation
- freeCodeCamp
- Coursera
- edX
- Kaggle Learn
- YouTube educational resources
- GeeksforGeeks
- Microsoft Learn

Example

| Skill | Resource | Level | Cost |
|---|---|---|---|
| Python | Python Official Tutorial | Beginner | Free |
| SQL | SQLBolt | Beginner | Free |
| ML | Kaggle Intro to ML | Beginner | Free |
| FastAPI | FastAPI Documentation | Intermediate | Free |
| Git | GitHub Skills | Beginner | Free |

We should store verified resource URLs, descriptions, prerequisites, difficulty levels, and estimated learning time. Dataset licenses and API terms should be checked before importing content.

## Dataset 5 — Resume-job matching dataset

This is essential for training and properly evaluating the recommendation system.

| Resume ID | Job ID | Relevance |
|---|---|---:|
| R001 | J001 | 3 |
| R001 | J002 | 2 |
| R001 | J003 | 0 |
| R002 | J001 | 1 |
| R002 | J004 | 3 |

Relevance labels

- **0** — Unsuitable
- **1** — Slightly relevant
- **2** — Relevant
- **3** — Highly relevant

We can create this dataset through manual annotation using a consistent evaluation rubric.

Public resume and job datasets do not necessarily contain these matching labels.

### Recommended initial dataset size

| Dataset | Prototype target | Expanded target |
|---|---:|---:|
| Resumes | 100 | 2,000+ |
| Job descriptions | 1,000 | 10,000+ |
| Standardized skills | 300 | 2,000+ |
| Learning resources | 200 | 1,000+ |
| Labeled resume-job pairs | 500 | 5,000+ |
| Skill-annotated resumes | 50 | 300+ |

These are planning targets. We can begin development with smaller samples.

---

# 6. How NLP will work

The NLP module converts unstructured resume text into structured information.

### Processing pipeline

```text
Upload Resume
      ↓
Extract Raw Text
      ↓
Clean and Normalize Text
      ↓
Identify Resume Sections
      ↓
Named Entity Recognition
      ↓
Skill Extraction
      ↓
Skill Normalization
      ↓
Generate Candidate Profile
```

### Information to extract

- Name
- Email
- Phone number
- Education
- Degree
- Graduation year
- Technical skills
- Relevant soft skills
- Work experience
- Internships
- Projects
- Certifications
- Languages

### Techniques we will use

| Technique | Application |
|---|---|
| Regular expressions | Email, phone numbers, dates |
| spaCy NER | Organizations, people and locations |
| spaCy PhraseMatcher | Technical skill extraction |
| Fuzzy matching | Spelling variations |
| Sentence embeddings | Contextual similarity |
| Custom NER | Domain-specific entities when labeled data is available |

We will exclude personal identifiers such as names and contact details from compatibility scoring.

---

# 7. How Machine Learning will work

We will implement three main ML components.

## Model 1 — Job classification

Predict the category of a job description.

Example categories

- Data Science
- Machine Learning
- Artificial Intelligence
- Web Development
- Backend Development
- Frontend Development
- Cybersecurity
- Cloud Computing
- Data Analytics
- DevOps
- Mobile Development

### Algorithms

We can train and compare

- Logistic Regression
- Multinomial Naive Bayes
- Random Forest
- Linear SVM

Initial pipeline

```text
Job Description
       ↓
Text Preprocessing
       ↓
TF-IDF Vectorization
       ↓
Classification Model
       ↓
Predicted Job Category
```

We can then compare the baseline against a classifier using sentence embeddings.

## Model 2 — Candidate-job matching

This will be the core of our system.

We will use Sentence Transformers to understand the semantic meaning of resumes and job descriptions.

Recommended starting model

```text
sentence-transformers/all-MiniLM-L6-v2
```

It generates 384-dimensional embeddings and is suitable for a CPU-based prototype.

```text
Resume Text ──→ Resume Embedding ──┐
                                   ├──→ Cosine Similarity
Job Text ─────→ Job Embedding ─────┘
```

Long resumes and job descriptions should be processed in sections to avoid losing information through model input truncation.

### Compatibility scoring algorithm

I recommend starting with a hybrid scoring approach.

| Matching factor | Initial weight |
|---|---:|
| Required skill match | 40% |
| Semantic similarity | 30% |
| Project relevance | 15% |
| Experience match | 10% |
| Education match | 5% |
| **Total** | **100%** |

The initial formula would be

\[
Score = 0.40S + 0.30M + 0.15P + 0.10E + 0.05D
\]

Where each component is normalized to a 0–100 scale.

- \(S\) = Skill match
- \(M\) = Semantic match
- \(P\) = Project relevance
- \(E\) = Experience match
- \(D\) = Education match

### Example calculation

| Factor | Score | Weighted contribution |
|---|---:|---:|
| Skills | 90 | 36 |
| Semantic similarity | 85 | 25.5 |
| Projects | 80 | 12 |
| Experience | 70 | 7 |
| Education | 100 | 5 |
| **Final score** | | **85.5%** |

These weights are an initial design choice. We will validate and adjust them using labeled data. Requirements that a job does not specify should be excluded and the remaining weights redistributed.

Later, we can train a ranking model using labeled resume-job pairs.

## Model 3 — Recommendation model

The recommendation engine will perform the following steps.

1. Convert jobs into embeddings.
2. Store job embeddings in FAISS.
3. Convert the candidate profile into embeddings.
4. Retrieve the top 50 relevant jobs.
5. Apply eligibility and preference filters.
6. Calculate detailed compatibility scores.
7. Re-rank the candidates' job recommendations.
8. Return the top 10 jobs with explanations.

---

# 8. Skill gap analysis

Suppose a student's current skills are

```text
Python
SQL
Pandas
NumPy
Git
```

The selected job requires

```text
Python
SQL
Pandas
Scikit-learn
Docker
FastAPI
```

The system produces

| Skill | Status | Priority |
|---|---|---|
| Python | ✅ Found | — |
| SQL | ✅ Found | — |
| Pandas | ✅ Found | — |
| Scikit-learn | ❌ Missing | High |
| FastAPI | ❌ Missing | High |
| Docker | ❌ Missing | Medium |

Required skill coverage

\[
\frac{3}{6}\times100 = 50\%
\]

The system should also distinguish between a skill missing from the resume and a skill the student genuinely does not possess. Students should be able to confirm or correct extracted skills.

### Advanced skill gap analysis

We can analyze multiple recommended jobs to identify the most valuable skills to learn.

| Missing skill | Required in top 20 jobs | Learning priority |
|---|---:|---|
| Scikit-learn | 17/20 | Very High |
| FastAPI | 14/20 | High |
| Docker | 11/20 | High |
| AWS | 8/20 | Medium |
| Kubernetes | 3/20 | Low |

This helps students prioritize skills that unlock more opportunities.

---

# 9. How RAG will work

RAG stands for **Retrieval-Augmented Generation**.

We will use it to generate career recommendations grounded in retrieved job descriptions, skill requirements, and verified learning resources.

### RAG pipeline

```text
Job Descriptions       Learning Resources
        │                      │
        └──────────┬───────────┘
                   ▼
           Document Processing
                   ↓
                Chunking
                   ↓
          Embedding Generation
                   ↓
              FAISS Index
                   ↓
            User Question
                   ↓
          Relevant Retrieval
                   ↓
           Context + LLM
                   ↓
        Personalized Answer
          with Source Links
```

### Example user question

> I know Python and SQL. What should I learn to become a machine learning engineer in three months?

The system will retrieve

- Relevant machine learning job requirements
- The student's current skills
- Missing skills
- Learning prerequisites
- Suitable learning resources

The LLM will then generate a personalized three-month learning plan with supporting resource links.

### LLM options

| Option | Cost model | Requirement |
|---|---|---|
| OpenAI API | Usage-based | API key |
| Gemini API | Free-tier availability and paid usage | API key |
| Groq API | Free-tier availability and paid usage | API key |
| Ollama with local models | No API usage fee | Suitable hardware |

We can develop the core matching system without a paid LLM API.

---

# 10. How Agentic AI will work

We will use **LangGraph** to coordinate specialized AI agents.

## Agent 1 — Resume Analysis Agent

Responsibilities

- Read the resume.
- Extract candidate information.
- Identify skills and experience.
- Identify incomplete information.
- Generate a structured candidate profile.

## Agent 2 — Job Discovery Agent

Responsibilities

- Understand career preferences.
- Retrieve relevant internships.
- Apply job filters.
- Call the matching engine.
- Return ranked recommendations.

## Agent 3 — Skill Gap Analysis Agent

Responsibilities

- Compare candidate skills with job requirements.
- Identify missing skills.
- Separate mandatory and preferred requirements.
- Prioritize learning opportunities.

## Agent 4 — Learning Plan Agent

Responsibilities

- Retrieve learning resources.
- Consider available study hours.
- Identify prerequisites.
- Generate weekly learning plans.
- Recommend practical projects.

## Agent 5 — Career Advisor Agent

Responsibilities

- Explain match scores.
- Answer career-related questions.
- Suggest resume improvements.
- Explain alternative career paths.

### LangGraph workflow

```text
                     START
                       │
                       ▼
              Resume Analysis Agent
                       │
                       ▼
              Candidate Validation
                       │
                       ▼
               Job Discovery Agent
                       │
                       ▼
                Matching Engine
                       │
                       ▼
              Skill Gap Analysis Agent
                       │
                       ▼
               Learning Plan Agent
                       │
                       ▼
                Career Advisor Agent
                       │
                       ▼
                 Final Response
                       │
                      END
```

The matching engine will calculate scores deterministically or through trained models. The LLM will explain the results and generate personalized advice.

---

# 11. Database design

We should plan the following database tables.

| Table | Purpose |
|---|---|
| `users` | Account information |
| `profiles` | Student details and preferences |
| `resumes` | Uploaded resume metadata and extracted text |
| `skills` | Standardized skill dictionary |
| `user_skills` | Candidate skills and supporting evidence |
| `jobs` | Job and internship descriptions |
| `job_skills` | Required and preferred skills |
| `job_matches` | Compatibility scores and explanations |
| `skill_gaps` | Missing skills |
| `learning_resources` | Courses and tutorials |
| `learning_plans` | Personalized roadmaps |
| `learning_progress` | Completed learning activities |
| `saved_jobs` | Bookmarked opportunities |
| `chat_history` | Career assistant conversations |
| `feedback` | User ratings and recommendation feedback |

We should also implement secure password hashing, access controls, file validation, resume deletion, and privacy controls.

---

# 12. Frontend pages

Our application should contain the following screens.

| Page | Main functionality |
|---|---|
| Landing Page | Project introduction |
| Login/Register | Authentication |
| Dashboard | Career overview |
| Resume Analyzer | Upload and analyze resume |
| Job Recommendations | Ranked job listings |
| Job Details | Compatibility breakdown |
| Custom Job Matcher | Paste and compare a job description |
| Skill Gap Analysis | Missing skill visualization |
| Learning Roadmap | Personalized weekly plan |
| Learning Resources | Recommended courses |
| AI Career Assistant | Interactive chatbot |
| Saved Jobs | Bookmarked opportunities |
| Profile Settings | Preferences and account management |

### Example dashboard layout

```text
┌──────────────────────────────────────────────────────────┐
│ CareerMatch AI                          Student Profile  │
├──────────────┬───────────────────────────────────────────┤
│              │                                           │
│ Dashboard    │  Skills Found     Matching Jobs    Gaps    │
│              │      18                42            6     │
│ Resume       │                                           │
│              │  Top Recommended Internships              │
│ Jobs         │  ┌─────────────────────────────────────┐  │
│              │  │ Data Analyst Intern          92%    │  │
│ Skill Gaps   │  │ ML Intern                    85%    │  │
│              │  │ Python Developer Intern      78%    │  │
│ Roadmap      │  └─────────────────────────────────────┘  │
│              │                                           │
│ AI Assistant │  Skills to Improve                        │
│              │  Docker • FastAPI • Scikit-learn          │
│ Saved Jobs   │                                           │
│              │  Learning Progress                        │
│ Settings     │  ███████████░░░░░░░░░  55%                │
└──────────────┴───────────────────────────────────────────┘
```

---

# 13. Project folder structure

We can follow a modular project structure.

```text
intelligent-job-matching/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   │
│   │   ├── api/
│   │   │   ├── auth.py
│   │   │   ├── resumes.py
│   │   │   ├── jobs.py
│   │   │   ├── matching.py
│   │   │   └── recommendations.py
│   │   │
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │
│   │   ├── nlp/
│   │   │   ├── resume_parser.py
│   │   │   ├── skill_extractor.py
│   │   │   └── entity_recognition.py
│   │   │
│   │   ├── ml/
│   │   │   ├── classifier.py
│   │   │   ├── embeddings.py
│   │   │   ├── matcher.py
│   │   │   └── ranker.py
│   │   │
│   │   ├── rag/
│   │   │   ├── vector_store.py
│   │   │   ├── retriever.py
│   │   │   └── generator.py
│   │   │
│   │   └── agents/
│   │       ├── resume_agent.py
│   │       ├── job_agent.py
│   │       ├── skill_gap_agent.py
│   │       ├── learning_agent.py
│   │       ├── advisor_agent.py
│   │       └── workflow.py
│   │
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── components/
│   ├── public/
│   └── package.json
│
├── data/
│   ├── raw/
│   ├── processed/
│   ├── skills/
│   ├── learning_resources/
│   └── evaluation/
│
├── trained_models/
├── vector_indexes/
├── notebooks/
├── scripts/
├── evaluation/
├── docs/
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

# 14. System requirements before development

## Hardware requirements

You can build this project on a normal laptop.

| Component | Minimum | Recommended |
|---|---|---|
| RAM | 8 GB | 16 GB |
| Processor | Modern 4-core CPU | Modern 6-core CPU or better |
| Available storage | 15 GB | 30 GB+ |
| GPU | Optional | NVIDIA GPU for heavier workloads |
| Operating system | Windows/Linux/macOS | Any supported OS |
| Internet | Required for initial downloads | Stable connection |

A dedicated GPU is unnecessary for the initial version using MiniLM and a hosted LLM. Running larger local LLMs may require considerably more memory.

## Software to install

| Software | Purpose | Priority |
|---|---|---|
| [Python 3.11](https://www.python.org/downloads/) | Backend and machine learning | Required |
| [VS Code](https://code.visualstudio.com/) | Code editor | Recommended |
| [Git](https://git-scm.com/downloads) | Version control | Required |
| [Node.js LTS](https://nodejs.org/) | Frontend development | Required for React |
| [PostgreSQL](https://www.postgresql.org/download/) | Database | Required for full version |
| [Postman](https://www.postman.com/downloads/) | API testing | Optional |
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | Containerization | Optional initially |
| [Ollama](https://ollama.com/) | Local LLM | Optional |
| Jupyter Notebook | ML experimentation | Recommended |

### VS Code extensions

- Python
- Pylance
- Jupyter
- ESLint
- Prettier
- Tailwind CSS IntelliSense
- Docker
- GitLens

## Python libraries

These are the main dependencies we will need throughout development.

```text
fastapi
uvicorn
python-multipart
pydantic
pydantic-settings

numpy
pandas
scikit-learn
scipy
joblib

spacy
sentence-transformers
faiss-cpu
rapidfuzz

pymupdf
python-docx

langgraph
langchain
langchain-community

sqlalchemy
psycopg
alembic

python-dotenv
PyJWT
pwdlib[argon2]

httpx
pytest
jupyter
matplotlib
seaborn
```

We will select compatible versions and install them in an isolated Python virtual environment during development.

## Accounts and API keys

| Account | Required? | Purpose |
|---|---|---|
| GitHub | Recommended | Source code management |
| Kaggle | Recommended | Dataset downloads |
| Hugging Face | Optional for public models | Model access |
| Gemini, Groq or OpenAI | Optional initially | LLM integration |
| Adzuna | Optional | Live job discovery |
| Vercel | Optional | Deployment |
| Render or Railway | Optional | Backend hosting |

We can complete the initial prototype using free and open-source tools without purchasing API credits.

---

# 15. Evaluation metrics

Since your project includes NLP, ML, RAG and recommendation systems, we should evaluate each component separately.

| Component | Evaluation metric | Initial target |
|---|---|---:|
| Skill extraction | F1-score | ≥ 0.85 |
| Job classification | Accuracy | ≥ 85% |
| Job classification | Macro F1-score | ≥ 0.80 |
| Job recommendation | Precision@5 | ≥ 0.80 |
| Job recommendation | Precision@10 | ≥ 0.70 |
| Job ranking | NDCG@10 | ≥ 0.80 |
| Ranking accuracy | Pairwise accuracy | ≥ 80% |
| RAG retrieval | Recall@5 | ≥ 0.80 |
| RAG generation | Citation correctness | ≥ 90% |

These are proposed evaluation goals, not achieved results.

### Precision@K

Measures how many of the top K recommended jobs are relevant.

\[
Precision@K =
\frac{\text{Relevant jobs among top K}}{K}
\]

For example, if four out of five recommended internships are relevant, Precision@5 is 80%.

### NDCG@K

Measures whether the most relevant jobs appear near the top of the ranking.

\[
NDCG@K = \frac{DCG@K}{IDCG@K}
\]

### Skill extraction F1-score

Measures the balance between correctly extracted skills and missed skills.

\[
F1 = 2 \times
\frac{Precision \times Recall}{Precision + Recall}
\]

### Ranking accuracy

Measures how often the system ranks a more relevant job above a less relevant one.

\[
Accuracy =
\frac{\text{Correctly ordered job pairs}}
{\text{Total evaluated job pairs}}
\]

### Model comparison for research

We should experimentally compare the following approaches.

| Model | Approach |
|---|---|
| Model A | Keyword and skill matching |
| Model B | TF-IDF + Cosine Similarity |
| Model C | Sentence Transformer embeddings |
| Model D | Hybrid semantic and skill matching |
| Model E | Learned ranking model, when enough labels are available |

This comparison will make the project stronger for an academic presentation, research paper, and portfolio.

We should keep a separate human-labeled test set and prevent duplicate resumes or job descriptions from leaking across training and testing.

---

# 16. Step-by-step development procedure

We should build the system in phases and test each phase before moving forward.

| Phase | Work | Estimated time |
|---|---|---:|
| 0 | Requirements and environment setup | 1–2 days |
| 1 | Dataset collection and cleaning | 3–5 days |
| 2 | Resume parsing and NLP | 4–6 days |
| 3 | Skill extraction and normalization | 3–4 days |
| 4 | Job classification model | 2–3 days |
| 5 | Semantic matching and FAISS | 4–5 days |
| 6 | Hybrid ranking and skill gap analysis | 3–5 days |
| 7 | Learning resource collection and RAG | 4–5 days |
| 8 | LangGraph agents | 4–6 days |
| 9 | FastAPI and database integration | 4–6 days |
| 10 | Frontend development | 6–8 days |
| 11 | Testing and model evaluation | 4–6 days |
| 12 | Deployment and documentation | 2–4 days |

**Estimated total development time is approximately 6–10 weeks** with consistent work, depending on experience, dataset availability and time spent on annotation.

---

# 17. What we should build first

I recommend dividing the project into three versions.

## Version 1 — Core AI prototype (MVP)

- [ ] Resume upload
- [ ] Resume text extraction
- [ ] Skill identification
- [ ] Job dataset processing
- [ ] Job classification
- [ ] Semantic similarity
- [ ] FAISS search
- [ ] Top 10 job recommendations
- [ ] Compatibility scoring
- [ ] Missing skill identification
- [ ] Basic ML evaluation

## Version 2 — Intelligent career recommendation

- [ ] Learning resource knowledge base
- [ ] RAG pipeline
- [ ] Personalized learning roadmap
- [ ] LangGraph agents
- [ ] Resume improvement suggestions
- [ ] AI career chatbot
- [ ] Live job API integration

## Version 3 — Complete web application

- [ ] User authentication
- [ ] PostgreSQL integration
- [ ] Professional frontend
- [ ] Analytics dashboard
- [ ] Learning progress tracking
- [ ] Feedback-based recommendations
- [ ] Model comparison reports
- [ ] Docker and deployment
- [ ] Project documentation

This approach gives us a working AI prototype early, allowing us to validate recommendation quality before investing heavily in the interface.

---

# 18. Things you should confirm before we start building

Please provide the following details so I can tailor the implementation to your system and project requirements.

| Question | My recommendation |
|---|---|
| 1. Which operating system are you using? | Windows 11 or Linux |
| 2. How much RAM do you have? | 16 GB preferred |
| 3. Do you have a dedicated GPU? | Optional |
| 4. What is your Python knowledge level? | Beginner or intermediate is sufficient |
| 5. What is your ML knowledge level? | Basic understanding is sufficient |
| 6. Is this a final-year project, research project or portfolio project? | Determines documentation and evaluation depth |
| 7. Do you want completely free tools? | Yes, initially |
| 8. Which country should we target for internships? | Depends on your target users |
| 9. Which frontend do you prefer? | React + Tailwind CSS |
| 10. How much time do you have to complete it? | 6–10 weeks recommended |
| 11. Do you want real-time jobs or dataset-based jobs? | Both, starting with datasets |

You can reply in this simple format.

```text
OS:
RAM:
Processor:
GPU:
Python level:
ML level:
Project type:
Free or paid APIs:
Target country:
Frontend preference:
Deadline:
Real-time jobs or datasets:
```

**My recommendation is to start with Phase 0 — environment setup, project structure, dependency configuration and dataset preparation.** Then we will implement each module step by step, including complete code, execution commands, explanations, testing, and evaluation.