from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.task import Task
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/followup-plan", tags=["回访计划"])


class GenerateFromContractRequest(BaseModel):
    contract_id: int


class GenerateFromDeliveryRequest(BaseModel):
    delivery_id: int


@router.get("/generate-from-contract", response_model=dict)
def generate_followup_plan_from_contract_get(
    contract_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import Contract, Customer
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="合同不存在")

    customer = db.query(Customer).filter(Customer.id == contract.customer_id).first() if contract.customer_id else None

    intervals = [30, 60, 90]
    created = 0

    for days in intervals:
        due_date = datetime.now() + timedelta(days=days)
        task = Task(
            title=f"回访计划 - {customer.company_name if customer else '客户'} (签约后{days}天)",
            content=f"对客户进行{days}天回访，检查使用情况，收集反馈",
            task_type="visit",
            priority="medium",
            owner_id=contract.owner_id or current_user["id"],
            creator_id=current_user["id"],
            related_type="contract",
            related_id=contract.id,
            due_date=due_date,
            reminder_enabled=1,
            reminder_minutes=1440,
            status=0
        )
        db.add(task)
        created += 1

    db.commit()
    logger.info(f"用户 {current_user.get('username')} 为合同 {contract_id} 生成了 {created} 个回访计划")

    return {"code": 200, "message": f"成功生成 {created} 个回访计划", "data": {"created": created}}


@router.get("/generate-from-delivery", response_model=dict)
def generate_followup_plan_from_delivery_get(
    delivery_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import Delivery, Customer, Contract
    delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
    if not delivery:
        raise HTTPException(status_code=404, detail="交付记录不存在")

    customer = db.query(Customer).filter(Customer.id == delivery.customer_id).first() if delivery.customer_id else None
    contract = db.query(Contract).filter(Contract.id == delivery.contract_id).first() if delivery.contract_id else None

    intervals = [7, 30, 90]
    created = 0

    for days in intervals:
        due_date = datetime.now() + timedelta(days=days)
        task = Task(
            title=f"交付回访 - {customer.company_name if customer else '客户'} (交付后{days}天)",
            content=f"对交付进行{days}天回访，检查使用情况，收集反馈，评估满意度",
            task_type="visit",
            priority="high" if days <= 7 else "medium",
            owner_id=delivery.owner_id or current_user["id"],
            creator_id=current_user["id"],
            related_type="delivery",
            related_id=delivery.id,
            due_date=due_date,
            reminder_enabled=1,
            reminder_minutes=1440,
            status=0
        )
        db.add(task)
        created += 1

    db.commit()
    logger.info(f"用户 {current_user.get('username')} 为交付 {delivery_id} 生成了 {created} 个回访计划")

    return {"code": 200, "message": f"成功生成 {created} 个回访计划", "data": {"created": created}}


@router.post("/generate-from-contract", response_model=dict)
def generate_followup_plan_from_contract(
    request: GenerateFromContractRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import Contract, Customer
    contract = db.query(Contract).filter(Contract.id == request.contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="合同不存在")

    customer = db.query(Customer).filter(Customer.id == contract.customer_id).first() if contract.customer_id else None

    intervals = [30, 60, 90]
    created = 0

    for days in intervals:
        due_date = datetime.now() + timedelta(days=days)
        task = Task(
            title=f"回访计划 - {customer.company_name if customer else '客户'} (签约后{days}天)",
            content=f"对客户进行{days}天回访，检查使用情况，收集反馈",
            task_type="visit",
            priority="medium",
            owner_id=contract.owner_id or current_user["id"],
            creator_id=current_user["id"],
            related_type="contract",
            related_id=contract.id,
            due_date=due_date,
            reminder_enabled=1,
            reminder_minutes=1440,
            status=0
        )
        db.add(task)
        created += 1

    db.commit()
    logger.info(f"用户 {current_user.get('username')} 为合同 {request.contract_id} 生成了 {created} 个回访计划")

    return {"code": 200, "message": f"成功生成 {created} 个回访计划", "data": {"created": created}}


@router.post("/generate-from-delivery", response_model=dict)
def generate_followup_plan_from_delivery(
    request: GenerateFromDeliveryRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import Delivery, Customer, Contract
    delivery = db.query(Delivery).filter(Delivery.id == request.delivery_id).first()
    if not delivery:
        raise HTTPException(status_code=404, detail="交付记录不存在")

    customer = db.query(Customer).filter(Customer.id == delivery.customer_id).first() if delivery.customer_id else None
    contract = db.query(Contract).filter(Contract.id == delivery.contract_id).first() if delivery.contract_id else None

    intervals = [7, 30, 90]
    created = 0

    for days in intervals:
        due_date = datetime.now() + timedelta(days=days)
        task = Task(
            title=f"交付回访 - {customer.company_name if customer else '客户'} (交付后{days}天)",
            content=f"对交付进行{days}天回访，检查使用情况，收集反馈，评估满意度",
            task_type="visit",
            priority="high" if days <= 7 else "medium",
            owner_id=delivery.owner_id or current_user["id"],
            creator_id=current_user["id"],
            related_type="delivery",
            related_id=delivery.id,
            due_date=due_date,
            reminder_enabled=1,
            reminder_minutes=1440,
            status=0
        )
        db.add(task)
        created += 1

    db.commit()
    logger.info(f"用户 {current_user.get('username')} 为交付 {request.delivery_id} 生成了 {created} 个回访计划")

    return {"code": 200, "message": f"成功生成 {created} 个回访计划", "data": {"created": created}}


@router.get("/list-by-contract/{contract_id}", response_model=dict)
def get_followup_plans_by_contract(
    contract_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    tasks = db.query(Task).filter(
        Task.related_type == "contract",
        Task.related_id == contract_id
    ).order_by(Task.due_date.asc()).all()

    return {
        "code": 200,
        "message": "success",
        "data": [t.to_dict() for t in tasks]
    }


@router.get("/list-by-customer/{customer_id}", response_model=dict)
def get_followup_plans_by_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    tasks = db.query(Task).filter(
        Task.related_type.in_(["contract", "delivery"]),
        Task.owner_id == current_user["id"]
    ).join(
        Contract, Task.related_id == Contract.id, isouter=True
    ).filter(
        Contract.customer_id == customer_id
    ).order_by(Task.due_date.asc()).all()

    return {
        "code": 200,
        "message": "success",
        "data": [t.to_dict() for t in tasks]
    }
