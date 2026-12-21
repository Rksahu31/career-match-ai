"""Validate and normalize a licensed job CSV into the app's JSON catalog."""
import argparse
import json
from pathlib import Path

from backend.core import normalize_skill


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    jobs = []
    try:
        import pandas as pd
        rows = pd.read_csv(args.source, dtype=str).fillna("").to_dict(orient="records")
    except ImportError:
        import csv
        with args.source.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
    for line_number, row in enumerate(rows, 2):
            required = ["id", "title", "company", "description"]
            if any(not row.get(key, "").strip() for key in required):
                raise SystemExit(f"Row {line_number}: id, title, company and description are required")
            def skills(field):
                return list(dict.fromkeys(normalize_skill(value) for value in row.get(field, "").split("|") if value.strip()))
            jobs.append({"id": row["id"].strip(), "title": row["title"].strip(),
                         "company": row["company"].strip(), "description": row["description"].strip(),
                         "category": row.get("category", "").strip(), "location": row.get("location", "India").strip(),
                         "type": row.get("type", "Internship").strip(), "required_skills": skills("required_skills"),
                         "preferred_skills": skills("preferred_skills"),
                         "experience_months": int(row["experience_months"]) if row.get("experience_months") else None,
                         "education": row.get("education", "").strip(), "apply_url": row.get("apply_url") or None})
    if len({job["id"] for job in jobs}) != len(jobs):
        raise SystemExit("Job IDs must be unique")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(jobs, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Imported {len(jobs)} jobs to {args.output}")


if __name__ == "__main__": main()
