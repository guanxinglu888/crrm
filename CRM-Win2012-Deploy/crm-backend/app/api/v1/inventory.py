from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.inventory import ProductInventory
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/inventory", tags=["产品库存"])


class InventoryCreate(BaseModel):
    product_id: int
    warehouse: str
    location: Optional[str] = None
    quantity: int = 0
    safety_stock: int = 0
    unit_cost: float = 0


@router.get("/list", response_model=dict)
def get_inventory_list(
    page: int = 1,
    size: int = 20,
    product_id: Optional[int] = None,
    warehouse: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(ProductInventory)

    if product_id:
        query = query.filter(ProductInventory.product_id == product_id)
    if warehouse:
        query = query.filter(ProductInventory.warehouse == warehouse)

    total = query.count()
    items = query.order_by(ProductInventory.create_time.desc()).offset((page - 1) * size).limit(size).all()

    return {
        "code": 200,
        "message": "success",
        "data": {"total": total, "page": page, "size": size, "items": [i.to_dict() for i in items]}
    }


@router.get("/stats", response_model=dict)
def get_inventory_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    total_value = db.query(func.sum(ProductInventory.total_value)).scalar() or 0
    total_quantity = db.query(func.sum(ProductInventory.quantity)).scalar() or 0
    low_stock = db.query(ProductInventory).filter(
        ProductInventory.available_quantity <= ProductInventory.safety_stock
    ).count()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total_value": float(total_value),
            "total_quantity": total_quantity,
            "low_stock_count": low_stock
        }
    }


@router.get("/product/{product_id}", response_model=dict)
def get_product_inventory(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    items = db.query(ProductInventory).filter(ProductInventory.product_id == product_id).all()
    total_qty = sum(i.quantity or 0 for i in items)
    total_value = sum(float(i.total_value or 0) for i in items)
    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": [i.to_dict() for i in items],
            "total_quantity": total_qty,
            "total_value": total_value
        }
    }


@router.post("/", response_model=dict)
def create_inventory(
    inventory_data: InventoryCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    inventory = ProductInventory(
        product_id=inventory_data.product_id,
        warehouse=inventory_data.warehouse,
        location=inventory_data.location,
        quantity=inventory_data.quantity,
        available_quantity=inventory_data.quantity,
        reserved_quantity=0,
        safety_stock=inventory_data.safety_stock,
        unit_cost=inventory_data.unit_cost,
        total_value=inventory_data.quantity * inventory_data.unit_cost
    )
    db.add(inventory)
    db.commit()
    db.refresh(inventory)
    logger.info(f"用户 {current_user.get('username')} 添加库存: 产品{inventory_data.product_id}, 数量{inventory_data.quantity}")
    return {"code": 200, "message": "添加成功", "data": inventory.to_dict()}


@router.put("/{inventory_id}", response_model=dict)
def update_inventory(
    inventory_id: int,
    quantity: Optional[int] = None,
    reserved_quantity: Optional[int] = None,
    safety_stock: Optional[int] = None,
    unit_cost: Optional[float] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    inventory = db.query(ProductInventory).filter(ProductInventory.id == inventory_id).first()
    if not inventory:
        raise HTTPException(status_code=404, detail="库存记录不存在")

    if quantity is not None:
        inventory.quantity = quantity
        inventory.available_quantity = quantity - (inventory.reserved_quantity or 0)
    if reserved_quantity is not None:
        inventory.reserved_quantity = reserved_quantity
        inventory.available_quantity = (inventory.quantity or 0) - reserved_quantity
    if safety_stock is not None:
        inventory.safety_stock = safety_stock
    if unit_cost is not None:
        inventory.unit_cost = unit_cost
    inventory.total_value = (inventory.quantity or 0) * float(inventory.unit_cost or 0)

    db.commit()
    db.refresh(inventory)
    return {"code": 200, "message": "更新成功", "data": inventory.to_dict()}


@router.post("/{inventory_id}/in", response_model=dict)
def stock_in(
    inventory_id: int,
    quantity: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    inventory = db.query(ProductInventory).filter(ProductInventory.id == inventory_id).first()
    if not inventory:
        raise HTTPException(status_code=404, detail="库存记录不存在")

    inventory.quantity = (inventory.quantity or 0) + quantity
    inventory.available_quantity = (inventory.available_quantity or 0) + quantity
    inventory.total_value = inventory.quantity * float(inventory.unit_cost or 0)

    db.commit()
    db.refresh(inventory)
    logger.info(f"用户 {current_user.get('username')} 入库: {inventory_id}, 数量+{quantity}")
    return {"code": 200, "message": "入库成功", "data": inventory.to_dict()}


@router.post("/{inventory_id}/out", response_model=dict)
def stock_out(
    inventory_id: int,
    quantity: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    inventory = db.query(ProductInventory).filter(ProductInventory.id == inventory_id).first()
    if not inventory:
        raise HTTPException(status_code=404, detail="库存记录不存在")

    if inventory.available_quantity < quantity:
        raise HTTPException(status_code=400, detail="可用库存不足")

    inventory.quantity = (inventory.quantity or 0) - quantity
    inventory.available_quantity = (inventory.available_quantity or 0) - quantity
    inventory.total_value = inventory.quantity * float(inventory.unit_cost or 0)

    db.commit()
    db.refresh(inventory)
    logger.info(f"用户 {current_user.get('username')} 出库: {inventory_id}, 数量-{quantity}")
    return {"code": 200, "message": "出库成功", "data": inventory.to_dict()}


@router.get("/low-stock", response_model=dict)
def get_low_stock_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    items = db.query(ProductInventory).filter(
        ProductInventory.available_quantity <= ProductInventory.safety_stock
    ).all()
    return {"code": 200, "message": "success", "data": [i.to_dict() for i in items]}
