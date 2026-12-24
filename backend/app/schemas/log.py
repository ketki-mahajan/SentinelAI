from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LogCreate(BaseModel):
    level: str
    service_name: str
    message: str
    source: Optional[str] = None
    timestamp: Optional[datetime] = None


class LogResponse(BaseModel):
    id: int
    level: str
    service_name: str
    message: str
    source: Optional[str]
    timestamp: Optional[datetime]

    class Config:
        from_attributes = True