from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Contract, Reminder
from app.services import workflow_service

router = APIRouter(prefix="/api/workflow", tags=["业务流自动化"])


@router.post("/convert-lead/{lead_id}", response_model=dict)
def convert_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """线索转化为客户和商机"""
    from app.models import Lead
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="线索不存在")
    if lead.status == 2:
        raise HTTPException(status_code=400, detail="线索已转化")
    
    customer, opportunity = workflow_service.convert_lead_to_customer(db, lead, current_user["id"])
    db.commit()
    
    return {
        "code": 200,
        "message": "转化成功",
        "data": {
            "customer": customer.to_dict(),
            "opportunity": opportunity.to_dict()
        }
    }


@router.post("/accept-quotation/{quotation_id}", response_model=dict)
def accept_quotation_and_create_contract(
    quotation_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """接受报价并自动创建合同"""
    from app.models import Quotation
    quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    
    contract = workflow_service.create_contract_from_quotation(db, quotation, current_user["id"])
    quotation.status = 2
    quotation.contract_id = contract.id
    db.commit()
    
    return {
        "code": 200,
        "message": "报价已接受,合同、交付记录、回访计划已自动创建",
        "data": contract.to_dict()
    }


@router.post("/create-renewal-reminders", response_model=dict)
def create_renewal_reminders(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """为所有即将到期的合同创建续费提醒"""
    from datetime import timedelta
    from app.models import Contract
    
    # 查找60天内到期的合同
    end_date = datetime.now().date() + timedelta(days=60)
    contracts = db.query(Contract).filter(
        Contract.end_date <= end_date,
        Contract.status == 1
    ).all()
    
    created_count = 0
    for contract in contracts:
        if contract.owner_id == current_user["id"] or current_user["role"] in ["admin", "sales_manager"]:
            workflow_service.create_renewal_reminder(db, contract, contract.owner_id)
            created_count += 1
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"已创建 {created_count} 个续费提醒",
        "data": {"count": created_count}
    }


@router.post("/create-contract-expiry-reminders", response_model=dict)
def create_contract_expiry_reminders(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """为所有合同创建到期提醒"""
    from app.models import Contract
    
    contracts = db.query(Contract).filter(Contract.status == 1).all()
    
    created_count = 0
    for contract in contracts:
        workflow_service.create_contract_expiry_reminders(db, contract, contract.owner_id)
        created_count += 4  # 每个合同创建4个提醒(30/15/7/1天)
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"已创建 {created_count} 个合同到期提醒",
        "data": {"count": created_count}
    }


@router.post("/daily-reminder-check", response_model=dict)
def daily_reminder_check(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """每日定时任务:检查并发送今日提醒"""
    from datetime import timedelta
    from app.models import Reminder
    
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    
    # 查找今日待提醒的记录
    reminders = db.query(Reminder).filter(
        Reminder.reminder_time >= today_start,
        Reminder.reminder_time < today_end,
        Reminder.status == 0
    ).all()
    
    for reminder in reminders:
        reminder.status = 1  # 标记为已提醒
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"已处理 {len(reminders)} 个今日提醒",
        "data": {
            "count": len(reminders),
            "reminders": [r.to_dict() for r in reminders]
        }
    }
