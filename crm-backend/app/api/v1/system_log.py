from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta
from sqlalchemy import func

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models import OperationLog

router = APIRouter(prefix="/api", tags=["系统日志"])


@router.get("/system-log/list", response_model=dict)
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


@router.get("/system-log/stats", response_model=dict)
def get_log_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取日志统计信息"""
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


@router.delete("/system-log/clean", response_model=dict)
def clean_old_logs(
    days: int = Query(30),
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin)
):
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


@router.get("/operation-log/trend", response_model=dict)
def get_operation_trend(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取操作趋势数据"""
    now = datetime.now()
    
    # 趋势数据
    trend = []
    for i in range(days, 0, -1):
        date = (now - timedelta(days=i)).strftime('%Y-%m-%d')
        day_start = datetime.strptime(date, '%Y-%m-%d')
        day_end = day_start + timedelta(days=1)
        count = db.query(func.count(OperationLog.id)).filter(
            OperationLog.create_time >= day_start,
            OperationLog.create_time < day_end
        ).scalar()
        trend.append({"date": date, "count": count or 0})
    
    # 模块分布
    module_distribution = []
    results = db.query(
        OperationLog.operation,
        func.count(OperationLog.id)
    ).group_by(OperationLog.operation).limit(10).all()
    
    total_ops = sum(r[1] for r in results) if results else 1
    for op, count in results:
        module_name = op.split('_')[0] if '_' in op else op
        module_distribution.append({
            "name": module_name,
            "count": count,
            "percent": int(count / total_ops * 100),
            "color": "#6366f1"
        })
    
    # 热力图数据
    heatmap = [0] * 24
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    logs_today = db.query(OperationLog).filter(
        OperationLog.create_time >= today_start
    ).all()
    
    for log in logs_today:
        if log.create_time:
            hour = log.create_time.hour
            if 0 <= hour < 24:
                heatmap[hour] += 1
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "trend": trend,
            "distribution": module_distribution,
            "heatmap": heatmap
        }
    }


@router.get("/operation-log/export", response_model=None)
def export_logs(
    keyword: Optional[str] = None,
    page_size: int = Query(1000, ge=1, le=10000),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """导出操作日志"""
    from fastapi.responses import StreamingResponse
    import io
    import csv
    
    query = db.query(OperationLog)
    
    if keyword:
        query = query.filter(
            (OperationLog.username.contains(keyword)) |
            (OperationLog.operation.contains(keyword))
        )
    
    logs = query.order_by(OperationLog.create_time.desc()).limit(page_size).all()
    
    # 创建CSV
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['时间', '用户', '操作类型', '方法', '路径', '状态', '耗时(ms)', '错误信息'])
    
    for log in logs:
        writer.writerow([
            log.create_time.strftime('%Y-%m-%d %H:%M:%S') if log.create_time else '',
            log.username or '',
            log.operation or '',
            log.method or '',
            log.path or '',
            '成功' if log.status == 1 else '失败',
            log.execution_time or 0,
            log.error_message or ''
        ])
    
    output.seek(0)
    
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode('utf-8-sig')),
        media_type='text/csv',
        headers={
            'Content-Disposition': f'attachment; filename=operation_logs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        }
    )
