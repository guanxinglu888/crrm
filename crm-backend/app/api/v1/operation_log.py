from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import OperationLog

router = APIRouter(prefix="/api/operation-log", tags=["操作日志"])


@router.get("/", response_model=dict)
def get_operation_log_root(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """操作日志根路径"""
    return {"code": 200, "message": "success", "data": {"module": "operation-log", "version": "1.0"}}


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


@router.get("/trend", response_model=dict)
def get_operation_log_trend(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取操作日志趋势数据"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        return {"code": 403, "message": "无权访问", "data": None}

    from sqlalchemy import func

    now = datetime.now()
    trends = []
    for i in range(days - 1, -1, -1):
        date = (now - timedelta(days=i)).strftime('%Y-%m-%d')
        day_start = datetime.strptime(date, '%Y-%m-%d')
        day_end = day_start + timedelta(days=1)
        count = db.query(func.count(OperationLog.id)).filter(
            OperationLog.create_time >= day_start,
            OperationLog.create_time < day_end
        ).scalar()
        trends.append({"date": date, "count": count or 0})

    # 按模块统计分布
    module_stats = db.query(
        OperationLog.operation,
        func.count(OperationLog.id).label("count")
    ).filter(
        OperationLog.create_time >= now - timedelta(days=days)
    ).group_by(OperationLog.operation).order_by(func.count(OperationLog.id).desc()).limit(6).all()

    total_count = sum(s[1] for s in module_stats) or 1
    colors = ['#6366f1', '#f59e0b', '#10b981', '#ef4444', '#8b5cf6', '#94a3b8']
    distribution = []
    for idx, (name, count) in enumerate(module_stats):
        distribution.append({
            "name": name or '其他',
            "count": count or 0,
            "percent": round((count or 0) / total_count * 100),
            "color": colors[idx % len(colors)]
        })

    # 按小时统计热力图数据
    heatmap = [0] * 24
    hour_stats = db.query(
        func.hour(OperationLog.create_time).label("hour"),
        func.count(OperationLog.id).label("count")
    ).filter(
        OperationLog.create_time >= now - timedelta(days=days)
    ).group_by(func.hour(OperationLog.create_time)).all()
    for h, c in hour_stats:
        if h is not None and 0 <= h < 24:
            heatmap[h] = c or 0

    return {
        "code": 200,
        "message": "success",
        "data": {
            "trend": trends,
            "distribution": distribution,
            "heatmap": heatmap
        }
    }


@router.get("/export", response_model=dict)
def export_operation_log(
    keyword: Optional[str] = None,
    page_size: int = 1000,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """导出操作日志（返回JSON数据，前端生成CSV）"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        return {"code": 403, "message": "无权访问", "data": None}

    query = db.query(OperationLog)
    if keyword:
        query = query.filter(OperationLog.username.contains(keyword))

    items = query.order_by(OperationLog.create_time.desc()).limit(page_size).all()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": [item.to_dict() for item in items],
            "total": len(items)
        }
    }
