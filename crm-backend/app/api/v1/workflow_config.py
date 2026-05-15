"""
工作流配置管理API
允许用户自定义智能自动化规则的日期和参数
"""

from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.core.database import get_db
from app.models.workflow_config import (
    WorkflowConfig, DeliveryPhaseTemplate, FollowupTemplate,
    RenewalScheduleTemplate, PaymentPlanTemplate, ReminderTemplate,
    DEFAULT_WORKFLOW_CONFIGS, DEFAULT_DELIVERY_TEMPLATES,
    DEFAULT_FOLLOWUP_TEMPLATES, DEFAULT_RENEWAL_TEMPLATES,
    DEFAULT_PAYMENT_TEMPLATES, DEFAULT_REMINDER_TEMPLATES
)
from app.core.security import get_current_user
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/workflow-config", tags=["工作流配置"])


class WorkflowConfigUpdate(BaseModel):
    config_value: str
    description: Optional[str] = None


class WorkflowConfigResponse(BaseModel):
    id: int
    category: str
    config_key: str
    config_name: str
    config_value: Optional[str]
    value_type: str
    default_value: Optional[str]
    description: Optional[str]
    is_enabled: bool
    is_system: bool
    min_value: Optional[float]
    max_value: Optional[float]
    options: Optional[List[str]]
    display_order: int
    group_name: Optional[str]


@router.get("/configs", summary="获取工作流配置列表")
async def get_configs(
    category: Optional[str] = Query(None, description="配置分类"),
    is_enabled: Optional[bool] = Query(None, description="是否启用"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(WorkflowConfig)
    
    if category:
        query = query.filter(WorkflowConfig.category == category)
    if is_enabled is not None:
        query = query.filter(WorkflowConfig.is_enabled == is_enabled)
    
    configs = query.order_by(WorkflowConfig.category, WorkflowConfig.display_order).all()
    
    grouped = {}
    for config in configs:
        if config.category not in grouped:
            grouped[config.category] = []
        grouped[config.category].append(config.to_dict())
    
    return {
        "code": 200,
        "message": "success",
        "data": grouped,
        "total": len(configs)
    }


@router.get("/config/{config_key}", summary="获取单个配置")
async def get_config(
    config_key: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    config = db.query(WorkflowConfig).filter(
        WorkflowConfig.config_key == config_key
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    return {
        "code": 200,
        "message": "success",
        "data": config.to_dict()
    }


@router.put("/config/{config_key}", summary="更新配置")
async def update_config(
    config_key: str,
    update_data: WorkflowConfigUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    config = db.query(WorkflowConfig).filter(
        WorkflowConfig.config_key == config_key
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    config.config_value = update_data.config_value
    if update_data.description:
        config.description = update_data.description
    
    db.commit()
    
    logger.info(f"用户 {current_user.get('username')} 更新了工作流配置: {config_key} = {update_data.config_value}")
    
    return {
        "code": 200,
        "message": "配置更新成功",
        "data": config.to_dict()
    }


@router.post("/reset-defaults", summary="重置为默认配置")
async def reset_to_defaults(
    category: Optional[str] = Query(None, description="指定分类，不指定则重置全部"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if category:
        configs = db.query(WorkflowConfig).filter(
            WorkflowConfig.category == category
        ).all()
    else:
        configs = db.query(WorkflowConfig).all()
    
    count = 0
    for config in configs:
        config.config_value = config.default_value
    
    db.commit()
    
    logger.info(f"用户 {current_user.get('username')} 重置了 {len(configs)} 个工作流配置")
    
    return {
        "code": 200,
        "message": f"已重置 {len(configs)} 个配置为默认值",
        "data": {"count": len(configs)}
    }


@router.post("/init-defaults", summary="初始化默认配置")
async def init_default_configs(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    initialized = 0
    existing_keys = [c.config_key for c in db.query(WorkflowConfig.config_key).all()]
    
    for config_data in DEFAULT_WORKFLOW_CONFIGS:
        if config_data["config_key"] not in existing_keys:
            config = WorkflowConfig(**config_data)
            db.add(config)
            initialized += 1
    
    db.commit()
    
    logger.info(f"用户 {current_user.get('username')} 初始化了 {initialized} 个工作流配置")
    
    return {
        "code": 200,
        "message": f"已初始化 {initialized} 个配置",
        "data": {"count": initialized}
    }


@router.get("/delivery-templates", summary="获取交付阶段模板")
async def get_delivery_templates(
    template_category: Optional[str] = Query(None, description="模板分类"),
    is_active: Optional[bool] = Query(True, description="是否启用"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(DeliveryPhaseTemplate)
    
    if template_category:
        query = query.filter(DeliveryPhaseTemplate.template_category == template_category)
    if is_active is not None:
        query = query.filter(DeliveryPhaseTemplate.is_active == is_active)
    
    templates = query.order_by(DeliveryPhaseTemplate.usage_count.desc()).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [t.to_dict() for t in templates],
        "total": len(templates)
    }


@router.get("/followup-templates", summary="获取回访模板")
async def get_followup_templates(
    template_category: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(FollowupTemplate)
    
    if template_category:
        query = query.filter(FollowupTemplate.template_category == template_category)
    
    templates = query.order_by(FollowupTemplate.usage_count.desc()).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [t.to_dict() for t in templates],
        "total": len(templates)
    }


@router.get("/renewal-templates", summary="获取续费提醒模板")
async def get_renewal_templates(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    templates = db.query(RenewalScheduleTemplate).filter(
        RenewalScheduleTemplate.is_active == True
    ).order_by(RenewalScheduleTemplate.is_default.desc()).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [t.to_dict() for t in templates],
        "total": len(templates)
    }


@router.get("/payment-templates", summary="获取分期付款模板")
async def get_payment_templates(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    templates = db.query(PaymentPlanTemplate).filter(
        PaymentPlanTemplate.is_active == True
    ).order_by(PaymentPlanTemplate.is_default.desc()).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [t.to_dict() for t in templates],
        "total": len(templates)
    }


@router.get("/reminder-templates", summary="获取提醒模板")
async def get_reminder_templates(
    template_type: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(ReminderTemplate)
    
    if template_type:
        query = query.filter(ReminderTemplate.template_type == template_type)
    
    templates = query.filter(ReminderTemplate.is_active == True).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [t.to_dict() for t in templates],
        "total": len(templates)
    }


@router.get("/category-options", summary="获取配置分类选项")
async def get_category_options(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    categories = db.query(WorkflowConfig.category).distinct().all()
    
    category_info = {
        "delivery": {"name": "交付配置", "icon": "📦", "description": "合同交付相关的自动化配置"},
        "followup": {"name": "回访配置", "icon": "📞", "description": "客户回访计划的自动化配置"},
        "renewal": {"name": "续费配置", "icon": "🔄", "description": "合同续费提醒的自动化配置"},
        "payment": {"name": "付款配置", "icon": "💰", "description": "分期付款计划的自动化配置"},
        "reminder": {"name": "提醒配置", "icon": "⏰", "description": "逾期警告和预警的自动化配置"},
        "recommendation": {"name": "智能推荐", "icon": "🤖", "description": "AI智能推荐的配置"},
    }
    
    result = []
    for cat in categories:
        cat_name = cat[0]
        if cat_name in category_info:
            result.append({
                "value": cat_name,
                **category_info[cat_name]
            })
    
    return {
        "code": 200,
        "message": "success",
        "data": result
    }


@router.get("/effective-configs", summary="获取生效配置(用于工作流)")
async def get_effective_configs(
    categories: Optional[str] = Query(None, description="逗号分隔的分类列表"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(WorkflowConfig).filter(WorkflowConfig.is_enabled == True)
    
    if categories:
        cat_list = [c.strip() for c in categories.split(",")]
        query = query.filter(WorkflowConfig.category.in_(cat_list))
    
    configs = query.all()
    
    config_dict = {}
    for config in configs:
        config_dict[config.config_key] = config.to_dict()
    
    return {
        "code": 200,
        "message": "success",
        "data": config_dict
    }
