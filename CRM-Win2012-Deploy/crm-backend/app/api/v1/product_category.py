from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import ProductCategory
from app.api.v1.auth import get_current_user

router = APIRouter(prefix="/api/product-category", tags=["产品分类"])


@router.get("/list", response_model=dict)
def get_category_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取产品分类树形列表"""
    categories = db.query(ProductCategory).filter(
        ProductCategory.parent_id.is_(None)
    ).order_by(ProductCategory.sort_order).all()
    
    def build_tree(items):
        result = []
        for item in items:
            cat_dict = item.to_dict()
            children = db.query(ProductCategory).filter(
                ProductCategory.parent_id == item.id
            ).order_by(ProductCategory.sort_order).all()
            if children:
                cat_dict['children'] = build_tree(children)
            product_count = 0
            from app.models import Product
            if hasattr(Product, 'category'):
                product_count = db.query(Product).filter(
                    Product.category == item.name
                ).count()
            cat_dict['product_count'] = product_count
            result.append(cat_dict)
        return result
    
    return {"code": 200, "message": "success", "data": build_tree(categories)}


@router.post("/", response_model=dict)
def create_category(
    name: str = Body(...),
    code: str = Body(""),
    parent_id: int = Body(None),
    sort_order: int = Body(0),
    description: str = Body(""),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建产品分类"""
    if not code:
        code = f"CAT{db.query(ProductCategory).count() + 1:04d}"
    
    existing = db.query(ProductCategory).filter(ProductCategory.code == code).first()
    if existing:
        raise HTTPException(status_code=400, detail="分类编码已存在")
    
    category = ProductCategory(
        name=name,
        code=code,
        parent_id=parent_id,
        sort_order=sort_order,
        description=description
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return {"code": 200, "message": "创建成功", "data": category.to_dict()}


@router.put("/{category_id}", response_model=dict)
def update_category(
    category_id: int,
    data: dict = Body(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新产品分类"""
    category = db.query(ProductCategory).filter(ProductCategory.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    for key, value in data.items():
        if hasattr(category, key) and key != 'id':
            setattr(category, key, value)
    
    db.commit()
    db.refresh(category)
    return {"code": 200, "message": "更新成功", "data": category.to_dict()}


@router.delete("/{category_id}", response_model=dict)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除产品分类"""
    category = db.query(ProductCategory).filter(ProductCategory.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    has_children = db.query(ProductCategory).filter(ProductCategory.parent_id == category_id).first()
    if has_children:
        raise HTTPException(status_code=400, detail="该分类下有子分类，无法删除")
    
    db.delete(category)
    db.commit()
    return {"code": 200, "message": "删除成功"}
