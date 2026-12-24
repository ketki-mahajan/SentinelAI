
import json
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.models.incident import Incident
from backend.app.models.log import ApplicationLog
from backend.app.models.incident_history import IncidentHistory

from ai_engine.classification.classifier import IncidentClassifier
from ai_engine.priority.scorer import IncidentPriorityScorer
from ai_engine.correlation.correlator import IncidentCorrelationEngine
from ai_engine.recommendations.engine import IncidentRecommendationEngine
from ai_engine.agents.incident_agent import IncidentOrchestrationAgent


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/incidents",
    tags=["Incident Management"]
)

classifier = IncidentClassifier()
priority_scorer = IncidentPriorityScorer()
correlation_engine = IncidentCorrelationEngine()
recommendation_engine = IncidentRecommendationEngine()
orchestration_agent = IncidentOrchestrationAgent()

VALID_SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
VALID_STATUSES = ["open", "investigating", "resolved"]

STOP_WORDS = {
    "the", "and", "for", "with", "from", "this", "that",
    "was", "were", "has", "have", "had", "are", "is",
    "in", "on", "at", "to", "of", "a", "an", "by",
    "incident", "failure", "error", "issue", "system"
}


class IncidentCreate(BaseModel):
    title: str
    description: str = ""
    severity: str = "MEDIUM"
    service_name: str = "general-service"
    anomaly_score: float = 0.0


class IncidentUpdate(BaseModel):
    severity: str | None = None
    status: str | None = None
    root_cause: str | None = None
    recommendation: str | None = None


def record_history(db, incident_id, field_name, old_value, new_value):
    if str(old_value) == str(new_value):
        return False

    history = IncidentHistory(
        incident_id=incident_id,
        field_name=field_name,
        old_value=str(old_value) if old_value is not None else None,
        new_value=str(new_value) if new_value is not None else None,
        changed_by="system"
    )

    db.add(history)
    return True


def get_incident_keywords(incident):
    text = " ".join([
        str(getattr(incident, "title", "") or ""),
        str(getattr(incident, "description", "") or ""),
        str(getattr(incident, "service_name", "") or ""),
        str(getattr(incident, "category", "") or "")
    ]).lower()

    words = {
        word.strip(".,:;!?()[]{}\"'")
        for word in text.split()
    }

    return {
        word for word in words
        if len(word) >= 3 and word not in STOP_WORDS
    }


def get_relevant_logs(db, incident, limit=50):
    """
    Select recent logs that match the incident's service or keywords.
    Exclude empty and obvious placeholder messages.
    """

    incident_service = (
        getattr(incident, "service_name", "") or ""
    ).strip().lower()

    keywords = get_incident_keywords(incident)

    recent_logs = (
        db.query(ApplicationLog)
        .order_by(ApplicationLog.timestamp.desc())
        .limit(500)
        .all()
    )

    scored_logs = []

    for log in recent_logs:
        message = (log.message or "").strip()

        if not message or message.lower() in {
            "string", "null", "none", "test"
        }:
            continue

        service = (log.service_name or "").strip().lower()
        message_lower = message.lower()

        if any(term in message_lower for term in [
            "successfully", "login successful",
            "notification sent successfully"
        ]):
            if not any(keyword in message_lower for keyword in keywords):
                continue

        score = 0

        if incident_service and service == incident_service:
            score += 5

        for keyword in keywords:
            if keyword in message_lower:
                score += 2

        for keyword in keywords:
            if keyword in service:
                score += 1

        if score > 0:
            scored_logs.append((score, log))

    scored_logs.sort(
        key=lambda item: (
            item[0],
            item[1].timestamp
        ),
        reverse=True
    )

    return [log for _, log in scored_logs[:limit]]


@router.get("/")
def get_incidents(db: Session = Depends(get_db)):
    return (
        db.query(Incident)
        .order_by(Incident.created_at.desc())
        .all()
    )


@router.post("/")
def create_incident(
    data: IncidentCreate,
    db: Session = Depends(get_db)
):
    severity = data.severity.upper()

    if severity not in VALID_SEVERITIES:
        raise HTTPException(
            status_code=400,
            detail="Invalid severity"
        )

    classification = classifier.classify(
        data.title,
        data.description
    )

    category = classification["category"]

    priority_analysis = priority_scorer.calculate_priority(
        severity,
        category,
        classification["confidence"]
    )

    incident = Incident(
        title=data.title,
        description=data.description,
        severity=severity,
        category=category,
        priority=priority_analysis["priority"],
        priority_score=priority_analysis["priority_score"],
        status="open",
        service_name=data.service_name,
        anomaly_score=data.anomaly_score
    )

    try:
        db.add(incident)
        db.commit()
        db.refresh(incident)
        return incident

    except Exception:
        db.rollback()
        logger.exception("Failed to create incident")

        raise HTTPException(
            status_code=500,
            detail="Could not create incident"
        )


@router.get("/{incident_id}")
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    incident = db.query(Incident).filter(
        Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return incident


@router.patch("/{incident_id}")
def update_incident(
    incident_id: int,
    data: IncidentUpdate,
    db: Session = Depends(get_db)
):
    incident = db.query(Incident).filter(
        Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    updates = data.model_dump(exclude_unset=True)

    if "severity" in updates:
        if updates["severity"] is None:
            raise HTTPException(
                status_code=400,
                detail="Severity cannot be empty"
            )

        updates["severity"] = updates["severity"].upper()

        if updates["severity"] not in VALID_SEVERITIES:
            raise HTTPException(
                status_code=400,
                detail="Invalid severity"
            )

    if "status" in updates:
        if updates["status"] is None:
            raise HTTPException(
                status_code=400,
                detail="Status cannot be empty"
            )

        updates["status"] = updates["status"].strip().lower()

        if updates["status"] not in VALID_STATUSES:
            raise HTTPException(
                status_code=400,
                detail="Invalid status. Allowed values: open, investigating, resolved"
            )

    try:
        if (
            "severity" in updates
            and updates["severity"] != incident.severity
        ):
            classification = classifier.classify(
                incident.title or "",
                incident.description or ""
            )

            category = incident.category or classification["category"]

            priority_analysis = priority_scorer.calculate_priority(
                severity=updates["severity"],
                category=category,
                confidence=classification["confidence"]
            )

            updates["priority"] = priority_analysis["priority"]
            updates["priority_score"] = priority_analysis["priority_score"]

        if "status" in updates:
            new_status = updates["status"]

            if new_status == "resolved":
                if incident.status != "resolved" or incident.resolved_at is None:
                    updates["resolved_at"] = datetime.now(timezone.utc)

            elif incident.resolved_at is not None:
                updates["resolved_at"] = None

        for field, new_value in updates.items():
            old_value = getattr(incident, field)

            record_history(
                db,
                incident.id,
                field,
                old_value,
                new_value
            )

            setattr(incident, field, new_value)

        db.commit()
        db.refresh(incident)

        return incident

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to update incident %s",
            incident_id
        )

        raise HTTPException(
            status_code=500,
            detail="Could not update incident"
        )


@router.get("/{incident_id}/history")
def get_incident_history(
    incident_id: int,
    db: Session = Depends(get_db)
):
    incident = db.query(Incident).filter(
        Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    history = (
        db.query(IncidentHistory)
        .filter(IncidentHistory.incident_id == incident_id)
        .order_by(IncidentHistory.id.desc())
        .all()
    )

    return {
        "incident_id": incident_id,
        "total_changes": len(history),
        "history": history
    }


@router.post("/{incident_id}/analyze")
def analyze_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    incident = db.query(Incident).filter(
        Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    try:
        related_logs = get_relevant_logs(db, incident)

        all_incidents = (
            db.query(Incident)
            .filter(Incident.id != incident_id)
            .all()
        )

        result = orchestration_agent.process_incident(
            incident,
            related_logs,
            all_incidents
        )

        if result.get("workflow_status") != "completed":
            raise HTTPException(
                status_code=500,
                detail="Incident analysis could not be completed"
            )

        classification = result["classification"]
        priority_analysis = result["priority_analysis"]
        root_cause_analysis = result["root_cause_analysis"]
        recommendations = result["recommendations"]

        # Preserve existing manually entered root cause.
        # Use AI root cause only when the field is empty.
        if not incident.root_cause:
            new_root_cause = root_cause_analysis.get("root_cause", "")

            if new_root_cause:
                changes = {"root_cause": new_root_cause}
            else:
                changes = {}
        else:
            changes = {}

        # Always store recommendations as valid JSON.
        # Preserve an existing recommendation.
        if not incident.recommendation:
            changes["recommendation"] = json.dumps(
                recommendations,
                ensure_ascii=False
            )

        changes.update({
            "category": classification["category"],
            "priority": priority_analysis["priority"],
            "priority_score": priority_analysis["priority_score"]
        })

        audit_records_created = 0

        for field, new_value in changes.items():
            old_value = getattr(incident, field, None)

            if record_history(
                db,
                incident.id,
                field,
                old_value,
                new_value
            ):
                audit_records_created += 1

            setattr(incident, field, new_value)

        db.commit()
        db.refresh(incident)

        result["logs_considered"] = len(related_logs)
        result["audit_records_created"] = audit_records_created

        return result

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        logger.exception(
            "Incident analysis failed for incident %s",
            incident_id
        )

        raise HTTPException(
            status_code=500,
            detail="Incident analysis failed. Check application logs for details."
        )


@router.post("/{incident_id}/correlate")
def correlate_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    incident = db.query(Incident).filter(
        Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    all_incidents = db.query(Incident).filter(
        Incident.id != incident_id
    ).all()

    return correlation_engine.find_related_incidents(
        incident,
        all_incidents
    )


@router.post("/{incident_id}/recommend")
def recommend_for_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    incident = db.query(Incident).filter(
        Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    recommendations = recommendation_engine.generate_recommendations(
        category=incident.category or "GENERAL",
        severity=incident.severity,
        priority=incident.priority or "P3",
        root_cause=incident.root_cause or ""
    )

    return {
        "incident_id": incident.id,
        "recommendations": recommendations
    }


@router.get("/analytics/summary")
def get_incident_summary(db: Session = Depends(get_db)):
    incidents = db.query(Incident).all()

    total = len(incidents)

    status_counts = {
        status: sum(1 for item in incidents if item.status == status)
        for status in VALID_STATUSES
    }

    severity_counts = {
        severity: sum(
            1 for item in incidents if item.severity == severity
        )
        for severity in VALID_SEVERITIES
    }

    return {
        "total_incidents": total,
        "status_counts": status_counts,
        "severity_counts": severity_counts
    }
