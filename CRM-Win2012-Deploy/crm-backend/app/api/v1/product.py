from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Product
from app.schemas import ProductCreate, ProductUpdate

router = APIRouter(prefix="/api/product", tags=["产品管理"])


@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_product_list(
    page: int = 1, size: int = 20, keyword: Optional[str] = None,
    category: Optional[str] = None, status: Optional[int] = None,
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import or_
    query = db.query(Product)
    if keyword:
        escaped = keyword.replace('%', '\\%').replace('_', '\\_')
        query = query.filter(or_(Product.name.like(f"%{escaped}%", escape='\\'), Product.product_code.like(f"%{escaped}%", escape='\\')))
    if category:
        query = query.filter(Product.category == category)
    if status is not None:
        query = query.filter(Product.status == status)
    total = query.count()
    items = query.order_by(Product.create_time.desc()).offset((page - 1) * size).limit(size).all()
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}


@router.get("/{product_id}", response_model=dict)
def get_product_detail(product_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="产品不存在")
    return {"code": 200, "message": "success", "data": product.to_dict()}


@router.post("/", response_model=dict)
def create_product(product: ProductCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="权限不足，只有管理员可创建产品")
    new_product = Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return {"code": 200, "message": "创建成功", "data": new_product.to_dict()}


@router.put("/{product_id}", response_model=dict)
def update_product(product_id: int, product: ProductUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="权限不足，只有管理员可修改产品")
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="产品不存在")
    update_data = product.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)
    db.commit()
    db.refresh(db_product)
    return {"code": 200, "message": "更新成功", "data": db_product.to_dict()}


@router.delete("/{product_id}", response_model=dict)
def delete_product(product_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="权限不足，只有管理员可删除产品")
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="产品不存在")
    db.delete(db_product)
    db.commit()
    return {"code": 200, "message": "删除成功"}
