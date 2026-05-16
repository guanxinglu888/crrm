from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.v1.auth import get_current_user

router = APIRouter(prefix="/api/commission-rule", tags=["提成规则"])


@router.get("/list", response_model=dict)
def get_commission_rules(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取提成规则列表"""
    from app.models import CommissionRule
    rules = db.query(CommissionRule).order_by(CommissionRule.created_at.desc()).all()
    return {"code": 200, "message": "success", "data": [r.to_dict() for r in rules]}


@router.post("/", response_model=dict)
def create_commission_rule(
    name: str = Body(...),
    rule_type: str = Body(...),
    commission_value: float = Body(0),
    scope: str = Body("all"),
    product_ids: str = Body(""),
    customer_ids: str = Body(""),
    tiers: str = Body("[]"),
    status: int = Body(1),
    remark: str = Body(""),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建提成规则"""
    from app.models import CommissionRule
    rule = CommissionRule(
        name=name,
        rule_type=rule_type,
        commission_value=commission_value,
        scope=scope,
        product_ids=product_ids,
        customer_ids=customer_ids,
        tiers=tiers,
        status=status,
        remark=remark
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return {"code": 200, "message": "创建成功", "data": rule.to_dict()}


@router.put("/{rule_id}", response_model=dict)
def update_commission_rule(
    rule_id: int,
    data: dict = Body(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新提成规则"""
    from app.models import CommissionRule
    rule = db.query(CommissionRule).filter(CommissionRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    
    for key, value in data.items():
        if hasattr(rule, key) and key != 'id':
            setattr(rule, key, value)
    
    db.commit()
    db.refresh(rule)
    return {"code": 200, "message": "更新成功", "data": rule.to_dict()}


@router.delete("/{rule_id}", response_model=dict)
def delete_commission_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除提成规则"""
    from app.models import CommissionRule
    rule = db.query(CommissionRule).filter(CommissionRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    
    db.delete(rule)
    db.commit()
    return {"code": 200, "message": "删除成功"}
