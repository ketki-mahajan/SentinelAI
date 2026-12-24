
import pandas as pd
from sklearn.ensemble import IsolationForest


class LogAnomalyDetector:

    def __init__(self):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=0.25,
            random_state=42
        )

    def detect_anomalies(self, logs):

        if len(logs) < 5:
            return {
                "message": "At least 5 logs are required.",
                "total_logs": 0,
                "raw_predictions": [],
                "anomalies": []
            }

        df = pd.DataFrame(logs)

        valid_levels = ["INFO", "WARNING", "ERROR", "CRITICAL"]

        df["level"] = df["level"].fillna("").astype(str).str.upper()
        df["message"] = df["message"].fillna("").astype(str)
        df["service_name"] = (
            df["service_name"].fillna("unknown").astype(str)
        )

        df = df[
            df["level"].isin(valid_levels)
            & df["message"].str.strip().ne("")
        ].copy()

        if len(df) < 5:
            return {
                "message": "At least 5 valid logs are required.",
                "total_logs": len(df),
                "raw_predictions": [],
                "anomalies": []
            }

        df["level_score"] = df["level"].map({
            "INFO": 1,
            "WARNING": 2,
            "ERROR": 3,
            "CRITICAL": 4
        })

        messages = df["message"].str.lower()

        df["message_length"] = messages.str.len()
        df["word_count"] = messages.str.split().str.len()

        df["error_keywords"] = messages.apply(
            lambda msg: sum(
                word in msg for word in [
                    "error", "failed", "failure",
                    "exception", "timeout", "unavailable"
                ]
            )
        )

        df["critical_keywords"] = messages.apply(
            lambda msg: sum(
                word in msg for word in [
                    "critical", "crashed", "exhausted",
                    "unavailable", "connection refused"
                ]
            )
        )

        df["digit_count"] = messages.apply(
            lambda msg: sum(char.isdigit() for char in msg)
        )

        service_counts = df["service_name"].value_counts()
        df["service_frequency"] = df["service_name"].map(service_counts)

        timestamps = pd.to_datetime(
            df["timestamp"],
            errors="coerce",
            utc=True
        )

        df["hour"] = timestamps.dt.hour.fillna(0)

        features = df[[
            "level_score",
            "message_length",
            "word_count",
            "error_keywords",
            "critical_keywords",
            "digit_count",
            "service_frequency",
            "hour"
        ]]

        predictions = self.model.fit_predict(features)

        df["raw_is_anomaly"] = predictions == -1
        df["is_anomaly"] = predictions == -1

        raw_predictions = df["raw_is_anomaly"].astype(int).tolist()

        anomalies = df[
            df["is_anomaly"]
            & df["level"].isin(["ERROR", "CRITICAL"])
        ].copy()

        anomalies = anomalies.astype(object).where(
            pd.notna(anomalies), None
        )

        return {
            "total_logs": len(df),
            "raw_predictions": raw_predictions,
            "raw_anomaly_count": int(sum(raw_predictions)),
            "anomaly_count": len(anomalies),
            "anomalies": anomalies.to_dict(orient="records")
        }
