
from sklearn.metrics import (
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    classification_report
)


class AnomalyDetectionEvaluator:

    @staticmethod
    def evaluate(actual_labels, predicted_labels):
        if len(actual_labels) != len(predicted_labels):
            raise ValueError(
                "Actual and predicted labels must have equal lengths."
            )

        if not actual_labels:
            raise ValueError("Evaluation data cannot be empty.")

        for label in actual_labels + predicted_labels:
            if label not in (0, 1):
                raise ValueError("Labels must be 0 (normal) or 1 (anomaly).")

        matrix = confusion_matrix(
            actual_labels,
            predicted_labels,
            labels=[0, 1]
        )

        tn, fp, fn, tp = matrix.ravel()

        false_positive_rate = (
            fp / (fp + tn)
            if (fp + tn) > 0
            else 0.0
        )

        return {
            "total_samples": len(actual_labels),
            "true_negatives": int(tn),
            "false_positives": int(fp),
            "false_negatives": int(fn),
            "true_positives": int(tp),
            "precision": round(
                precision_score(
                    actual_labels,
                    predicted_labels,
                    zero_division=0
                ), 4
            ),
            "recall": round(
                recall_score(
                    actual_labels,
                    predicted_labels,
                    zero_division=0
                ), 4
            ),
            "f1_score": round(
                f1_score(
                    actual_labels,
                    predicted_labels,
                    zero_division=0
                ), 4
            ),
            "false_positive_rate": round(
                false_positive_rate, 4
            ),
            "classification_report": classification_report(
                actual_labels,
                predicted_labels,
                labels=[0, 1],
                target_names=["Normal", "Anomaly"],
                zero_division=0,
                output_dict=True
            )
        }
