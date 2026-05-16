from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Opportunity
from app.schemas import OpportunityCreate, OpportunityUpdate

router = APIRouter(prefix="/api/opportunity", tags=["商机管理"])


@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_opportunity_list(
    page: int = 1,
    size: int = 20,
    keyword: Optional[str] = None,
    stage: Optional[str] = None,
    status: Optional[int] = None,
    owner_id: Optional[int] = None,
    customer_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import or_
    query = db.query(Opportunity)

    if keyword:
        query = query.filter(
            or_(
                Opportunity.name.like(f"%{keyword}%"),
                Opportunity.product_info.like(f"%{keyword}%")
            )
        )
    if stage:
        query = query.filter(Opportunity.stage == stage)
    if status is not None:
        query = query.filter(Opportunity.status == status)
    if customer_id:
        query = query.filter(Opportunity.customer_id == customer_id)
    if current_user["role"] == "sales":
        query = query.filter(Opportunity.owner_id == current_user["id"])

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


@router.get("/stats", response_model=dict)
def get_opportunity_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import func

    query = db.query(Opportunity)
    if current_user["role"] == "sales":
        query = query.filter(Opportunity.owner_id == current_user["id"])

    total = query.count()
    in_progress = query.filter(Opportunity.status == 0).count()
    won = query.filter(Opportunity.status == 1).count()
    lost = query.filter(Opportunity.status == 2).count()

    total_amount = query.with_entities(func.sum(Opportunity.amount)).scalar() or 0
    won_amount = query.filter(Opportunity.status == 1).with_entities(func.sum(Opportunity.amount)).scalar() or 0

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "in_progress": in_progress,
            "won": won,
            "lost": lost,
            "total_amount": float(total_amount),
            "won_amount": float(won_amount)
        }
    }


@router.get("/funnel", response_model=dict)
def get_opportunity_funnel(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取商机漏斗数据（看板）"""
    from sqlalchemy import func

    query = db.query(Opportunity)
    if current_user["role"] == "sales":
        query = query.filter(Opportunity.owner_id == current_user["id"])

    funnel_data = []
    total_amount = 0
    stages = ["初步接触", "需求确认", "方案报价", "商务谈判", "赢单"]

    for stage in stages:
        stage_query = query.filter(Opportunity.stage == stage)
        count = stage_query.count()
        amount = stage_query.with_entities(func.sum(Opportunity.amount)).scalar() or 0
        total_amount += float(amount)

        funnel_data.append({
            "stage": stage,
            "count": count,
            "amount": float(amount)
        })

    return {
        "code": 200,
        "message": "success",
        "data": {
            "funnel": funnel_data,
            "total_amount": total_amount
        }
    }


@router.get("/kanban", response_model=dict)
def get_opportunity_kanban(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取商机看板数据"""
    from sqlalchemy import func

    query = db.query(Opportunity)
    if current_user["role"] == "sales":
        query = query.filter(Opportunity.owner_id == current_user["id"])

    stages = ["初步接触", "需求确认", "方案报价", "商务谈判", "赢单"]
    kanban_data = []

    for stage in stages:
        stage_query = query.filter(Opportunity.stage == stage)
        items = stage_query.all()
        
        kanban_data.append({
            "stage": stage,
            "count": len(items),
            "items": [item.to_dict() for item in items[:50]]
        })

    return {
        "code": 200,
        "message": "success",
        "data": kanban_data
    }


@router.post("/batch-assign", response_model=dict)
def batch_assign_opportunity(
    ids: list,
    owner_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    from app.models import User
    new_owner = db.query(User).filter(User.id == owner_id).first()
    if not new_owner:
        raise HTTPException(status_code=404, detail="用户不存在")

    updated = db.query(Opportunity).filter(Opportunity.id.in_(ids)).update(
        {Opportunity.owner_id: owner_id},
        synchronize_session=False
    )
    db.commit()
    return {"code": 200, "message": f"成功分配 {updated} 条商机", "data": {"count": updated}}


@router.post("/batch-transfer", response_model=dict)
def batch_transfer_opportunity(
    ids: list,
    new_owner_id: int,
    include_history: bool = False,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import User
    new_owner = db.query(User).filter(User.id == new_owner_id).first()
    if not new_owner:
        raise HTTPException(status_code=404, detail="用户不存在")

    updated = db.query(Opportunity).filter(Opportunity.id.in_(ids)).update(
        {Opportunity.owner_id: new_owner_id},
        synchronize_session=False
    )
    db.commit()
    return {"code": 200, "message": f"成功转移 {updated} 条商机", "data": {"count": updated}}


@router.get("/{opportunity_id}", response_model=dict)
def get_opportunity_detail(
    opportunity_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(status_code=404, detail="商机不存在")
    return {"code": 200, "message": "success", "data": opportunity.to_dict()}


@router.post("/", response_model=dict)
def create_opportunity(
    opportunity: OpportunityCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    new_opportunity = Opportunity(**opportunity.model_dump(), owner_id=current_user["id"])
    db.add(new_opportunity)
    db.commit()
    db.refresh(new_opportunity)
    return {"code": 200, "message": "创建成功", "data": new_opportunity.to_dict()}


@router.put("/{opportunity_id}", response_model=dict)
def update_opportunity(
    opportunity_id: int,
    opportunity: OpportunityUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not db_opportunity:
        raise HTTPException(status_code=404, detail="商机不存在")

    update_data = opportunity.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_opportunity, field, value)

    db.commit()
    db.refresh(db_opportunity)
    return {"code": 200, "message": "更新成功", "data": db_opportunity.to_dict()}


@router.delete("/{opportunity_id}", response_model=dict)
def delete_opportunity(
    opportunity_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not db_opportunity:
        raise HTTPException(status_code=404, detail="商机不存在")
    db.delete(db_opportunity)
    db.commit()
    return {"code": 200, "message": "删除成功"}


# 阶段推进顺序和成功率映射
STAGE_FLOW = [
    ("初步接触", 10),
    ("需求确认", 30),
    ("方案报价", 50),
    ("商务谈判", 70),
    ("赢单", 100),
]

STAGE_MAP = {stage: idx for idx, (stage, _) in enumerate(STAGE_FLOW)}


@router.post("/{opportunity_id}/advance", response_model=dict)
def advance_opportunity_stage(
    opportunity_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """推进商机到下一阶段"""
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(status_code=404, detail="商机不存在")

    current_stage = opportunity.stage or "初步接触"

    if current_stage == "赢单":
        raise HTTPException(status_code=400, detail="商机已是赢单状态，无法继续推进")

    next_idx = STAGE_MAP.get(current_stage, -1) + 1
    if next_idx >= len(STAGE_FLOW):
        raise HTTPException(status_code=400, detail="无法继续推进")

    new_stage, new_probability = STAGE_FLOW[next_idx]
    opportunity.stage = new_stage
    opportunity.probability = new_probability

    if new_stage == "赢单":
        opportunity.status = 1

    db.commit()
    db.refresh(opportunity)

    return {
        "code": 200,
        "message": f"商机已推进至【{new_stage}】",
        "data": opportunity.to_dict()
    }


@router.get("/{opportunity_id}/stage-history", response_model=dict)
def get_opportunity_stage_history(
    opportunity_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(status_code=404, detail="商机不存在")
    return {"code": 200, "message": "success", "data": {"total": 0, "items": []}}



