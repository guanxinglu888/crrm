"""
通用字段配置API - 支持多模块
支持字段的增删改查、排序、导入导出
"""

from fastapi import APIRouter, Depends, HTTPException, Request, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.customer_field_config import CustomerFieldConfig, DEFAULT_CUSTOMER_FIELDS, MODULE_DEFAULT_FIELDS
from app.crud.crud_customer_field_config import customer_field_config_crud
import json
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/customer-field-config", tags=["字段配置"])


# ============ Pydantic Schema ============

class FieldConfigBase(BaseModel):
    field_key: str = Field(..., max_length=50, description="字段标识(英文)")
    field_name: str = Field(..., max_length=100, description="字段显示名称(中文)")
    field_type: str = Field(default="string", description="字段类型")
    field_width: int = Field(default=120, ge=50, le=500, description="列宽")
    field_order: int = Field(default=0, description="显示顺序")
    is_visible: bool = Field(default=True, description="是否显示")
    is_required: bool = Field(default=False, description="是否必填")
    is_searchable: bool = Field(default=False, description="是否可搜索")
    is_sortable: bool = Field(default=True, description="是否可排序")
    default_value: Optional[str] = Field(None, max_length=200, description="默认值")
    placeholder: Optional[str] = Field(None, max_length=100, description="占位符")
    options: Optional[List[str]] = Field(default=[], description="下拉选项")
    validation_rule: Optional[str] = Field(None, max_length=200, description="验证规则")
    help_text: Optional[str] = Field(None, max_length=200, description="字段说明")
    width_class: str = Field(default="medium", description="表单宽度")
    is_system: bool = Field(default=False, description="是否系统字段")


class FieldConfigCreate(FieldConfigBase):
    pass


class FieldConfigUpdate(BaseModel):
    field_name: Optional[str] = Field(None, max_length=100)
    field_type: Optional[str] = None
    field_width: Optional[int] = Field(None, ge=50, le=500)
    field_order: Optional[int] = None
    is_visible: Optional[bool] = None
    is_required: Optional[bool] = None
    is_searchable: Optional[bool] = None
    is_sortable: Optional[bool] = None
    default_value: Optional[str] = Field(None, max_length=200)
    placeholder: Optional[str] = Field(None, max_length=100)
    options: Optional[List[str]] = None
    validation_rule: Optional[str] = Field(None, max_length=200)
    help_text: Optional[str] = Field(None, max_length=200)
    width_class: Optional[str] = None


class FieldConfigResponse(BaseModel):
    id: int
    field_key: str
    field_name: str
    field_type: str
    field_width: int
    field_order: int
    is_visible: bool
    is_required: bool
    is_searchable: bool
    is_sortable: bool
    default_value: Optional[str]
    placeholder: Optional[str]
    options: List[str]
    validation_rule: Optional[str]
    help_text: Optional[str]
    width_class: str
    is_system: bool
    created_at: Optional[str]
    updated_at: Optional[str]

    class Config:
        from_attributes = True


class ExportData(BaseModel):
    """导出数据结构"""
    export_time: str
    version: str = "1.0"
    fields: List[dict]


class ImportData(BaseModel):
    """导入数据结构"""
    version: str
    fields: List[FieldConfigBase]


# ============ API Endpoints ============

@router.get("/list", response_model=dict)
def get_field_config_list(
    module_type: str = Query("customer", description="模块类型: customer/sea_customer/lead/opportunity/quotation/contract/delivery/follow_up/renewal/ticket"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取字段配置列表（按显示顺序排序）
    如果该模块无字段配置，则自动初始化默认配置
    """
    try:
        fields = db.query(CustomerFieldConfig).filter(
            CustomerFieldConfig.module_type == module_type
        ).order_by(CustomerFieldConfig.field_order.asc()).all()

        # 自动初始化：如果该模块无字段配置，则创建默认配置
        if len(fields) == 0:
            logger.info(f"模块 {module_type} 无字段配置，开始自动初始化...")
            default_fields = MODULE_DEFAULT_FIELDS.get(module_type, DEFAULT_CUSTOMER_FIELDS)
            for field_data in default_fields:
                field_data_copy = field_data.copy()
                field_data_copy['module_type'] = module_type
                field = CustomerFieldConfig(**field_data_copy)
                db.add(field)
            db.commit()

            # 重新查询
            fields = db.query(CustomerFieldConfig).filter(
                CustomerFieldConfig.module_type == module_type
            ).order_by(CustomerFieldConfig.field_order.asc()).all()

            logger.info(f"模块 {module_type} 自动初始化完成，共 {len(fields)} 个字段")

        return {
            "code": 200,
            "data": {
                "list": [f.to_dict() for f in fields],
                "total": len(fields)
            },
            "message": "查询成功"
        }
    except Exception as e:
        logger.error(f"获取字段配置列表失败: {str(e)}")
        return {
            "code": 500,
            "data": None,
            "message": f"获取列表失败: {str(e)}"
        }


@router.get("/{field_id}", response_model=dict)
def get_field_config_detail(
    field_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取字段配置详情
    """
    field = customer_field_config_crud.get(db, id=field_id)
    if not field:
        return {
            "code": 404,
            "data": None,
            "message": "字段配置不存在"
        }
    
    return {
        "code": 200,
        "data": field.to_dict(),
        "message": "查询成功"
    }


@router.post("/", response_model=dict)
def create_field_config(
    field_data: FieldConfigCreate,
    module_type: str = Query("customer", description="模块类型"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    创建字段配置
    """
    # 检查字段标识是否已存在（同模块内）
    existing = db.query(CustomerFieldConfig).filter(
        CustomerFieldConfig.field_key == field_data.field_key,
        CustomerFieldConfig.module_type == module_type
    ).first()
    
    if existing:
        return {
            "code": 400,
            "data": None,
            "message": f"字段标识 '{field_data.field_key}' 在当前模块已存在"
        }
    
    try:
        field_dict = field_data.model_dump()
        field_dict['module_type'] = module_type
        field_dict['options'] = json.dumps(field_dict['options']) if field_dict['options'] else None
        
        field = customer_field_config_crud.create(db, obj_in=field_dict)
        
        logger.info(f"用户 {current_user.get('username')} 创建字段配置: {field.field_key} (模块: {module_type})")
        
        return {
            "code": 200,
            "data": field.to_dict(),
            "message": "创建成功"
        }
    except Exception as e:
        logger.error(f"创建字段配置失败: {str(e)}")
        return {
            "code": 500,
            "data": None,
            "message": f"创建失败: {str(e)}"
        }


@router.put("/{field_id}", response_model=dict)
def update_field_config(
    field_id: int,
    field_data: FieldConfigUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    更新字段配置
    """
    field = customer_field_config_crud.get(db, id=field_id)
    if not field:
        return {
            "code": 404,
            "data": None,
            "message": "字段配置不存在"
        }
    
    try:
        update_data = field_data.model_dump(exclude_unset=True)
        if 'options' in update_data:
            update_data['options'] = json.dumps(update_data['options']) if update_data['options'] else None
        
        updated_field = customer_field_config_crud.update(db, field.id, update_data)
        
        logger.info(f"用户 {current_user.get('username')} 更新字段配置: {field.field_key}")
        
        return {
            "code": 200,
            "data": updated_field.to_dict(),
            "message": "更新成功"
        }
    except Exception as e:
        logger.error(f"更新字段配置失败: {str(e)}")
        return {
            "code": 500,
            "data": None,
            "message": f"更新失败: {str(e)}"
        }


@router.delete("/{field_id}", response_model=dict)
def delete_field_config(
    field_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    删除字段配置（系统字段不允许删除）
    """
    field = customer_field_config_crud.get(db, id=field_id)
    if not field:
        return {
            "code": 404,
            "data": None,
            "message": "字段配置不存在"
        }
    
    if field.is_system:
        return {
            "code": 403,
            "data": None,
            "message": "系统字段不允许删除"
        }
    
    try:
        customer_field_config_crud.remove(db, id=field_id)
        
        logger.info(f"用户 {current_user.get('username')} 删除字段配置: {field.field_key}")
        
        return {
            "code": 200,
            "data": None,
            "message": "删除成功"
        }
    except Exception as e:
        logger.error(f"删除字段配置失败: {str(e)}")
        return {
            "code": 500,
            "data": None,
            "message": f"删除失败: {str(e)}"
        }


@router.post("/batch-update-order", response_model=dict)
def batch_update_field_order(
    order_list: List[dict],  # [{id: int, field_order: int}, ...]
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    批量更新字段顺序
    """
    try:
        for item in order_list:
            field = customer_field_config_crud.get(db, id=item['id'])
            if field:
                field.field_order = item['field_order']
        
        db.commit()
        
        logger.info(f"用户 {current_user.get('username')} 批量更新字段顺序")
        
        return {
            "code": 200,
            "data": None,
            "message": "排序更新成功"
        }
    except Exception as e:
        db.rollback()
        logger.error(f"批量更新字段顺序失败: {str(e)}")
        return {
            "code": 500,
            "data": None,
            "message": f"排序更新失败: {str(e)}"
        }


@router.post("/batch-update-visible", response_model=dict)
def batch_update_field_visible(
    visible_list: List[dict],  # [{id: int, is_visible: bool}, ...]
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    批量更新字段可见性
    """
    try:
        for item in visible_list:
            field = customer_field_config_crud.get(db, id=item['id'])
            if field:
                field.is_visible = item['is_visible']
        
        db.commit()
        
        logger.info(f"用户 {current_user.get('username')} 批量更新字段可见性")
        
        return {
            "code": 200,
            "data": None,
            "message": "可见性更新成功"
        }
    except Exception as e:
        db.rollback()
        logger.error(f"批量更新字段可见性失败: {str(e)}")
        return {
            "code": 500,
            "data": None,
            "message": f"可见性更新失败: {str(e)}"
        }


@router.post("/reset", response_model=dict)
def reset_field_config(
    module_type: str = Query("customer", description="模块类型"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    重置指定模块的字段配置为默认
    """
    try:
        # 删除该模块的所有字段
        db.query(CustomerFieldConfig).filter(
            CustomerFieldConfig.module_type == module_type
        ).delete()
        
        # 重新创建默认字段
        default_fields = MODULE_DEFAULT_FIELDS.get(module_type, DEFAULT_CUSTOMER_FIELDS)
        for field_data in default_fields:
            field_data_copy = field_data.copy()
            field_data_copy['module_type'] = module_type
            field = CustomerFieldConfig(**field_data_copy)
            db.add(field)
        
        db.commit()
        
        logger.info(f"用户 {current_user.get('username')} 重置 {module_type} 模块字段配置")
        
        return {
            "code": 200,
            "data": None,
            "message": f"{module_type} 模块重置成功"
        }
    except Exception as e:
        db.rollback()
        logger.error(f"重置字段配置失败: {str(e)}")
        return {
            "code": 500,
            "data": None,
            "message": f"重置失败: {str(e)}"
        }


@router.get("/export/json", response_model=dict)
def export_field_config_json(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    导出字段配置为JSON格式
    """
    try:
        fields = customer_field_config_crud.get_multi(
            db=db,
            order_by=[CustomerFieldConfig.field_order.asc()]
        )
        
        export_data = {
            "export_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "version": "1.0",
            "fields": [f.to_dict() for f in fields]
        }
        
        logger.info(f"用户 {current_user.get('username')} 导出字段配置")
        
        return {
            "code": 200,
            "data": export_data,
            "message": "导出成功"
        }
    except Exception as e:
        logger.error(f"导出字段配置失败: {str(e)}")
        return {
            "code": 500,
            "data": None,
            "message": f"导出失败: {str(e)}"
        }


@router.post("/import/json", response_model=dict)
def import_field_config_json(
    import_data: ImportData,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    从JSON导入字段配置
    """
    try:
        imported_count = 0
        error_list = []
        
        for field_dict in import_data.fields:
            # 检查字段标识是否存在
            existing = db.query(CustomerFieldConfig).filter(
                CustomerFieldConfig.field_key == field_dict.field_key
            ).first()
            
            if existing:
                # 更新现有字段
                update_data = field_dict.model_dump(exclude={'field_key', 'is_system'})
                update_data['options'] = json.dumps(update_data['options']) if update_data['options'] else None
                customer_field_config_crud.update(db, db_obj=existing, obj_in=update_data)
            else:
                # 创建新字段
                field_data = field_dict.model_dump()
                field_data['options'] = json.dumps(field_data['options']) if field_data['options'] else None
                field_data['is_system'] = False  # 导入的字段默认为自己添加
                customer_field_config_crud.create(db, obj_in=field_data)
            
            imported_count += 1
        
        logger.info(f"用户 {current_user.get('username')} 导入字段配置: {imported_count}个字段")
        
        return {
            "code": 200,
            "data": {
                "imported": imported_count,
                "errors": error_list
            },
            "message": f"导入成功: {imported_count}个字段"
        }
    except Exception as e:
        logger.error(f"导入字段配置失败: {str(e)}")
        return {
            "code": 500,
            "data": None,
            "message": f"导入失败: {str(e)}"
        }


@router.post("/init-default", response_model=dict)
def init_default_fields(
    module_type: str = Query("customer", description="模块类型"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    初始化指定模块的默认字段配置（如果该模块无字段配置）
    """
    try:
        existing_count = db.query(CustomerFieldConfig).filter(
            CustomerFieldConfig.module_type == module_type
        ).count()
        
        if existing_count > 0:
            return {
                "code": 400,
                "data": {"count": existing_count},
                "message": f"{module_type} 模块字段配置已存在，无需初始化"
            }
        
        # 创建默认字段
        default_fields = MODULE_DEFAULT_FIELDS.get(module_type, DEFAULT_CUSTOMER_FIELDS)
        for field_data in default_fields:
            field_data_copy = field_data.copy()
            field_data_copy['module_type'] = module_type
            if 'options' in field_data_copy and isinstance(field_data_copy['options'], list):
                field_data_copy['options'] = json.dumps(field_data_copy['options'])
            customer_field_config_crud.create(db, obj_in=field_data_copy)
        
        logger.info(f"用户 {current_user.get('username')} 初始化 {module_type} 模块默认字段配置")
        
        return {
            "code": 200,
            "data": {"count": len(default_fields)},
            "message": f"成功初始化 {module_type} 模块 {len(default_fields)} 个默认字段"
        }
    except Exception as e:
        logger.error(f"初始化默认字段配置失败: {str(e)}")
        return {
            "code": 500,
            "data": None,
            "message": f"初始化失败: {str(e)}"
        }
