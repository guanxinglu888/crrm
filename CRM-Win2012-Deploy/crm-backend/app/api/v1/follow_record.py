from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Customer, FollowUp
from app.schemas import FollowRecordCreate, FollowRecordUpdate

router = APIRouter(prefix="/api/follow-record", tags=["客户跟进记录"])


@router.get("/list", response_model=dict)
def get_follow_records(
    page: int = 1, size: int = 20, customer_id: Optional[int] = None,
    next_follow_date: Optional[str] = None,
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    query = db.query(FollowUp)
    if customer_id:
        query = query.filter(FollowUp.customer_id == customer_id)
    if next_follow_date:
        escaped = next_follow_date.replace('%', '\\%').replace('_', '\\_')
        query = query.filter(FollowUp.next_follow_time.like(f"{escaped}%", escape='\\'))
    if current_user["role"] == "sales":
        query = query.filter(FollowUp.follow_person == current_user["id"])
    total = query.count()
    items = query.order_by(FollowUp.follow_time.desc()).offset((page - 1) * size).limit(size).all()
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}


@router.post("/", response_model=dict)
def create_follow_record(record: FollowRecordCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    new_record = FollowUp(**record.model_dump(), follow_person=current_user["id"])
    db.add(new_record)
    db.flush()

    customer = db.query(Customer).filter(Customer.id == record.customer_id).first()
    if customer:
        customer.last_follow_time = datetime.now()

    db.commit()
    db.refresh(new_record)
    return {"code": 200, "message": "创建成功", "data": new_record.to_dict()}


@router.put("/{record_id}", response_model=dict)
def update_follow_record(record_id: int, record: FollowRecordUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_record = db.query(FollowUp).filter(FollowUp.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="记录不存在")
    if current_user["role"] not in ["admin", "sales_manager"] and db_record.follow_person != current_user["id"]:
        raise HTTPException(status_code=403, detail="权限不足")
    update_data = record.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_record, field, value)
    db.commit()
    return {"code": 200, "message": "更新成功", "data": db_record.to_dict()}


@router.delete("/{record_id}", response_model=dict)
def delete_follow_record(record_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_record = db.query(FollowUp).filter(FollowUp.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="记录不存在")
    if current_user["role"] not in ["admin", "sales_manager"] and db_record.follow_person != current_user["id"]:
        raise HTTPException(status_code=403, detail="权限不足")
    db.delete(db_record)
    db.commit()
    return {"code": 200, "message": "删除成功"}
