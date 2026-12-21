"""Run a local server and check the built page, assets and matching API."""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request

BASE = "http://127.0.0.1:8766"
database_dir = tempfile.TemporaryDirectory()
environment = {**os.environ, "CAREER_MATCH_DB": os.path.join(database_dir.name, "smoke.db")}
server = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.api:app", "--host", "127.0.0.1", "--port", "8766"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=environment)
try:
    for _ in range(100):
        try:
            page = urllib.request.urlopen(BASE + "/", timeout=1).read().decode()
            break
        except OSError:
            time.sleep(.2)
    else:
        raise RuntimeError("Server did not become ready")
    assert "<div id=\"root\"></div>" in page
    asset = re.search(r"/assets/[^\"]+\.js", page).group()
    assert urllib.request.urlopen(BASE + asset, timeout=5).status == 200
    def post(path, payload, token=None):
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = "Bearer " + token
        request = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(), headers=headers)
        return json.load(urllib.request.urlopen(request, timeout=30))
    public = json.load(urllib.request.urlopen(BASE + "/api/public/landing", timeout=5))
    assert len(public["opportunities"]) >= 4
    post("/api/auth/register", {"email": "smoke@example.com", "password": "long-test-password"})
    token = post("/api/auth/login", {"email": "smoke@example.com", "password": "long-test-password"})["token"]
    result = post("/api/analyze", {"resume_text": "Python SQL Pandas"}, token)
    assert result["matches"][0]["job"]["id"] == "J001"
    plan = post("/api/roadmap", {"resume_text": "Python SQL", "job_id": "J003", "hours_per_week": 5}, token)
    assert {step["skill"] for step in plan["weeks"]} >= {"JavaScript", "React", "HTML", "CSS"}
    comparison = post("/api/compare", {"resume_text": "Python SQL", "job_description": "Python SQL internship"}, token)
    assert comparison["match"]["required_coverage"] == 100
    saved = post("/api/resumes", {"filename": "resume.txt", "resume_text": "Python SQL Pandas"}, token)
    uploaded_request = urllib.request.Request(BASE + "/api/resume/extract?filename=upload.txt", data=b"Python SQL projects", headers={"Authorization": "Bearer " + token, "Content-Type": "text/plain"})
    uploaded = json.load(urllib.request.urlopen(uploaded_request, timeout=5))
    assert uploaded["profile"]["skills"] == ["Python", "SQL"]
    request = urllib.request.Request(BASE + "/api/resumes", headers={"Authorization": "Bearer " + token})
    records = json.load(urllib.request.urlopen(request, timeout=5))
    assert len(records) == 2 and records[1]["id"] == saved["id"]
    print("React landing, assets, registration, matching, roadmap, comparison, and resume storage: OK")
finally:
    server.terminate()
    server.wait(timeout=5)
    database_dir.cleanup()
