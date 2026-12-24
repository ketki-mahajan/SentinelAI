
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.models.log import ApplicationLog
from backend.app.models.incident import Incident

from ai_engine.anomaly_detection.detector import LogAnomalyDetector
from ai_engine.classification.classifier import IncidentClassifier
from ai_engine.priority.scorer import IncidentPriorityScorer


router = APIRouter(
    prefix="/ai",
    tags=["AI Anomaly Detection"]
)

detector = LogAnomalyDetector()
classifier = IncidentClassifier()
priority_scorer = IncidentPriorityScorer()


@router.post("/detect-anomalies")
def detect_anomalies(db: Session = Depends(get_db)):

    logs = db.query(ApplicationLog).all()

    log_data = [
        {
            "level": log.level,
            "message": log.message,
            "service_name": log.service_name,
            "timestamp": log.timestamp
        }
        for log in logs
    ]

    return detector.detect_anomalies(log_data)


@router.post("/process-logs")
def process_logs(db: Session = Depends(get_db)):

    logs = db.query(ApplicationLog).all()

    log_data = [
        {
            "level": log.level,
            "message": log.message,
            "service_name": log.service_name,
            "timestamp": log.timestamp
        }
        for log in logs
    ]

    anomaly_result = detector.detect_anomalies(log_data)

    anomaly_keys = {
        (
            anomaly["service_name"],
            anomaly["message"]
        )
        for anomaly in anomaly_result.get("anomalies", [])
    }

    created_incidents = []

    for log in logs:

        level = (log.level or "").upper()

        if level not in ["ERROR", "CRITICAL"]:
            continue

        log_key = (
            log.service_name,
            log.message
        )

        if log_key not in anomaly_keys:
            continue

        existing_incident = db.query(Incident).filter(
            Incident.service_name == log.service_name,
            Incident.description == log.message,
            Incident.status.in_(["open", "investigating"])
        ).first()

        if existing_incident:
            continue

        severity = "CRITICAL" if level == "CRITICAL" else "HIGH"

        title = f"{level} detected in {log.service_name}"

        classification = classifier.classify(
            title,
            log.message or ""
        )

        category = classification["category"]
        confidence = classification["confidence"]

        priority_result = priority_scorer.calculate_priority(
            severity=severity,
            category=category,
            confidence=confidence
        )

        incident = Incident(
            title=title,
            description=log.message,
            severity=severity,
            category=category,
            priority=priority_result["priority"],
            priority_score=priority_result["priority_score"],
            service_name=log.service_name,
            status="open"
        )

        db.add(incident)

        created_incidents.append({
            "incident": incident,
            "confidence": confidence
        })

    db.commit()

    response_incidents = []

    for item in created_incidents:

        incident = item["incident"]
        db.refresh(incident)

        response_incidents.append({
            "id": incident.id,
            "title": incident.title,
            "severity": incident.severity,
            "category": incident.category,
            "priority": incident.priority,
            "priority_score": incident.priority_score,
            "classification_confidence": item["confidence"],
            "service_name": incident.service_name,
            "status": incident.status
        })

    return {
        "message": "Anomaly-based log processing completed",
        "logs_processed": len(logs),
        "anomalies_detected": len(anomaly_keys),
        "incidents_created": len(response_incidents),
        "incidents": response_incidents
    }
