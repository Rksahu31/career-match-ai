# Deploy CareerMatch on Vercel

The app runs as one Vercel project: Vercel builds the React frontend and runs FastAPI as a Python function. Production uses Neon and Gemini.

## 1. Create accounts and repository

1. Create or sign in to [GitHub](https://github.com/signup) and [Vercel](https://vercel.com/signup). Connect GitHub in Vercel.
2. Create a **private** GitHub repository for this project. Do not add `.venv`, `.models`, `.tools`, `*.db`, `.env`, or `.env.local`; these are ignored already.
3. Push the project source to that repository. Do not upload the existing SQLite database or any real resumes.

## 2. Create persistent storage

1. In Vercel, create a project from the repository. Before deploying, open **Storage / Marketplace**, choose **Neon Postgres**, and select its free plan.
2. Connect Neon to the Vercel project. Check the injected environment variable names. The Python backend requires `DATABASE_URL`; if Neon provides a different name, copy its **pooled** connection string into a Vercel environment variable named `DATABASE_URL`.
3. Apply `DATABASE_URL` to Production and Preview as appropriate. Use separate databases for Preview and Production before inviting users.

The backend creates its tables on first start. Existing local SQLite accounts and resumes are not copied automatically. Do not publish the local database; it can contain private resumes and password hashes.

## 3. Create Gemini API key

1. Open [Google AI Studio API keys](https://aistudio.google.com/api-keys), sign in, and create a key for a project with free API access.
2. In Vercel project **Settings → Environment Variables**, add `GEMINI_API_KEY` as a secret. Set `GEMINI_MODEL` only if you want to change the default model.
3. Keep the key out of Git and chat. Free-tier eligibility and quotas depend on the Google project. The app sends confirmed skills, relevant resume project/experience/education excerpts with email and phone redacted, job descriptions and retrieved resources to Gemini.

## 4. Deploy and verify

1. Import the repository into Vercel with the **root directory set to the repository root**. Vercel reads the FastAPI entrypoint and frontend build step from `pyproject.toml`.
2. Deploy. Open `/api/health` on the deployment URL; it should report `status: ok`. Then open `/` and check the landing page.
3. Register a test account, save a synthetic resume, run recommendations, build a roadmap and ask the assistant. Check that the saved resume remains after a new deployment.

If the Python function exceeds Vercel's bundle limit, remove optional native ML packages from the main dependencies and keep API embeddings plus the TF-IDF fallback. Do not put model weights in the deployment.

When available, signed-in recommendations use current India internship listings from the [Youth4work public API](https://blogs.youth4work.com/knowledgebase/free-jobs-api-india/). The sample catalog is the labeled fallback. Check the source page before applying because listings can expire.
