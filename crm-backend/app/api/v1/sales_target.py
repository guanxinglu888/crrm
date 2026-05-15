from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.sales_target import SalesTarget
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/sales-target", tags=["销售目标"])


class SalesTargetCreate(BaseModel):
    year: int
    month: Optional[int] = None
    user_id: Optional[int] = None
    target_amount: float = 0
    target_count: int = 0
    target_type: str = "sales"
    department: Optional[str] = None


@router.get("/list", response_model=dict)
def get_target_list(
    year: Optional[int] = None,
    month: Optional[int] = None,
    user_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(SalesTarget)

    if year:
        query = query.filter(SalesTarget.year == year)
    if month is not None:
        query = query.filter(SalesTarget.month == month)
    if user_id:
        query = query.filter(SalesTarget.user_id == user_id)

    if current_user["role"] == "sales":
        query = query.filter(SalesTarget.user_id == current_user["id"])

    items = query.order_by(SalesTarget.year.desc(), SalesTarget.month.desc()).all()
    return {"code": 200, "message": "success", "data": [i.to_dict() for i in items]}


@router.get("/stats", response_model=dict)
def get_target_stats(
    year: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if not year:
        year = datetime.now().year

    query = db.query(SalesTarget).filter(SalesTarget.year == year)
    if current_user["role"] == "sales":
        query = query.filter(SalesTarget.user_id == current_user["id"])

    items = query.all()
    total_target = sum(float(t.target_amount or 0) for t in items)
    total_achieved = sum(float(t.achieved_amount or 0) for t in items)
    completion_rate = (total_achieved / total_target * 100) if total_target else 0

    return {
        "code": 200,
        "message": "success",
        "data": {
            "year": year,
            "total_target": total_target,
            "total_achieved": total_achieved,
            "completion_rate": round(completion_rate, 2)
        }
    }


@router.get("/ranking", response_model=dict)
def get_target_ranking(
    year: Optional[int] = None,
    month: Optional[int] = None,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    if not year:
        year = datetime.now().year

    query = db.query(SalesTarget).filter(SalesTarget.year == year)
    if month is not None:
        query = query.filter(SalesTarget.month == month)

    items = query.order_by(SalesTarget.achieved_amount.desc()).limit(limit).all()
    return {"code": 200, "message": "success", "data": [i.to_dict() for i in items]}


@router.post("/", response_model=dict)
def create_target(
    target_data: SalesTargetCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    existing = db.query(SalesTarget).filter(
        SalesTarget.year == target_data.year,
        SalesTarget.month == (target_data.month or 0),
        SalesTarget.user_id == (target_data.user_id or current_user["id"])
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="目标已存在，请使用更新接口")

    target = SalesTarget(
        year=target_data.year,
        month=target_data.month or 0,
        user_id=target_data.user_id or current_user["id"],
        target_amount=target_data.target_amount,
        target_count=target_data.target_count,
        target_type=target_data.target_type,
        department=target_data.department
    )
    db.add(target)
    db.commit()
    db.refresh(target)
    logger.info(f"用户 {current_user.get('username')} 创建销售目标: {target_data.year}年{target_data.month or '年度'}")
    return {"code": 200, "message": "创建成功", "data": target.to_dict()}


@router.put("/{target_id}", response_model=dict)
def update_target(
    target_id: int,
    target_amount: Optional[float] = None,
    target_count: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    target = db.query(SalesTarget).filter(SalesTarget.id == target_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="目标不存在")

    if target_amount is not None:
        target.target_amount = target_amount
    if target_count is not None:
        target.target_count = target_count

    db.commit()
    db.refresh(target)
    return {"code": 200, "message": "更新成功", "data": target.to_dict()}


@router.post("/sync-achieved", response_model=dict)
def sync_achieved_amount(
    year: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    if not year:
        year = datetime.now().year

    from app.models import Contract
    month = datetime.now().month

    targets = db.query(SalesTarget).filter(SalesTarget.year == year).all()
    updated = 0

    for target in targets:
        query = db.query(Contract).filter(
            Contract.owner_id == target.user_id,
            func.year(Contract.create_time) == year
        )
        if target.month > 0:
            query = query.filter(func.month(Contract.create_time) == target.month)

        achieved = query.with_entities(func.sum(Contract.total_amount)).scalar() or 0
        target.achieved_amount = achieved
        target.achieved_count = query.count()
        updated += 1

    db.commit()
    logger.info(f"用户 {current_user.get('username')} 同步了 {updated} 个目标的完成数据")

    return {"code": 200, "message": f"成功同步 {updated} 个目标", "data": {"updated": updated}}
