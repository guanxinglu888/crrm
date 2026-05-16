from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user, create_access_token
from app.models import Customer, Lead, Opportunity, Contract, Delivery, FollowUp, Reminder, User
from app.schemas import LoginRequest

router = APIRouter(prefix="/api/mobile", tags=["Android移动端API"])


@router.post("/login", response_model=dict)
def mobile_login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """移动端登录"""
    from app.core.security import verify_password
    user = db.query(User).filter(User.username == login_data.username).first()

    if not user or not verify_password(login_data.password, user.password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    if user.status != 1:
        raise HTTPException(status_code=403, detail="账号已被禁用")

    access_token = create_access_token(
        data={"sub": str(user.id), "username": user.username, "role": user.role}
    )
    
    return {
        "code": 200,
        "message": "登录成功",
        "data": {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "real_name": user.real_name,
                "phone": user.phone,
                "role": user.role,
                "department": user.department
            }
        }
    }


@router.get("/dashboard", response_model=dict)
def mobile_dashboard(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """移动端首页数据统计"""
    from sqlalchemy import func
    
    owner_id = current_user["id"]
    
    # 客户统计
    total_customers = db.query(Customer).filter(Customer.owner_id == owner_id, Customer.status == 1).count()
    
    # 线索统计
    total_leads = db.query(Lead).filter(Lead.owner_id == owner_id, Lead.status.in_([0, 1])).count()
    
    # 商机统计
    opportunities = db.query(Opportunity).filter(Opportunity.owner_id == owner_id, Opportunity.status == 0)
    total_opportunities = opportunities.count()
    opportunity_amount = opportunities.with_entities(func.sum(Opportunity.amount)).scalar() or 0
    
    # 合同统计
    contracts = db.query(Contract).filter(Contract.owner_id == owner_id, Contract.status == 1)
    total_contracts = contracts.count()
    contract_amount = contracts.with_entities(func.sum(Contract.total_amount)).scalar() or 0
    
    # 今日待办
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_reminders = db.query(Reminder).filter(
        Reminder.owner_id == owner_id,
        Reminder.reminder_time >= today_start,
        Reminder.status.in_([0, 1])
    ).count()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total_customers": total_customers,
            "total_leads": total_leads,
            "total_opportunities": total_opportunities,
            "opportunity_amount": float(opportunity_amount),
            "total_contracts": total_contracts,
            "contract_amount": float(contract_amount),
            "today_reminders": today_reminders
        }
    }


@router.get("/my-customers", response_model=dict)
def mobile_my_customers(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """移动端我的客户列表"""
    from sqlalchemy import or_
    query = db.query(Customer).filter(Customer.owner_id == current_user["id"], Customer.status == 1)
    
    if keyword:
        query = query.filter(
            or_(
                Customer.company_name.like(f"%{keyword}%"),
                Customer.phone.like(f"%{keyword}%"),
                Customer.contact_person.like(f"%{keyword}%")
            )
        )
    
    total = query.count()
    items = query.order_by(Customer.create_time.desc()).offset((page - 1) * size).limit(size).all()
    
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


@router.get("/today-reminders", response_model=dict)
def mobile_today_reminders(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """移动端今日提醒"""
    from datetime import timedelta
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    
    reminders = db.query(Reminder).filter(
        Reminder.owner_id == current_user["id"],
        Reminder.reminder_time >= today_start,
        Reminder.reminder_time < today_end,
        Reminder.status.in_([0, 1])
    ).order_by(Reminder.reminder_time.asc()).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [item.to_dict() for item in reminders]
    }


@router.get("/follow-up-calendar", response_model=dict)
def mobile_followup_calendar(
    month: Optional[str] = Query(None, description="月份 YYYY-MM"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """移动端回访日历"""
    query = db.query(FollowUp).filter(FollowUp.follow_person == current_user["id"])
    
    if month:
        query = query.filter(FollowUp.follow_time.like(f"{month}%"))
    
    followups = query.order_by(FollowUp.follow_time.asc()).all()
    
    calendar_data = {}
    for fu in followups:
        if fu.follow_time:
            date_key = fu.follow_time.strftime("%Y-%m-%d")
            if date_key not in calendar_data:
                calendar_data[date_key] = []
            calendar_data[date_key].append({
                "id": fu.id,
                "customer_id": fu.customer_id,
                "follow_type": fu.follow_type,
                "status": fu.status
            })
    
    return {
        "code": 200,
        "message": "success",
        "data": calendar_data
    }


@router.get("/my-opportunities", response_model=dict)
def mobile_my_opportunities(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """移动端我的商机"""
    query = db.query(Opportunity).filter(Opportunity.owner_id == current_user["id"], Opportunity.status == 0)
    total = query.count()
    items = query.order_by(Opportunity.create_time.desc()).offset((page - 1) * size).limit(size).all()
    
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


@router.post("/update-reminder-status/{reminder_id}", response_model=dict)
def mobile_update_reminder_status(
    reminder_id: int,
    status: int = Query(ge=0, le=3),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """移动端更新提醒状态"""
    reminder = db.query(Reminder).filter(Reminder.id == reminder_id, Reminder.owner_id == current_user["id"]).first()
    if not reminder:
        raise HTTPException(status_code=404, detail="提醒不存在")
    
    reminder.status = status
    db.commit()
    
    return {"code": 200, "message": "更新成功"}
