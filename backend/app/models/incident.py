
from sqlalchemy import Column, Integer, String, Text, DateTime, Float
from sqlalchemy.sql import func
from backend.app.models.base import Base


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    severity = Column(String(30), nullable=False, index=True)
    category = Column(String(50), nullable=True, index=True)

    priority = Column(String(10), nullable=True, index=True)
    priority_score = Column(Integer, nullable=True)

    status = Column(String(30), default="open", index=True)
    service_name = Column(String(100), nullable=False)

    anomaly_score = Column(Float, nullable=True)
    root_cause = Column(Text, nullable=True)
    recommendation = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)
