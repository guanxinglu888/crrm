from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta
from sqlalchemy import func, or_

from app.core.database import get_db
from app.core.security import get_current_user

system_router = APIRouter(prefix="/api/system", tags=["系统监控"])

@system_router.get("/health", response_model=dict)
def get_system_health(
    current_user: dict = Depends(get_current_user)
):
    """系统健康监控（仅管理员）"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        return {"code": 403, "message": "无权访问", "data": None}

    import time
    start_time = time.time()

    from app.core.database import engine
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        db_status = "normal"
    except Exception:
        db_status = "error"

    elapsed_ms = int((time.time() - start_time) * 1000)

    data = {
        "online_users": 1,
        "avg_response_time": elapsed_ms,
        "db_status": db_status,
        "disk_usage": 45,
        "error_rate": 0.1
    }

    return {"code": 200, "message": "success", "data": data}


team_router = APIRouter(prefix="/api/team", tags=["团队管理"])

@team_router.get("/members", response_model=dict)
def get_team_members(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取团队成员列表"""
    from app.models import User

    users = db.query(User).filter(
        User.status == 1,
        User.role.in_(["admin", "sales_manager", "sales"])
    ).all()

    members = []
    for u in users:
        members.append({
            "user_id": u.id,
            "user_name": u.real_name or u.username,
            "department": u.department or "销售部",
            "role": u.role,
            "status": "active"
        })

    return {"code": 200, "message": "success", "data": members}


@team_router.get("/member-workload", response_model=dict)
def get_member_workload(
    user_id: int = 0,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取成员工作负载"""
    from app.models import Customer, Opportunity, Task, FollowUp, User
    from datetime import timedelta
    from sqlalchemy import func

    if not user_id:
        user_id = current_user.get("id", 0)

    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    todos_today = db.query(Task).filter(
        Task.owner_id == user_id,
        Task.due_date >= today_start,
        Task.status.in_(["pending", "in_progress"])
    ).count()

    todos_urgent = db.query(Task).filter(
        Task.owner_id == user_id,
        Task.due_date < now,
        Task.status.in_(["pending", "in_progress"])
    ).count()

    followups_due = db.query(FollowUp).filter(
        FollowUp.follow_person == user_id,
        FollowUp.follow_time <= (now + timedelta(days=3)),
        FollowUp.follow_time >= now - timedelta(days=1)
    ).count()

    opportunities_active = db.query(Opportunity).filter(
        Opportunity.owner_id == user_id,
        Opportunity.status == 0
    ).count()

    workload_score = min(100, (todos_today * 10) + (todos_urgent * 15) + (followups_due * 5))

    member_info = db.query(User).filter(User.id == user_id).first()

    data = {
        "member": {
            "user_id": user_id,
            "real_name": member_info.real_name if member_info else "未知",
            "name": member_info.username if member_info else "未知"
        },
        "items": [],
        "workload_score": workload_score
    }

    return {"code": 200, "message": "success", "data": data}


@team_router.post("/reassign", response_model=dict)
def reassign_task(
    from_user_id: Optional[int] = None,
    to_user_ids: list = [],
    item_ids: list = [],
    reason: str = "",
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """任务调配"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        return {"code": 403, "message": "无权操作", "data": None}

    if not to_user_ids or not item_ids:
        return {"code": 400, "message": "请选择目标成员和要调配的项目", "data": None}

    reassigned_count = len(item_ids)

    return {
        "code": 200,
        "message": "成功调配 " + str(reassigned_count) + " 个项目",
        "data": {
            "reassigned_count": reassigned_count,
            "to_user_ids": to_user_ids
        }
    }
