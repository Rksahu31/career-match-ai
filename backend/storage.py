"""Local durable store for accounts and dashboard state."""
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(os.getenv("CAREER_MATCH_DB", Path(__file__).resolve().parent.parent / "career_match.db"))
DATABASE_URL = os.getenv("DATABASE_URL")
if os.getenv("VERCEL") and not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is required on Vercel so accounts and resumes persist")


class PostgresConnection:
    def __init__(self, db):
        self.db = db

    def execute(self, sql, params=()):
        if sql.startswith("INSERT OR IGNORE INTO saved_jobs"):
            sql = "INSERT INTO saved_jobs VALUES (?,?) ON CONFLICT DO NOTHING"
        if sql.startswith("INSERT INTO users(") or sql.startswith("INSERT INTO resumes("):
            sql += " RETURNING id"
        return self.db.execute(sql.replace("?", "%s"), params)

    def executescript(self, script):
        for statement in script.split(";"):
            if statement.strip():
                self.db.execute(statement)


POSTGRES_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS profiles (user_id BIGINT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, preferred_category TEXT, location TEXT, study_hours INTEGER DEFAULT 5, resume_text TEXT DEFAULT '', confirmed_skills TEXT DEFAULT '[]');
CREATE TABLE IF NOT EXISTS resumes (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE, filename TEXT NOT NULL, text TEXT NOT NULL, profile_json TEXT NOT NULL, created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS saved_jobs (user_id BIGINT REFERENCES users(id) ON DELETE CASCADE, job_id TEXT NOT NULL, PRIMARY KEY(user_id,job_id));
CREATE TABLE IF NOT EXISTS learning_progress (user_id BIGINT REFERENCES users(id) ON DELETE CASCADE, skill TEXT NOT NULL, completed INTEGER DEFAULT 0, PRIMARY KEY(user_id,skill));
CREATE TABLE IF NOT EXISTS recommendation_history (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, user_id BIGINT REFERENCES users(id) ON DELETE CASCADE, created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP, results TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS feedback (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, user_id BIGINT REFERENCES users(id) ON DELETE CASCADE, job_id TEXT NOT NULL, rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5), note TEXT DEFAULT '', created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP);
"""


@contextmanager
def connection():
    if DATABASE_URL:
        import psycopg
        from psycopg.rows import dict_row
        with psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=10) as db:
            yield PostgresConnection(db)
        return
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    try:
        yield db
        db.commit()
    finally:
        db.close()


def initialize():
    with connection() as db:
        if DATABASE_URL:
            db.executescript(POSTGRES_SCHEMA)
            return
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS profiles (user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, preferred_category TEXT, location TEXT, study_hours INTEGER DEFAULT 5, resume_text TEXT DEFAULT '', confirmed_skills TEXT DEFAULT '[]');
        CREATE TABLE IF NOT EXISTS resumes (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, filename TEXT NOT NULL, text TEXT NOT NULL, profile_json TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS saved_jobs (user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, job_id TEXT NOT NULL, PRIMARY KEY(user_id,job_id));
        CREATE TABLE IF NOT EXISTS learning_progress (user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, skill TEXT NOT NULL, completed INTEGER DEFAULT 0, PRIMARY KEY(user_id,skill));
        CREATE TABLE IF NOT EXISTS recommendation_history (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, created_at TEXT DEFAULT CURRENT_TIMESTAMP, results TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, job_id TEXT NOT NULL, rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5), note TEXT DEFAULT '', created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """)


def _hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + ":" + digest.hex()


def register(email, password):
    if len(password) < 12:
        raise ValueError("Password must be at least 12 characters")
    email = email.strip().casefold()
    if "@" not in email or "." not in email.split("@")[-1]:
        raise ValueError("Enter a valid email address")
    with connection() as db:
        try:
            cursor = db.execute("INSERT INTO users(email,password_hash) VALUES (?,?)", (email, _hash_password(password)))
        except Exception as exc:
            if isinstance(exc, sqlite3.IntegrityError) or (DATABASE_URL and getattr(exc, "sqlstate", None) == "23505"):
                raise ValueError("Email is already registered") from exc
            raise
        user_id = cursor.fetchone()["id"] if DATABASE_URL else cursor.lastrowid
        db.execute("INSERT INTO profiles(user_id) VALUES (?)", (user_id,))
        return user_id


def login(email, password):
    with connection() as db:
        row = db.execute("SELECT id,password_hash FROM users WHERE email=?", (email.strip().casefold(),)).fetchone()
        if row:
            salt, digest = row["password_hash"].split(":")
            candidate = _hash_password(password, bytes.fromhex(salt)).split(":")[1]
            if hmac.compare_digest(candidate, digest):
                token = secrets.token_urlsafe(32)
                db.execute("INSERT INTO sessions VALUES (?,?)", (hashlib.sha256(token.encode()).hexdigest(), row["id"]))
                return token
    raise ValueError("Invalid credentials")


def user_for_token(token):
    with connection() as db:
        row = db.execute("SELECT user_id FROM sessions WHERE token_hash=?", (hashlib.sha256(token.encode()).hexdigest(),)).fetchone()
        return row["user_id"] if row else None


def logout(token):
    with connection() as db:
        db.execute("DELETE FROM sessions WHERE token_hash=?", (hashlib.sha256(token.encode()).hexdigest(),))


def profile(user_id):
    with connection() as db:
        row = db.execute("SELECT preferred_category,location,study_hours,resume_text,confirmed_skills FROM profiles WHERE user_id=?", (user_id,)).fetchone()
        result = dict(row)
        result["confirmed_skills"] = json.loads(result["confirmed_skills"])
        return result


def update_profile(user_id, **values):
    allowed = {"preferred_category", "location", "study_hours", "resume_text", "confirmed_skills"}
    with connection() as db:
        for key, value in values.items():
            if key not in allowed:
                raise ValueError("Unsupported profile field")
            db.execute(f"UPDATE profiles SET {key}=? WHERE user_id=?", (json.dumps(value) if key == "confirmed_skills" else value, user_id))
    return profile(user_id)


def save_resume(user_id, filename, text, extracted_profile):
    with connection() as db:
        cursor = db.execute("INSERT INTO resumes(user_id,filename,text,profile_json) VALUES (?,?,?,?)",
                            (user_id, filename, text, json.dumps(extracted_profile)))
        db.execute("UPDATE profiles SET resume_text=?, confirmed_skills=? WHERE user_id=?",
                   (text, json.dumps(extracted_profile["skills"]), user_id))
        return cursor.fetchone()["id"] if DATABASE_URL else cursor.lastrowid


def resumes(user_id):
    with connection() as db:
        return [{"id": row["id"], "filename": row["filename"], "created_at": row["created_at"],
                 "profile": json.loads(row["profile_json"])}
                for row in db.execute("SELECT id,filename,created_at,profile_json FROM resumes WHERE user_id=? ORDER BY id DESC", (user_id,))]


def get_resume(user_id, resume_id):
    with connection() as db:
        row = db.execute("SELECT id,filename,text,profile_json,created_at FROM resumes WHERE user_id=? AND id=?", (user_id, resume_id)).fetchone()
        return {**dict(row), "profile": json.loads(row["profile_json"])} if row else None


def delete_resume(user_id, resume_id):
    with connection() as db:
        cursor = db.execute("DELETE FROM resumes WHERE user_id=? AND id=?", (user_id, resume_id))
        return cursor.rowcount > 0


def save_job(user_id, job_id):
    with connection() as db:
        db.execute("INSERT OR IGNORE INTO saved_jobs VALUES (?,?)", (user_id, job_id))


def unsave_job(user_id, job_id):
    with connection() as db:
        db.execute("DELETE FROM saved_jobs WHERE user_id=? AND job_id=?", (user_id, job_id))


def saved_jobs(user_id):
    with connection() as db:
        return [row["job_id"] for row in db.execute("SELECT job_id FROM saved_jobs WHERE user_id=? ORDER BY job_id", (user_id,))]


def set_progress(user_id, skill, completed):
    with connection() as db:
        db.execute("INSERT INTO learning_progress VALUES (?,?,?) ON CONFLICT(user_id,skill) DO UPDATE SET completed=excluded.completed", (user_id, skill, int(completed)))


def progress(user_id):
    with connection() as db:
        return {row["skill"]: bool(row["completed"]) for row in db.execute("SELECT skill,completed FROM learning_progress WHERE user_id=?", (user_id,))}


def record_recommendations(user_id, result):
    # Only job IDs and scores are retained; raw resume text and contact details are excluded.
    summary = [{"job_id": item["job"]["id"], "score": item["score"]} for item in result["matches"]]
    with connection() as db:
        db.execute("INSERT INTO recommendation_history(user_id,results) VALUES (?,?)", (user_id, json.dumps(summary)))


def history(user_id):
    with connection() as db:
        return [{"id": row["id"], "created_at": row["created_at"], "results": json.loads(row["results"])} for row in db.execute("SELECT id,created_at,results FROM recommendation_history WHERE user_id=? ORDER BY id DESC LIMIT 20", (user_id,))]


def add_feedback(user_id, job_id, rating, note=""):
    with connection() as db:
        db.execute("INSERT INTO feedback(user_id,job_id,rating,note) VALUES (?,?,?,?)", (user_id, job_id, rating, note))


def delete_account(user_id):
    with connection() as db:
        db.execute("DELETE FROM users WHERE id=?", (user_id,))
