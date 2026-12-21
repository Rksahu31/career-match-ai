"""Smoke evaluation on synthetic annotations; not a real quality estimate."""
import json
from pathlib import Path
from statistics import mean

from backend.core import recommend
from backend.evaluation import extraction_f1, ndcg_at_k, pairwise_accuracy, precision_at_k


def main():
    path = Path(__file__).resolve().parent.parent / "data/synthetic_resumes.json"
    cases = json.loads(path.read_text(encoding="utf-8"))
    metrics = {"precision_at_5": [], "ndcg_at_5": [], "pairwise_accuracy": [], "skill_f1": []}
    for case in cases:
        result = recommend(case["text"], top_k=5, retrieval_mode="lexical")
        ranked = [item["job"]["id"] for item in result["matches"]]
        metrics["precision_at_5"].append(precision_at_k(ranked, {k for k,v in case["relevance"].items() if v>=2}, 5))
        metrics["ndcg_at_5"].append(ndcg_at_k(ranked, case["relevance"], 5))
        metrics["pairwise_accuracy"].append(pairwise_accuracy(ranked, case["relevance"]))
        metrics["skill_f1"].append(extraction_f1(result["profile"]["detected_skills"], case["skills"]))
    print(json.dumps({"sample_count": len(cases), "metrics": {key: round(mean(values), 3) for key,values in metrics.items()},
                      "warning": "Synthetic smoke data; these values do not estimate real-world quality."}, indent=2))


if __name__ == "__main__": main()
