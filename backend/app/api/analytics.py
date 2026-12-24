
from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.models.incident import Incident


router = APIRouter(
    prefix="/analytics",
    tags=["Incident Analytics"]
)


@router.get("/summary")
def get_incident_summary(db: Session = Depends(get_db)):

    incidents = db.query(Incident).all()

    total_incidents = len(incidents)

    status_counts = Counter()
    severity_counts = Counter()
    priority_counts = Counter()
    category_counts = Counter()
    service_counts = Counter()

    resolution_times = []

    for incident in incidents:

        status = (incident.status or "unknown").lower()
        severity = (incident.severity or "unknown").upper()
        priority = (incident.priority or "unassigned").upper()
        category = (incident.category or "uncategorized").upper()
        service = (incident.service_name or "unknown").strip().upper()

        status_counts[status] += 1
        severity_counts[severity] += 1
        priority_counts[priority] += 1
        category_counts[category] += 1
        service_counts[service] += 1

        if status == "resolved":
            if incident.created_at and incident.resolved_at:

                created_at = incident.created_at
                resolved_at = incident.resolved_at

                # Handle timezone differences safely.
                if created_at.tzinfo is None and resolved_at.tzinfo is not None:
                    created_at = created_at.replace(
                        tzinfo=resolved_at.tzinfo
                    )

                elif resolved_at.tzinfo is None and created_at.tzinfo is not None:
                    resolved_at = resolved_at.replace(
                        tzinfo=created_at.tzinfo
                    )

                duration = (
                    resolved_at - created_at
                ).total_seconds() / 3600

                if duration >= 0:
                    resolution_times.append(duration)

    average_resolution_hours = (
        round(sum(resolution_times) / len(resolution_times), 2)
        if resolution_times
        else None
    )

    return {
        "total_incidents": total_incidents,

        "status_summary": {
            "open": status_counts.get("open", 0),
            "investigating": status_counts.get("investigating", 0),
            "resolved": status_counts.get("resolved", 0)
        },

        "severity_summary": dict(severity_counts),

        "priority_summary": dict(priority_counts),

        "category_summary": dict(category_counts),

        "service_summary": dict(service_counts),

        "average_resolution_time_hours": average_resolution_hours,

        "resolved_incidents_with_timing": len(resolution_times)
    }
