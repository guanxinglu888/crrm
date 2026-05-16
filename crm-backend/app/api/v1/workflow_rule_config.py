from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from pydantic import BaseModel
from typing import Optional, List
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.workflow_config import WorkflowConfig

router = APIRouter(prefix="/api/workflow-config", tags=["工作流规则配置"])


class RuleConfigResponse(BaseModel):
    id: int
    config_key: str
    config_name: str
    config_value: Optional[dict] = None
    description: Optional[str] = None
    is_enabled: bool
    group_name: Optional[str] = None


class RuleConfigUpdate(BaseModel):
    config_value: Optional[dict] = None
    is_enabled: Optional[bool] = None
    config_name: Optional[str] = None
    description: Optional[str] = None


class GroupedRulesResponse(BaseModel):
    group_name: str
    rules: List[RuleConfigResponse]


@router.get("/suggestion-rules", response_model=dict)
def get_suggestion_rules(
    category: Optional[str] = Query(None, description="筛选分类"),
    group_name: Optional[str] = Query(None, description="筛选分组"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取所有建议规则配置（按分组返回）
    """
    query = db.query(WorkflowConfig).filter(
        WorkflowConfig.category == "suggestion"
    )

    if group_name:
        query = query.filter(WorkflowConfig.group_name == group_name)

    rules = query.order_by(WorkflowConfig.display_order).all()

    grouped = {}
    for rule in rules:
        group = rule.group_name or "未分组"
        if group not in grouped:
            grouped[group] = []
        grouped[group].append({
            "id": rule.id,
            "config_key": rule.config_key,
            "config_name": rule.config_name,
            "config_value": json.loads(rule.config_value) if rule.config_value else None,
            "description": rule.description,
            "is_enabled": rule.is_enabled,
            "group_name": rule.group_name,
            "display_order": rule.display_order
        })

    return {
        "code": 200,
        "message": "获取成功",
        "data": [{"group_name": k, "rules": v} for k, v in grouped.items()]
    }


@router.get("/rule/{config_key}", response_model=dict)
def get_rule_by_key(
    config_key: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    根据配置键获取规则详情
    """
    rule = db.query(WorkflowConfig).filter(
        WorkflowConfig.config_key == config_key
    ).first()

    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")

    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "id": rule.id,
            "config_key": rule.config_key,
            "config_name": rule.config_name,
            "config_value": json.loads(rule.config_value) if rule.config_value else None,
            "description": rule.description,
            "is_enabled": rule.is_enabled,
            "group_name": rule.group_name,
            "display_order": rule.display_order
        }
    }


@router.put("/rule/{config_key}", response_model=dict)
def update_rule(
    config_key: str,
    update_data: RuleConfigUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    更新规则配置
    """
    rule = db.query(WorkflowConfig).filter(
        WorkflowConfig.config_key == config_key
    ).first()

    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")

    if rule.is_system and not current_user.get("role") == "admin":
        raise HTTPException(status_code=403, detail="系统规则需要管理员权限修改")

    if update_data.config_value is not None:
        rule.config_value = json.dumps(update_data.config_value, ensure_ascii=False)
    if update_data.is_enabled is not None:
        rule.is_enabled = update_data.is_enabled
    if update_data.config_name is not None:
        rule.config_name = update_data.config_name
    if update_data.description is not None:
        rule.description = update_data.description

    db.commit()

    return {
        "code": 200,
        "message": "更新成功",
        "data": {
            "config_key": rule.config_key,
            "config_name": rule.config_name,
            "is_enabled": rule.is_enabled
        }
    }


@router.post("/init-default-rules", response_model=dict)
def init_default_rules(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    初始化默认规则配置（管理员使用）
    """
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="仅管理员可执行此操作")

    from scripts.init_workflow_rules import init_workflow_rules

    try:
        init_workflow_rules()
        return {
            "code": 200,
            "message": "默认规则初始化成功"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"初始化失败: {str(e)}")


@router.get("/rule-groups", response_model=dict)
def get_rule_groups(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取所有规则分组
    """
    groups = db.query(WorkflowConfig.group_name).filter(
        WorkflowConfig.category == "suggestion",
        WorkflowConfig.group_name.isnot(None)
    ).distinct().all()

    return {
        "code": 200,
        "message": "获取成功",
        "data": [g[0] for g in groups if g[0]]
    }
