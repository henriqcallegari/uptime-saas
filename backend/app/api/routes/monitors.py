from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.monitor import MonitorCreate, MonitorOut
from app.models.monitor import Monitor
from app.core.deps import get_db, get_current_user
from app.core.database import get_db
from app.models import CheckLog
from sqlalchemy import func
from app.models.check_log import CheckLog

router = APIRouter(prefix="/monitors", tags=["Monitors"])


@router.post("/{project_id}", response_model=MonitorOut)
def create_monitor(
    project_id: int,
    data: MonitorCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    monitor = Monitor(**data.dict(), project_id=project_id)
    db.add(monitor)
    db.commit()
    db.refresh(monitor)
    return monitor


@router.get("/{project_id}", response_model=list[MonitorOut])
def list_monitors(
    project_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    return db.query(Monitor).filter(Monitor.project_id == project_id).all()


@router.get("/{monitor_id}/logs")
def get_monitor_logs(monitor_id: int, db: Session = Depends(get_db)):
    logs = (
        db.query(CheckLog)
        .filter(CheckLog.monitor_id == monitor_id)
        .order_by(CheckLog.checked_at.desc())
        .limit(100)
        .all()
    )
    return logs

@router.get("/{monitor_id}/stats")
def monitor_stats(monitor_id: int, db: Session = Depends(get_db)):
    total = db.query(CheckLog).filter(
        CheckLog.monitor_id == monitor_id
    ).count()

    success = db.query(CheckLog).filter(
        CheckLog.monitor_id == monitor_id,
        CheckLog.status == True
    ).count()

    avg_time = db.query(func.avg(CheckLog.response_time)).filter(
        CheckLog.monitor_id == monitor_id
    ).scalar()

    uptime = 0
    if total > 0:
        uptime = round((success / total) * 100, 2)

    return {
        "monitor_id": monitor_id,
        "total_checks": total,
        "success_checks": success,
        "uptime_percent": uptime,
        "avg_response_time": int(avg_time or 0)
    }

@router.get("/{monitor_id}/timeline")
def monitor_timeline(monitor_id: int, db: Session = Depends(get_db)):
    logs = (
        db.query(CheckLog)
        .filter(CheckLog.monitor_id == monitor_id)
        .order_by(CheckLog.checked_at.desc())
        .limit(500)
        .all()
    )

    return [
        {
            "checked_at": log.checked_at,
            "response_time": log.response_time,
            "status": log.status
        }
        for log in logs
    ]

@router.get("/status/{token}")
def public_status(token: str, db: Session = Depends(get_db)):
    monitor = db.query(Monitor).filter(Monitor.public_token == token).first()

    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")

    total = db.query(CheckLog).filter(CheckLog.monitor_id == monitor.id).count()
    success = db.query(CheckLog).filter(
        CheckLog.monitor_id == monitor.id,
        CheckLog.status == True
    ).count()

    uptime = (success / total * 100) if total > 0 else 0

    last_check = (
        db.query(CheckLog)
        .filter(CheckLog.monitor_id == monitor.id)
        .order_by(CheckLog.checked_at.desc())
        .first()
    )

    return {
        "name": monitor.name,
        "url": monitor.url,
        "status": last_check.status if last_check else None,
        "uptime_percent": round(uptime, 2),
        "last_response_time": last_check.response_time if last_check else None
    }

