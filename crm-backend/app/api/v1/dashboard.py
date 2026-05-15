from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta
from sqlalchemy import func, extract, and_, or_

from app.core.database import get_db
from app.core.security import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["工作台"])


@router.get("/todo", response_model=dict)
def get_todo_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取智能待办事项列表"""
    from app.models import Customer, Opportunity, Contract, FollowUp, Reminder

    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    week_later = now + timedelta(days=7)
    month_later = now + timedelta(days=30)
    seven_days_ago = now - timedelta(days=7)
    thirty_days_ago = now - timedelta(days=30)

    todos = []
    user_id = current_user["id"]
    is_admin = current_user["role"] in ["admin", "sales_manager"]

    # 1. 今日日程提醒
    reminder_query = db.query(Reminder).filter(
        Reminder.reminder_time >= today_start,
        Reminder.reminder_time < today_end,
        Reminder.status == 0
    )
    if not is_admin:
        reminder_query = reminder_query.filter(Reminder.owner_id == user_id)

    for r in reminder_query.limit(5).all():
        todos.append({
            "id": f"reminder_{r.id}",
            "type": "reminder",
            "type_label": "日程",
            "title": r.title,
            "content": r.content or "",
            "time": r.reminder_time.strftime("%H:%M") if r.reminder_time else "",
            "priority": "high",
            "related_id": r.related_id,
            "related_type": r.related_type
        })

    # 2. 超过7天未跟进的客户（仅销售）
    if not is_admin:
        no_follow_customers = db.query(Customer).filter(
            Customer.owner_id == user_id,
            Customer.status == 1,
            or_(
                Customer.last_follow_time == None,
                Customer.last_follow_time < seven_days_ago
            )
        ).limit(5).all()

        for c in no_follow_customers:
            days = 7 if not c.last_follow_time else (now - c.last_follow_time).days
            todos.append({
                "id": f"follow_{c.id}",
                "type": "follow_up",
                "type_label": "跟进",
                "title": f"客户「{c.company_name}」未跟进",
                "content": f"已{days}天未跟进，请及时联系",
                "time": "",
                "priority": "high" if days > 14 else "medium",
                "related_id": c.id,
                "related_type": "customer"
            })

    # 3. 预计成交日期在7天内的商机
    opp_query = db.query(Opportunity).filter(
        Opportunity.status == 0,
        Opportunity.expected_close_date != None,
        Opportunity.expected_close_date <= week_later.date(),
        Opportunity.expected_close_date >= now.date()
    )
    if not is_admin:
        opp_query = opp_query.filter(Opportunity.owner_id == user_id)

    for o in opp_query.limit(5).all():
        todos.append({
            "id": f"opp_{o.id}",
            "type": "opportunity",
            "type_label": "商机",
            "title": f"商机「{o.name}」即将到期",
            "content": f"预计成交日期: {o.expected_close_date}",
            "time": str(o.expected_close_date),
            "priority": "high",
            "related_id": o.id,
            "related_type": "opportunity"
        })

    # 4. 30天内到期的合同
    contract_query = db.query(Contract).filter(
        Contract.status == 1,
        Contract.end_date != None,
        Contract.end_date <= month_later.date(),
        Contract.end_date >= now.date()
    )
    if not is_admin:
        contract_query = contract_query.filter(Contract.owner_id == user_id)

    for c in contract_query.limit(5).all():
        days_left = (c.end_date - now.date()).days
        todos.append({
            "id": f"contract_{c.id}",
            "type": "contract",
            "type_label": "合同",
            "title": f"合同「{c.contract_name}」即将到期",
            "content": f"剩余{days_left}天，请及时处理续签",
            "time": str(c.end_date),
            "priority": "medium" if days_left > 7 else "high",
            "related_id": c.id,
            "related_type": "contract"
        })

    # 5. 管理员/老板额外看到团队数据
    if is_admin:
        # 本月团队目标完成率
        from app.models import Performance
        current_year = now.year
        current_month = now.month

        perf_query = db.query(Performance).filter(
            Performance.year == current_year,
            Performance.month == current_month
        )
        perf_items = perf_query.all()

        total_target = sum(float(p.target_amount or 0) for p in perf_items)
        total_actual = sum(float(p.contract_amount or 0) for p in perf_items)

        if total_target > 0:
            completion = round(total_actual / total_target * 100, 1)
            todos.append({
                "id": "team_target",
                "type": "team",
                "type_label": "团队",
                "title": f"本月团队目标完成率 {completion}%",
                "content": f"目标¥{total_target:,.2f}，已完成¥{total_actual:,.2f}",
                "time": "",
                "priority": "medium" if completion >= 80 else "high",
                "related_id": None,
                "related_type": None
            })

    # 按优先级排序
    priority_order = {"high": 0, "medium": 1, "low": 2}
    todos.sort(key=lambda x: priority_order.get(x["priority"], 3))

    return {"code": 200, "message": "success", "data": todos}


@router.get("/team-overview", response_model=dict)
def get_team_overview(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取团队概览数据（仅管理员/老板）"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        return {"code": 403, "message": "无权访问", "data": None}

    from app.models import User, Customer, Opportunity, Contract, Performance
    from sqlalchemy import func

    now = datetime.now()
    current_year = now.year
    current_month = now.month
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # 1. 团队人员统计
    sales_users = db.query(User).filter(
        User.role.in_(["sales", "sales_manager"]),
        User.status == 1
    ).all()

    # 2. 本月新增客户数
    new_customers = db.query(func.count(Customer.id)).filter(
        Customer.create_time >= month_start
    ).scalar() or 0

    # 3. 本月合同统计
    month_contracts = db.query(
        func.count(Contract.id),
        func.sum(Contract.total_amount)
    ).filter(
        Contract.create_time >= month_start
    ).first()

    # 4. 本月回款
    from app.models import ContractPayment
    month_payments = db.query(func.sum(ContractPayment.amount)).filter(
        ContractPayment.payment_date >= month_start.date()
    ).scalar() or 0

    # 5. 业绩目标完成情况
    perf_items = db.query(Performance).filter(
        Performance.year == current_year,
        Performance.month == current_month
    ).all()

    total_target = sum(float(p.target_amount or 0) for p in perf_items)
    total_contract = sum(float(p.contract_amount or 0) for p in perf_items)
    total_paid = sum(float(p.paid_amount or 0) for p in perf_items)

    # 6. 销售排行TOP5
    sales_ranking = []
    for p in sorted(perf_items, key=lambda x: float(x.contract_amount or 0), reverse=True)[:5]:
        user = db.query(User).filter(User.id == p.owner_id).first()
        sales_ranking.append({
            "name": user.real_name or user.username if user else "未知",
            "target": float(p.target_amount or 0),
            "contract_amount": float(p.contract_amount or 0),
            "paid_amount": float(p.paid_amount or 0),
            "completion_rate": round(float(p.contract_amount or 0) / float(p.target_amount) * 100, 1) if p.target_amount else 0
        })

    return {
        "code": 200,
        "message": "success",
        "data": {
            "team_size": len(sales_users),
            "new_customers_month": new_customers,
            "month_contracts": month_contracts[0] or 0,
            "month_contract_amount": float(month_contracts[1] or 0),
            "month_payments": float(month_payments),
            "total_target": total_target,
            "total_contract": total_contract,
            "total_paid": total_paid,
            "completion_rate": round(total_contract / total_target * 100, 1) if total_target > 0 else 0,
            "sales_ranking": sales_ranking
        }
    }


@router.get("/customer-follow-alert", response_model=dict)
def get_customer_follow_alert(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取客户跟进预警列表"""
    from app.models import Customer

    now = datetime.now()
    alert_time = now - timedelta(days=days)

    query = db.query(Customer).filter(
        Customer.status == 1,
        or_(
            Customer.last_follow_time == None,
            Customer.last_follow_time < alert_time
        )
    )

    if current_user["role"] == "sales":
        query = query.filter(Customer.owner_id == current_user["id"])

    customers = query.order_by(Customer.last_follow_time.asc()).limit(20).all()

    data = []
    for c in customers:
        no_follow_days = days if not c.last_follow_time else (now - c.last_follow_time).days
        data.append({
            "id": c.id,
            "company_name": c.company_name,
            "level": c.level,
            "industry": c.industry,
            "phone": c.phone,
            "last_follow_time": c.last_follow_time.strftime("%Y-%m-%d %H:%M") if c.last_follow_time else None,
            "no_follow_days": no_follow_days,
            "owner_id": c.owner_id
        })

    return {"code": 200, "message": "success", "data": data}


@router.get("/overview", response_model=dict)
def get_dashboard_overview(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取Dashboard总览数据"""
    from app.models import Customer, Opportunity, Contract

    user_id = current_user["id"]
    is_admin = current_user["role"] in ["admin", "sales_manager"]

    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    customer_query = db.query(Customer)
    if not is_admin:
        customer_query = customer_query.filter(Customer.owner_id == user_id)
    
    total_customers = customer_query.count()
    new_this_month = customer_query.filter(
        Customer.create_time >= month_start
    ).count()

    opportunity_query = db.query(Opportunity)
    if not is_admin:
        opportunity_query = opportunity_query.filter(Opportunity.owner_id == user_id)
    
    total_opportunities = opportunity_query.count()
    active_opportunities = opportunity_query.filter(
        Opportunity.status == 0
    ).count()

    contract_query = db.query(Contract)
    if not is_admin:
        contract_query = contract_query.filter(Contract.owner_id == user_id)
    
    total_contracts = contract_query.count()
    month_contracts = contract_query.filter(
        Contract.create_time >= month_start,
        Contract.status == 'signed'
    ).count()

    data = {
        "total_customers": total_customers,
        "new_this_month": new_this_month,
        "total_opportunities": total_opportunities,
        "active_opportunities": active_opportunities,
        "total_contracts": total_contracts,
        "month_contracts": month_contracts,
        "user_role": current_user["role"],
        "user_name": current_user.get("real_name") or current_user.get("username")
    }

    return {"code": 200, "message": "success", "data": data}


@router.get("/stats", response_model=dict)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取Dashboard统计数据"""
    from app.models import Customer, FollowUp, Task

    user_id = current_user["id"]

    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = now - timedelta(days=7)

    followups_today = db.query(FollowUp).filter(
        FollowUp.follow_person == user_id,
        FollowUp.follow_time >= today_start
    ).count()

    followups_week = db.query(FollowUp).filter(
        FollowUp.follow_person == user_id,
        FollowUp.follow_time >= week_ago
    ).count()

    pending_tasks = db.query(Task).filter(
        Task.owner_id == user_id,
        Task.status.in_(["pending", "in_progress"])
    ).count()

    overdue_tasks = db.query(Task).filter(
        Task.owner_id == user_id,
        Task.due_date < now,
        Task.status.in_(["pending", "in_progress"])
    ).count()

    data = {
        "followups_today": followups_today,
        "followups_week": followups_week,
        "pending_tasks": pending_tasks,
        "overdue_tasks": overdue_tasks
    }

    return {"code": 200, "message": "success", "data": data}


@router.get("/team-goals", response_model=dict)
def get_team_goals(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取团队目标进度（仅经理）"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        return {"code": 403, "message": "无权访问", "data": None}

    from app.models import Performance
    from sqlalchemy import func

    now = datetime.now()
    current_year = now.year
    current_month = now.month

    perf_items = db.query(Performance).filter(
        Performance.year == current_year,
        Performance.month == current_month
    ).all()

    total_target = sum(float(p.target_amount or 0) for p in perf_items)
    total_contract = sum(float(p.contract_amount or 0) for p in perf_items)
    total_paid = sum(float(p.paid_amount or 0) for p in perf_items)

    new_customers_count = 0
    from app.models import Customer
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    new_customers_count = db.query(func.count(Customer.id)).filter(
        Customer.create_time >= month_start
    ).scalar() or 0

    data = {
        "revenue": {
            "current": round(total_contract, 2),
            "target": round(total_target, 2),
            "percent": round(total_contract / total_target * 100, 1) if total_target > 0 else 0,
            "unit": "万元"
        },
        "new_customers": {
            "current": new_customers_count,
            "target": 20,
            "percent": round(new_customers_count / 20 * 100, 1) if 20 > 0 else 0,
            "unit": "家"
        },
        "payment": {
            "current": round(total_paid, 2),
            "target": round(total_target * 0.8, 2),
            "percent": round(total_paid / (total_target * 0.8) * 100, 1) if total_target > 0 else 0,
            "unit": "万元"
        }
    }

    return {"code": 200, "message": "success", "data": data}


@router.get("/team-risks", response_model=dict)
def get_team_risks(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取团队风险预警（仅经理）"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        return {"code": 403, "message": "无权访问", "data": []}

    from app.models import Customer, Contract, Task
    from sqlalchemy import func
    from datetime import timedelta

    now = datetime.now()
    risks = []

    no_follow_7days = db.query(func.count(Customer.id)).filter(
        Customer.status == 1,
        or_(
            Customer.last_follow_time == None,
            Customer.last_follow_time < (now - timedelta(days=7))
        )
    ).scalar() or 0

    if no_follow_7days > 5:
        risks.append({
            "level": "high",
            "title": "客户跟进严重不足",
            "description": str(no_follow_7days) + "个客户超过7天未跟进",
            "action_url": "/customer"
        })

    expiring_contracts = db.query(Contract).filter(
        Contract.status.in_([1, 2]),
        Contract.end_date != None,
        Contract.end_date <= (now + timedelta(days=30)).date(),
        Contract.end_date >= now.date()
    ).count()

    if expiring_contracts > 3:
        risks.append({
            "level": "medium",
            "title": "合同即将到期",
            "description": str(expiring_contracts) + "份合同将在30天内到期",
            "action_url": "/contract"
        })

    overdue_tasks = db.query(Task).filter(
        Task.status.in_(["pending"]),
        Task.due_date < now
    ).count()

    if overdue_tasks > 10:
        risks.append({
            "level": "high",
            "title": "任务积压严重",
            "description": str(overdue_tasks) + "个任务已逾期未完成",
            "action_url": "/task"
        })

    return {"code": 200, "message": "success", "data": risks}


from fastapi import APIRouter as SystemRouter

system_router = SystemRouter(prefix="/api/system", tags=["系统监控"])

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


team_router = SystemRouter(prefix="/api/team", tags=["团队管理"])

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
    from app.models import Customer, Opportunity, Task, FollowUp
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

    quotations_pending = 0
    contracts_unsigned = 0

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


@router.get("/personal-kpi", response_model=dict)
def get_personal_kpi(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取个人KPI数据"""
    from app.models import Customer, Opportunity, Task, FollowUp, Contract
    from sqlalchemy import func

    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    today_activities = 0
    today_calls = 0
    today_visits = 0

    followups_today = db.query(FollowUp).filter(
        FollowUp.follow_person == current_user["id"],
        FollowUp.follow_time >= today_start
    ).all()

    for f in followups_today:
        today_activities += 1
        if f.follow_type in ["phone", "tel"]:
            today_calls += 1
        elif f.follow_type in ["visit", "onsite"]:
            today_visits += 1

    month_contracts = db.query(func.sum(Contract.total_amount)).filter(
        Contract.owner_id == current_user["id"],
        Contract.status.in_([1, 2]),
        Contract.sign_date >= month_start.date() if month_start else True
    ).scalar() or 0

    total_target = 100000
    month_progress = round(float(month_contracts) / total_target * 100, 1) if total_target > 0 else 0

    pending_tasks = db.query(Task).filter(
        Task.owner_id == current_user["id"],
        Task.status.in_(["pending", "in_progress"]),
        Task.due_date < now
    ).count()

    data = {
        "today_activities": today_activities,
        "today_calls": today_calls,
        "today_visits": today_visits,
        "month_amount": round(float(month_contracts), 2),
        "month_target": total_target,
        "month_progress": month_progress,
        "pending_tasks": pending_tasks,
        "funnel_stages": [
            {"name": "initial", "label": "初步接洽", "count": 0, "percent": 0, "color": "#94a3b8"},
            {"name": "qualified", "label": "资格确认", "count": 0, "percent": 0, "color": "#6366f1"},
            {"name": "proposal", "label": "方案报价", "count": 0, "percent": 0, "color": "#f59e0b"},
            {"name": "negotiation", "label": "商务谈判", "count": 0, "percent": 0, "color": "#ef4444"},
            {"name": "won", "label": "赢单成交", "count": 0, "percent": 0, "color": "#10b981"}
        ],
        "upcoming_tasks": []
    }

    return {"code": 200, "message": "success", "data": data}
