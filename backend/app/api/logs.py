from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.models.log import ApplicationLog
from backend.app.schemas.log import LogCreate, LogResponse

router = APIRouter(
    prefix="/logs",
    tags=["Logs"]
)

@router.post("/", response_model=LogResponse, status_code=201)
def create_log(
    log_data: LogCreate,
    db: Session = Depends(get_db)
):
    try:
        new_log = ApplicationLog(
            level=log_data.level.upper(),
            service_name=log_data.service_name,
            message=log_data.message,
            source=log_data.source,
            timestamp=log_data.timestamp
        )

        db.add(new_log)
        db.commit()
        db.refresh(new_log)

        return new_log

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save log: {str(e)}"
        )


@router.get("/", response_model=list[LogResponse])
def get_logs(
    db: Session = Depends(get_db)
):
    return db.query(ApplicationLog).order_by(
        ApplicationLog.id.desc()
    ).all()