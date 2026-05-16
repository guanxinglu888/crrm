from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date, datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Delivery, DeliveryItem, FollowUp, Renewal, Contract
from app.schemas import DeliveryCreate, DeliveryUpdate, FollowUpCreate, FollowUpUpdate, RenewalCreate, RenewalUpdate, DeliveryItemCreate, DeliveryItemUpdate

delivery_router = APIRouter(prefix="/api/delivery", tags=["交付管理"])


@delivery_router.get("/", response_model=dict)
@delivery_router.get("/list", response_model=dict)
def get_delivery_list(
    page: int = 1, size: int = 20, keyword: Optional[str] = None,
    status: Optional[int] = None, db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(Delivery)
    if keyword:
        escaped = keyword.replace('%', '\\%').replace('_', '\\_')
        query = query.filter(Delivery.delivery_no.like(f"%{escaped}%", escape='\\'))
    if status is not None:
        query = query.filter(Delivery.status == status)
    if current_user["role"] == "sales":
        query = query.filter(Delivery.owner_id == current_user["id"])

    total = query.count()
    items = query.order_by(Delivery.create_time.desc()).offset((page - 1) * size).limit(size).all()
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}


@delivery_router.get("/stats", response_model=dict)
def get_delivery_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    base_query = db.query(Delivery)
    if current_user["role"] == "sales":
        base_query = base_query.filter(Delivery.owner_id == current_user["id"])

    total = base_query.count()
    pending = base_query.filter(Delivery.status == 0).count()
    in_progress = base_query.filter(Delivery.status == 1).count()
    completed = base_query.filter(Delivery.status == 2).count()
    accepted = base_query.filter(Delivery.status == 3).count()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "completed": completed,
            "accepted": accepted
        }
    }


@delivery_router.post("/", response_model=dict)
def create_delivery(delivery: DeliveryCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    import random
    delivery_no = delivery.delivery_no or f"D{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000, 9999)}"

    customer_id = delivery.customer_id
    if delivery.contract_id and not customer_id:
        contract = db.query(Contract).filter(Contract.id == delivery.contract_id).first()
        if contract:
            customer_id = contract.customer_id

    data = delivery.model_dump(exclude={'delivery_no', 'customer_id'})
    new_delivery = Delivery(**data, delivery_no=delivery_no, customer_id=customer_id, owner_id=current_user["id"])
    db.add(new_delivery)
    db.flush()
    db.commit()
    db.refresh(new_delivery)
    return {"code": 200, "message": "创建成功", "data": new_delivery.to_dict()}


@delivery_router.post("/{delivery_id}/accept", response_model=dict)
def accept_delivery(
    delivery_id: int,
    accept_data: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
    if not db_delivery:
        raise HTTPException(status_code=404, detail="交付记录不存在")

    accept_status = accept_data.get("accept_status", 1)
    if accept_status not in [1, 2]:
        raise HTTPException(status_code=400, detail="验收状态无效: 1-通过 2-未通过")

    db_delivery.accept_status = accept_status
    db_delivery.accept_date = date.today()

    if accept_status == 1:
        db_delivery.status = 3

    db.commit()
    db.refresh(db_delivery)
    return {"code": 200, "message": "验收操作成功", "data": db_delivery.to_dict()}


# ========== 交付明细管理 ==========

@delivery_router.get("/{delivery_id}/items", response_model=dict)
def get_delivery_items(
    delivery_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    items = db.query(DeliveryItem).filter(DeliveryItem.delivery_id == delivery_id).all()
    return {"code": 200, "message": "success", "data": [item.to_dict() for item in items]}


@delivery_router.post("/{delivery_id}/item", response_model=dict)
def create_delivery_item(
    delivery_id: int,
    item: DeliveryItemCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
    if not delivery:
        raise HTTPException(status_code=404, detail="交付记录不存在")

    new_item = DeliveryItem(
        delivery_id=delivery_id,
        product_id=item.product_id,
        product_name=item.product_name,
        quantity=item.quantity,
        delivered_quantity=item.delivered_quantity,
        remark=item.remark
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return {"code": 200, "message": "创建成功", "data": new_item.to_dict()}


@delivery_router.put("/item/{item_id}", response_model=dict)
def update_delivery_item(
    item_id: int,
    item: DeliveryItemUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_item = db.query(DeliveryItem).filter(DeliveryItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="交付明细不存在")
    update_data = item.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    db.commit()
    db.refresh(db_item)
    return {"code": 200, "message": "更新成功", "data": db_item.to_dict()}


@delivery_router.delete("/item/{item_id}", response_model=dict)
def delete_delivery_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_item = db.query(DeliveryItem).filter(DeliveryItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="交付明细不存在")
    db.delete(db_item)
    db.commit()
    return {"code": 200, "message": "删除成功"}


@delivery_router.get("/{delivery_id}", response_model=dict)
def get_delivery_detail(
    delivery_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
    if not delivery:
        raise HTTPException(status_code=404, detail="交付记录不存在")

    result = delivery.to_dict()
    items = db.query(DeliveryItem).filter(DeliveryItem.delivery_id == delivery_id).all()
    result["items"] = [item.to_dict() for item in items]
    return {"code": 200, "message": "success", "data": result}


@delivery_router.put("/{delivery_id}", response_model=dict)
def update_delivery(delivery_id: int, delivery: DeliveryUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
    if not db_delivery:
        raise HTTPException(status_code=404, detail="交付记录不存在")
    update_data = delivery.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_delivery, field, value)
    db.commit()
    db.refresh(db_delivery)
    return {"code": 200, "message": "更新成功", "data": db_delivery.to_dict()}


@delivery_router.delete("/{delivery_id}", response_model=dict)
def delete_delivery(delivery_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
    if not db_delivery:
        raise HTTPException(status_code=404, detail="交付记录不存在")
    db.query(DeliveryItem).filter(DeliveryItem.delivery_id == delivery_id).delete()
    db.delete(db_delivery)
    db.commit()
    return {"code": 200, "message": "删除成功"}


# 回访路由
followup_router = APIRouter(prefix="/api/follow-up", tags=["客户回访"])


@followup_router.get("/list", response_model=dict)
def get_followup_list(
    page: int = 1, size: int = 20, customer_id: Optional[int] = None,
    status: Optional[int] = None, db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(FollowUp)
    if customer_id:
        query = query.filter(FollowUp.customer_id == customer_id)
    if status is not None:
        query = query.filter(FollowUp.status == status)
    total = query.count()
    items = query.order_by(FollowUp.follow_time.desc()).offset((page - 1) * size).limit(size).all()
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}


@followup_router.post("/", response_model=dict)
def create_followup(followup: FollowUpCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    new_followup = FollowUp(**followup.model_dump(), follow_person=current_user["id"])
    db.add(new_followup)
    db.commit()
    db.refresh(new_followup)
    return {"code": 200, "message": "创建成功", "data": new_followup.to_dict()}


@followup_router.put("/{followup_id}", response_model=dict)
def update_followup(followup_id: int, followup: FollowUpUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_followup = db.query(FollowUp).filter(FollowUp.id == followup_id).first()
    if not db_followup:
        raise HTTPException(status_code=404, detail="回访记录不存在")
    update_data = followup.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_followup, field, value)
    db.commit()
    db.refresh(db_followup)
    return {"code": 200, "message": "更新成功", "data": db_followup.to_dict()}


@followup_router.delete("/{followup_id}", response_model=dict)
def delete_followup(followup_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_followup = db.query(FollowUp).filter(FollowUp.id == followup_id).first()
    if not db_followup:
        raise HTTPException(status_code=404, detail="回访记录不存在")
    db.delete(db_followup)
    db.commit()
    return {"code": 200, "message": "删除成功"}


# 续费路由
renewal_router = APIRouter(prefix="/api/renewal", tags=["续费管理"])


@renewal_router.get("/list", response_model=dict)
def get_renewal_list(
    page: int = 1, size: int = 20, status: Optional[int] = None,
    contract_id: Optional[int] = None,
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    query = db.query(Renewal)
    if status is not None:
        query = query.filter(Renewal.status == status)
    if contract_id:
        query = query.filter(Renewal.contract_id == contract_id)
    if current_user["role"] == "sales":
        query = query.filter(Renewal.owner_id == current_user["id"])
    total = query.count()
    items = query.order_by(Renewal.create_time.desc()).offset((page - 1) * size).limit(size).all()
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}


@renewal_router.post("/", response_model=dict)
def create_renewal(renewal: RenewalCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    new_renewal = Renewal(**renewal.model_dump(), owner_id=current_user["id"])
    db.add(new_renewal)
    db.commit()
    db.refresh(new_renewal)
    return {"code": 200, "message": "创建成功", "data": new_renewal.to_dict()}


@renewal_router.post("/{renewal_id}/to-contract", response_model=dict)
def renewal_to_contract(
    renewal_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_renewal = db.query(Renewal).filter(Renewal.id == renewal_id).first()
    if not db_renewal:
        raise HTTPException(status_code=404, detail="续费记录不存在")

    import random
    contract = Contract(
        contract_no=f"C{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000, 9999)}",
        contract_name=f"续费合同-{db_renewal.renewal_contract_no or ''}",
        customer_id=db_renewal.customer_id,
        contract_type="服务",
        total_amount=db_renewal.renewal_amount,
        start_date=db_renewal.renewal_start_date,
        end_date=db_renewal.renewal_end_date,
        status=0,
        owner_id=current_user["id"],
        remark=f"由续费记录自动创建，原合同ID: {db_renewal.contract_id}"
    )
    db.add(contract)

    db_renewal.status = 2

    db.commit()
    db.refresh(contract)
    return {"code": 200, "message": "续费转合同成功", "data": contract.to_dict()}


@renewal_router.put("/{renewal_id}", response_model=dict)
def update_renewal(renewal_id: int, renewal: RenewalUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_renewal = db.query(Renewal).filter(Renewal.id == renewal_id).first()
    if not db_renewal:
        raise HTTPException(status_code=404, detail="续费记录不存在")
    update_data = renewal.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_renewal, field, value)
    db.commit()
    db.refresh(db_renewal)
    return {"code": 200, "message": "更新成功", "data": db_renewal.to_dict()}


@renewal_router.delete("/{renewal_id}", response_model=dict)
def delete_renewal(renewal_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_renewal = db.query(Renewal).filter(Renewal.id == renewal_id).first()
    if not db_renewal:
        raise HTTPException(status_code=404, detail="续费记录不存在")
    db.delete(db_renewal)
    db.commit()
    return {"code": 200, "message": "删除成功"}
