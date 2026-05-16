from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models import OperationLog

router = APIRouter(prefix="/api/system-log", tags=["系统日志"])


@router.get("/list", response_model=dict)
def get_log_list(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    username: Optional[str] = None,
    operation: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    status: Optional[int] = None,
    has_error: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取操作日志列表"""
    query = db.query(OperationLog)
    
    if username:
        query = query.filter(OperationLog.username.contains(username))
    if operation:
        query = query.filter(OperationLog.operation.contains(operation))
    if start_date:
        query = query.filter(OperationLog.create_time >= start_date)
    if end_date:
        query = query.filter(OperationLog.create_time <= end_date)
    if status is not None:
        query = query.filter(OperationLog.status == status)
    if has_error is True:
        query = query.filter(OperationLog.error_message.isnot(None))
    
    total = query.count()
    logs = query.order_by(OperationLog.create_time.desc()).offset((page-1)*size).limit(size).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": [log.to_dict() for log in logs],
            "total": total
        }
    }


@router.get("/stats", response_model=dict)
def get_log_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取日志统计信息"""
    from sqlalchemy import func
    from datetime import datetime, timedelta

    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    total = db.query(func.count(OperationLog.id)).scalar()
    today = db.query(func.count(OperationLog.id)).filter(
        OperationLog.create_time >= today_start
    ).scalar()
    error_count = db.query(func.count(OperationLog.id)).filter(
        OperationLog.status == 0
    ).scalar()

    trends = []
    for i in range(7, 0, -1):
        date = (now - timedelta(days=i)).strftime('%Y-%m-%d')
        day_start = datetime.strptime(date, '%Y-%m-%d')
        day_end = day_start + timedelta(days=1)
        count = db.query(func.count(OperationLog.id)).filter(
            OperationLog.create_time >= day_start,
            OperationLog.create_time < day_end
        ).scalar()
        trends.append({"date": date, "count": count})

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total or 0,
            "today": today or 0,
            "error_count": error_count or 0,
            "trends": trends
        }
    }


@router.delete("/clean", response_model=dict)
def clean_old_logs(
    days: int = Query(30),
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin)
):
    from datetime import datetime, timedelta
    cutoff_date = datetime.now() - timedelta(days=days)
    
    count = db.query(OperationLog).filter(
        OperationLog.create_time < cutoff_date
    ).delete()
    db.commit()
    
    return {
        "code": 200,
        "message": f"已清理{count}条旧日志",
        "data": {"deleted_count": count}
    }
