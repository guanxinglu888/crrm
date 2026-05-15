"""
通用字段配置CRUD操作 - 支持多模块
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.customer_field_config import CustomerFieldConfig


def get_field_config(db: Session, id: int) -> Optional[CustomerFieldConfig]:
    """获取单个字段配置"""
    return db.query(CustomerFieldConfig).filter(CustomerFieldConfig.id == id).first()


def get_field_config_by_key(db: Session, field_key: str, module_type: str = "customer") -> Optional[CustomerFieldConfig]:
    """根据字段标识和模块类型获取配置"""
    return db.query(CustomerFieldConfig).filter(
        CustomerFieldConfig.field_key == field_key,
        CustomerFieldConfig.module_type == module_type
    ).first()


def get_field_config_list(db: Session, module_type: str = None, skip: int = 0, limit: int = 100) -> List[CustomerFieldConfig]:
    """获取字段配置列表，支持按模块类型过滤"""
    query = db.query(CustomerFieldConfig)
    if module_type:
        query = query.filter(CustomerFieldConfig.module_type == module_type)
    return query.offset(skip).limit(limit).all()


def get_visible_fields(db: Session, module_type: str = "customer") -> List[CustomerFieldConfig]:
    """获取指定模块的可见字段（按顺序排序）"""
    return db.query(CustomerFieldConfig).filter(
        CustomerFieldConfig.is_visible == True,
        CustomerFieldConfig.module_type == module_type
    ).order_by(CustomerFieldConfig.field_order.asc()).all()


def get_searchable_fields(db: Session, module_type: str = "customer") -> List[CustomerFieldConfig]:
    """获取指定模块的可搜索字段"""
    return db.query(CustomerFieldConfig).filter(
        CustomerFieldConfig.is_searchable == True,
        CustomerFieldConfig.module_type == module_type
    ).order_by(CustomerFieldConfig.field_order.asc()).all()


def create_field_config(db: Session, field_data: dict) -> CustomerFieldConfig:
    """创建字段配置"""
    field = CustomerFieldConfig(**field_data)
    db.add(field)
    db.commit()
    db.refresh(field)
    return field


def update_field_config(db: Session, id: int, field_data: dict) -> Optional[CustomerFieldConfig]:
    """更新字段配置"""
    field = get_field_config(db, id)
    if field:
        for key, value in field_data.items():
            setattr(field, key, value)
        db.commit()
        db.refresh(field)
    return field


def delete_field_config(db: Session, id: int) -> bool:
    """删除字段配置"""
    field = get_field_config(db, id)
    if field:
        db.delete(field)
        db.commit()
        return True
    return False


def get_module_fields(db: Session, module_type: str) -> List[CustomerFieldConfig]:
    """获取指定模块的所有字段"""
    return db.query(CustomerFieldConfig).filter(
        CustomerFieldConfig.module_type == module_type
    ).order_by(CustomerFieldConfig.field_order.asc()).all()


customer_field_config_crud = type('CustomerFieldConfigCRUD', (), {
    'get': staticmethod(get_field_config),
    'get_by_field_key': staticmethod(get_field_config_by_key),
    'get_multi': staticmethod(get_field_config_list),
    'get_visible_fields': staticmethod(get_visible_fields),
    'get_searchable_fields': staticmethod(get_searchable_fields),
    'get_module_fields': staticmethod(get_module_fields),
    'create': staticmethod(create_field_config),
    'update': staticmethod(update_field_config),
    'remove': staticmethod(delete_field_config)
})()
