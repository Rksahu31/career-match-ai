"""Train and evaluate a TF-IDF job classifier on labeled CSV rows."""
import argparse
import csv
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("labeled_csv", type=Path, help="CSV with title, description, category")
    parser.add_argument("model_output", type=Path)
    args = parser.parse_args()
    from joblib import dump
    from sklearn.metrics import accuracy_score, f1_score
    from sklearn.model_selection import train_test_split
    from backend.advanced import train_job_classifier
    with args.labeled_csv.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    texts = [row["title"] + " " + row["description"] for row in rows]
    labels = [row["category"] for row in rows]
    if len(rows) < 20 or min(labels.count(label) for label in set(labels)) < 4:
        raise SystemExit("Need at least 20 labeled jobs and four examples per category")
    train_x, test_x, train_y, test_y = train_test_split(texts, labels, test_size=.2, random_state=42, stratify=labels)
    model = train_job_classifier(train_x, train_y)
    predicted = model.predict(test_x)
    report = {"train_count": len(train_x), "test_count": len(test_x),
              "accuracy": round(float(accuracy_score(test_y, predicted)), 4),
              "macro_f1": round(float(f1_score(test_y, predicted, average="macro")), 4)}
    args.model_output.parent.mkdir(parents=True, exist_ok=True)
    dump(model, args.model_output)
    args.model_output.with_suffix(".metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__": main()
