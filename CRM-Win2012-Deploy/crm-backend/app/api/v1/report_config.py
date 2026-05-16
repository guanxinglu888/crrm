"""
报表自定义配置API
支持查询条件、表格字段、表单弹窗配置的增删改查
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime

from app.core.database import get_db
from app.models.report_config import ReportConfig, DEFAULT_REPORT_CONFIGS
from app.api.v1.auth import get_current_user

router = APIRouter(prefix="/api/report-config", tags=["报表配置"])


# 请求模型
class SearchFieldItem(BaseModel):
    field: str = Field(..., description="字段名")
    label: str = Field(..., description="显示标签")
    type: str = Field(default="input", description="组件类型: input/select/date/daterange/number")
    placeholder: Optional[str] = Field(None, description="占位符")
    width: Optional[int] = Field(150, description="宽度")
    options: Optional[List] = Field(None, description="选项列表（select类型）")
    visible: bool = Field(True, description="是否可见")


class TableColumnItem(BaseModel):
    prop: str = Field(..., description="属性名")
    label: str = Field(..., description="列标题")
    width: Optional[int] = Field(None, description="固定宽度")
    min_width: Optional[int] = Field(None, description="最小宽度")
    sortable: bool = Field(False, description="是否可排序")
    fixed: Optional[str] = Field(None, description="固定列: left/right")
    visible: bool = Field(True, description="是否显示")
    show_overflow_tooltip: bool = Field(False, description="溢出提示")
    tag_type: Optional[str] = Field(None, description="标签类型映射")
    formatter: Optional[str] = Field(None, description="格式化函数名")


class FormFieldItem(BaseModel):
    field: str = Field(..., description="字段名")
    label: str = Field(..., description="标签")
    type: str = Field(default="input", description="组件类型: input/select/textarea/date/number/radio/checkbox")
    span: int = Field(24, description="栅格占位数")
    required: bool = Field(False, description="是否必填")
    rules: Optional[List[dict]] = Field(None, description="验证规则")
    options: Optional[List] = Field(None, description="选项列表")
    placeholder: Optional[str] = Field(None, description="占位符")
    rows: Optional[int] = Field(None, description="文本域行数")
    visible: bool = Field(True, description="是否可见")


class ReportConfigCreate(BaseModel):
    config_name: str = Field(..., description="配置名称")
    config_code: str = Field(..., description="配置编码")
    module_type: str = Field(..., description="模块类型")
    config_type: str = Field(default="custom", description="配置类型")
    search_fields: Optional[List[SearchFieldItem]] = Field(None, description="查询条件配置")
    table_columns: Optional[List[TableColumnItem]] = Field(None, description="表格列配置")
    form_fields: Optional[List[FormFieldItem]] = Field(None, description="表单字段配置")
    is_default: int = Field(0, description="是否默认")
    description: Optional[str] = Field(None, description="描述")


class ReportConfigUpdate(BaseModel):
    config_name: Optional[str] = Field(None, description="配置名称")
    search_fields: Optional[List[SearchFieldItem]] = Field(None, description="查询条件配置")
    table_columns: Optional[List[TableColumnItem]] = Field(None, description="表格列配置")
    form_fields: Optional[List[FormFieldItem]] = Field(None, description="表单字段配置")
    is_default: Optional[int] = Field(None, description="是否默认")
    is_active: Optional[int] = Field(None, description="是否启用")
    description: Optional[str] = Field(None, description="描述")


@router.get("/list")
async def list_configs(
    module_type: Optional[str] = Query(None, description="模块类型筛选"),
    is_active: Optional[int] = Query(None, description="是否启用"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取报表配置列表"""
    query = db.query(ReportConfig)
    
    if module_type:
        query = query.filter(ReportConfig.module_type == module_type)
    if is_active is not None:
        query = query.filter(ReportConfig.is_active == is_active)
    
    total = query.count()
    items = query.order_by(ReportConfig.is_default.desc(), ReportConfig.create_time.desc())\
        .offset((page - 1) * size).limit(size).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": [item.to_dict() for item in items],
            "total": total,
            "page": page,
            "size": size
        }
    }


@router.get("/{config_id}")
async def get_config(
    config_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取单个配置详情"""
    config = db.query(ReportConfig).filter(ReportConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    return {
        "code": 200,
        "message": "success",
        "data": config.to_dict()
    }


@router.get("/code/{config_code}")
async def get_config_by_code(
    config_code: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """根据配置编码获取配置"""
    config = db.query(ReportConfig).filter(
        and_(
            ReportConfig.config_code == config_code,
            ReportConfig.is_active == 1
        )
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="配置不存在或已禁用")
    
    return {
        "code": 200,
        "message": "success",
        "data": config.to_dict()
    }


@router.get("/module/{module_type}/default")
async def get_module_default_config(
    module_type: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取模块默认配置"""
    config = db.query(ReportConfig).filter(
        and_(
            ReportConfig.module_type == module_type,
            ReportConfig.is_default == 1,
            ReportConfig.is_active == 1
        )
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="该模块暂无默认配置")
    
    return {
        "code": 200,
        "message": "success",
        "data": config.to_dict()
    }


@router.post("")
async def create_config(
    body: ReportConfigCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建报表配置"""
    # 检查编码唯一性
    existing = db.query(ReportConfig).filter(ReportConfig.config_code == body.config_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="配置编码已存在")
    
    # 如果设为默认，取消其他默认
    if body.is_default == 1:
        db.query(ReportConfig).filter(
            and_(
                ReportConfig.module_type == body.module_type,
                ReportConfig.is_default == 1
            )
        ).update({"is_default": 0})
    
    config = ReportConfig(
        config_name=body.config_name,
        config_code=body.config_code,
        module_type=body.module_type,
        config_type=body.config_type,
        search_fields=[item.model_dump() for item in (body.search_fields or [])],
        table_columns=[item.model_dump() for item in (body.table_columns or [])],
        form_fields=[item.model_dump() for item in (body.form_fields or [])],
        is_default=body.is_default,
        is_active=1,
        description=body.description,
        created_by=current_user.get("user_id"),
        updated_by=current_user.get("user_id")
    )
    
    db.add(config)
    db.commit()
    db.refresh(config)
    
    return {
        "code": 200,
        "message": "创建成功",
        "data": config.to_dict()
    }


@router.put("/{config_id}")
async def update_config(
    config_id: int,
    body: ReportConfigUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新报表配置"""
    config = db.query(ReportConfig).filter(ReportConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    update_data = body.model_dump(exclude_unset=True)
    
    # 处理JSON字段
    if "search_fields" in update_data and update_data["search_fields"]:
        update_data["search_fields"] = [item.model_dump() for item in update_data["search_fields"]]
    if "table_columns" in update_data and update_data["table_columns"]:
        update_data["table_columns"] = [item.model_dump() for item in update_data["table_columns"]]
    if "form_fields" in update_data and update_data["form_fields"]:
        update_data["form_fields"] = [item.model_dump() for item in update_data["form_fields"]]
    
    # 如果设为默认，取消其他默认
    if update_data.get("is_default") == 1:
        db.query(ReportConfig).filter(
            and_(
                ReportConfig.module_type == config.module_type,
                ReportConfig.is_default == 1,
                ReportConfig.id != config_id
            )
        ).update({"is_default": 0})
    
    update_data["updated_by"] = current_user.get("user_id")
    
    for key, value in update_data.items():
        setattr(config, key, value)
    
    db.commit()
    db.refresh(config)
    
    return {
        "code": 200,
        "message": "更新成功",
        "data": config.to_dict()
    }


@router.delete("/{config_id}")
async def delete_config(
    config_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除报表配置"""
    config = db.query(ReportConfig).filter(ReportConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    # 不允许删除系统默认配置
    if config.config_type == "system" and config.is_default == 1:
        raise HTTPException(status_code=400, detail="不能删除系统默认配置")
    
    db.delete(config)
    db.commit()
    
    return {
        "code": 200,
        "message": "删除成功"
    }


@router.put("/{config_id}/set-default")
async def set_as_default(
    config_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """设置为默认配置"""
    config = db.query(ReportConfig).filter(ReportConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    # 取消该模块其他默认配置
    db.query(ReportConfig).filter(
        and_(
            ReportConfig.module_type == config.module_type,
            ReportConfig.is_default == 1,
            ReportConfig.id != config_id
        )
    ).update({"is_default": 0})
    
    # 设置当前为默认
    config.is_default = 1
    config.updated_by = current_user.get("user_id")
    db.commit()
    
    return {
        "code": 200,
        "message": "已设置为默认配置"
    }


@router.post("/init-defaults")
async def init_default_configs(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """初始化默认配置（仅用于首次部署）"""
    count = 0
    for default_cfg in DEFAULT_REPORT_CONFIGS:
        existing = db.query(ReportConfig).filter(
            ReportConfig.config_code == default_cfg["config_code"]
        ).first()
        
        if not existing:
            config = ReportConfig(**default_cfg)
            db.add(config)
            count += 1
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"成功初始化 {count} 个默认配置"
    }
