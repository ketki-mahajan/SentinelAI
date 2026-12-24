
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func

from backend.app.models.base import Base


class IncidentHistory(Base):

    __tablename__ = "incident_history"

    id = Column(Integer, primary_key=True, index=True)

    incident_id = Column(
        Integer,
        ForeignKey("incidents.id"),
        nullable=False,
        index=True
    )

    field_name = Column(String(100), nullable=False)

    old_value = Column(Text, nullable=True)

    new_value = Column(Text, nullable=True)

    changed_by = Column(
        String(100),
        nullable=True,
        default="system"
    )

    changed_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
