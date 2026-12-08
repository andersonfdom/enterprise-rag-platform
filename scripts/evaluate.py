"""Evaluate keyword vs hybrid TF-IDF retrieval and save metrics."""

from pathlib import Path
import json
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from enterprise_rag_platform.evaluation import evaluate_all
from enterprise_rag_platform.retrieval import RunbookRetriever

if __name__ == "__main__":
    retriever = RunbookRetriever.from_directory(PROJECT_ROOT / "data" / "runbooks")
    metrics = evaluate_all(retriever)
    output = PROJECT_ROOT / "artifacts" / "metrics.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    summary = {
        method: {key: value for key, value in result.items() if key != "details"}
        for method, result in metrics.items()
    }
    print(json.dumps(summary, indent=2))
