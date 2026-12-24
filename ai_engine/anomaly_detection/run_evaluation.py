
import csv
import json
from pathlib import Path

from sklearn.ensemble import IsolationForest

from ai_engine.anomaly_detection.detector import LogAnomalyDetector
from ai_engine.anomaly_detection.evaluation import AnomalyDetectionEvaluator


dataset_path = Path(__file__).with_name("evaluation_dataset.csv")

output_path = (
    Path(__file__).resolve().parents[2]
    / "frontend"
    / "public"
    / "evaluation_results.json"
)

logs = []
actual_labels = []

with dataset_path.open(
    "r", encoding="utf-8-sig", newline=""
) as file:

    non_empty_lines = (line for line in file if line.strip())
    reader = csv.DictReader(non_empty_lines)

    required_columns = {
        "level", "service_name", "message",
        "timestamp", "is_anomaly"
    }

    if not required_columns.issubset(set(reader.fieldnames or [])):
        raise ValueError(f"Invalid CSV headers: {reader.fieldnames}")

    for row in reader:
        actual_labels.append(int(row["is_anomaly"]))

        logs.append({
            "level": row["level"],
            "service_name": row["service_name"],
            "message": row["message"],
            "timestamp": row["timestamp"]
        })

if not logs:
    raise ValueError("Evaluation dataset is empty.")

contamination_values = [0.05, 0.1, 0.15, 0.2, 0.25]

comparison_results = []

print("\nSENTINELAI CONTAMINATION COMPARISON")
print("=" * 65)

for contamination in contamination_values:

    detector = LogAnomalyDetector()

    detector.model = IsolationForest(
        n_estimators=100,
        contamination=contamination,
        random_state=42
    )

    detector_results = detector.detect_anomalies(logs)
    predicted_labels = detector_results["raw_predictions"]

    results = AnomalyDetectionEvaluator.evaluate(
        actual_labels,
        predicted_labels
    )

    comparison_results.append({
        "contamination": contamination,
        "precision": results["precision"],
        "recall": results["recall"],
        "f1_score": results["f1_score"],
        "false_positive_rate": results["false_positive_rate"],
        "raw_anomalies": detector_results["raw_anomaly_count"]
    })

best_result = max(
    comparison_results,
    key=lambda result: result["f1_score"]
)

output_data = {
    "total_samples": len(actual_labels),
    "best_result": best_result,
    "comparison": comparison_results
}

output_path.parent.mkdir(parents=True, exist_ok=True)

with output_path.open("w", encoding="utf-8") as file:
    json.dump(output_data, file, indent=4)

print(
    f"{'Contamination':<16}"
    f"{'Precision':<12}"
    f"{'Recall':<12}"
    f"{'F1 Score':<12}"
    f"{'FPR':<10}"
    f"{'Anomalies':<10}"
)

print("-" * 65)

for result in comparison_results:
    print(
        f"{result['contamination']:<16}"
        f"{result['precision']:<12}"
        f"{result['recall']:<12}"
        f"{result['f1_score']:<12}"
        f"{result['false_positive_rate']:<10}"
        f"{result['raw_anomalies']:<10}"
    )

print("\nBEST RESULT BASED ON F1 SCORE")
print("-" * 35)
print("Contamination:", best_result["contamination"])
print("Precision:", best_result["precision"])
print("Recall:", best_result["recall"])
print("F1 Score:", best_result["f1_score"])
print("False Positive Rate:", best_result["false_positive_rate"])

print("\nJSON results saved to:", output_path)
print("Evaluation uses a small synthetic dataset.")
