from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import OperationLog

router = APIRouter(prefix="/api/operation-log", tags=["操作日志"])


@router.get("/list", response_model=dict)
def get_operation_log_list(
    page: int = 1,
    size: int = 20,
    user_id: Optional[int] = None,
    operation: Optional[str] = None,
    path: Optional[str] = None,
    status: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取操作日志列表（仅管理员）"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        return {"code": 403, "message": "无权访问", "data": None}

    query = db.query(OperationLog)

    if user_id:
        query = query.filter(OperationLog.user_id == user_id)
    if operation:
        query = query.filter(OperationLog.operation.like(f"%{operation}%"))
    if path:
        query = query.filter(OperationLog.path.like(f"%{path}%"))
    if status is not None:
        query = query.filter(OperationLog.status == status)
    if start_date:
        query = query.filter(OperationLog.create_time >= start_date)
    if end_date:
        query = query.filter(OperationLog.create_time <= end_date + " 23:59:59")

    total = query.count()
    items = query.order_by(OperationLog.create_time.desc()).offset((page - 1) * size).limit(size).all()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "page": page,
            "size": size,
            "items": [item.to_dict() for item in items]
        }
    }


@router.get("/stats", response_model=dict)
def get_operation_log_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取操作日志统计（仅管理员）"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        return {"code": 403, "message": "无权访问", "data": None}

    from sqlalchemy import func

    today = datetime.now().date()
    today_start = str(today)
    today_end = str(today) + " 23:59:59"

    today_count = db.query(OperationLog).filter(
        OperationLog.create_time >= today_start,
        OperationLog.create_time <= today_end
    ).count()

    fail_count = db.query(OperationLog).filter(
        OperationLog.status == 0,
        OperationLog.create_time >= today_start,
        OperationLog.create_time <= today_end
    ).count()

    # 按操作类型统计
    operation_stats = db.query(
        OperationLog.operation,
        func.count(OperationLog.id).label("count")
    ).filter(
        OperationLog.create_time >= today_start
    ).group_by(OperationLog.operation).order_by(func.count(OperationLog.id).desc()).limit(10).all()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "today_count": today_count,
            "fail_count": fail_count,
            "operation_stats": [{"operation": o[0], "count": o[1]} for o in operation_stats]
        }
    }
