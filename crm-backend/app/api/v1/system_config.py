"""
系统配置API
支持修改公司信息、打印配置等
"""

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.system_config import SystemConfig, DEFAULT_SYSTEM_CONFIGS
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/system-config", tags=["系统配置"])


class ConfigUpdate(BaseModel):
    config_value: str
    description: Optional[str] = None


@router.get("/list", summary="获取配置列表")
async def get_config_list(
    config_group: Optional[str] = Query(None, description="配置分组: company/print/system"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取系统配置列表"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限访问")

    query = db.query(SystemConfig)

    if config_group:
        query = query.filter(SystemConfig.config_group == config_group)

    configs = query.order_by(SystemConfig.config_group, SystemConfig.display_order).all()

    grouped = {}
    for config in configs:
        if config.config_group not in grouped:
            grouped[config.config_group] = []
        grouped[config.config_group].append(config.to_dict())

    return {
        "code": 200,
        "message": "success",
        "data": grouped,
        "total": len(configs)
    }


@router.get("/company/info", summary="获取公司信息（打印用）")
async def get_company_info(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取公司信息，用于打印等场景"""
    configs = db.query(SystemConfig).filter(
        SystemConfig.config_group == "company"
    ).all()

    company_info = {}
    for config in configs:
        company_info[config.config_key] = config.config_value

    return {
        "code": 200,
        "message": "success",
        "data": company_info
    }


@router.get("/groups/all", summary="获取所有配置分组")
async def get_all_groups(
    current_user: dict = Depends(get_current_user)
):
    """获取所有配置分组"""
    groups = [
        {"value": "company", "name": "公司信息", "icon": "OfficeBuilding", "description": "公司基本信息配置"},
        {"value": "print", "name": "打印配置", "icon": "Printer", "description": "合同和报价单打印相关配置"},
        {"value": "system", "name": "系统设置", "icon": "Setting", "description": "系统级别配置"},
    ]

    return {
        "code": 200,
        "message": "success",
        "data": groups
    }


@router.post("/batch-update", summary="批量更新配置")
async def batch_update_configs(
    configs: list,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """批量更新配置"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限修改")

    updated_count = 0
    for item in configs:
        config_key = item.get("config_key")
        config_value = item.get("config_value")

        if not config_key or config_value is None:
            continue

        config = db.query(SystemConfig).filter(
            SystemConfig.config_key == config_key
        ).first()

        if config:
            config.config_value = str(config_value)
            updated_count += 1

    db.commit()

    logger.info(f"用户 {current_user.get('username')} 批量更新了 {updated_count} 个系统配置")

    return {
        "code": 200,
        "message": f"成功更新 {updated_count} 个配置",
        "data": {"updated_count": updated_count}
    }


@router.post("/init-defaults", summary="初始化默认配置")
async def init_default_configs(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """初始化默认配置"""
    if current_user["role"] not in ["admin"]:
        raise HTTPException(status_code=403, detail="只有管理员可以初始化")

    existing_keys = {c.config_key for c in db.query(SystemConfig.config_key).all()}
    initialized = 0

    for config_data in DEFAULT_SYSTEM_CONFIGS:
        if config_data["config_key"] not in existing_keys:
            config = SystemConfig(**config_data)
            db.add(config)
            initialized += 1

    db.commit()

    logger.info(f"用户 {current_user.get('username')} 初始化了 {initialized} 个系统配置")

    return {
        "code": 200,
        "message": f"成功初始化 {initialized} 个配置",
        "data": {"initialized_count": initialized}
    }


@router.get("/export", summary="导出配置")
async def export_config(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """导出所有配置为JSON"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    configs = db.query(SystemConfig).all()
    export_data = {
        "version": "1.0",
        "export_time": str(datetime.now()),
        "configs": [c.to_dict() for c in configs]
    }

    return {
        "code": 200,
        "message": "success",
        "data": export_data
    }


@router.post("/import", summary="导入配置")
async def import_config(
    import_data: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """从JSON导入配置"""
    if current_user["role"] not in ["admin"]:
        raise HTTPException(status_code=403, detail="只有管理员可以导入配置")

    configs = import_data.get("configs", [])
    imported = 0
    updated = 0

    for config_data in configs:
        config_key = config_data.get("config_key")
        if not config_key:
            continue

        existing = db.query(SystemConfig).filter(
            SystemConfig.config_key == config_key
        ).first()

        if existing:
            if not existing.is_system:
                existing.config_value = config_data.get("config_value", existing.config_value)
                existing.config_name = config_data.get("config_name", existing.config_name)
                existing.description = config_data.get("description", existing.description)
                updated += 1
        else:
            new_config = SystemConfig(
                config_key=config_key,
                config_value=config_data.get("config_value", ""),
                config_type=config_data.get("config_type", "string"),
                config_name=config_data.get("config_name", ""),
                config_group=config_data.get("config_group", "general"),
                description=config_data.get("description", ""),
                is_system=0,
                display_order=config_data.get("display_order", 0)
            )
            db.add(new_config)
            imported += 1

    db.commit()

    logger.info(f"用户 {current_user.get('username')} 导入了 {imported} 个配置，更新了 {updated} 个配置")

    return {
        "code": 200,
        "message": f"成功导入 {imported} 个配置，更新 {updated} 个配置",
        "data": {"imported": imported, "updated": updated}
    }


@router.get("/{config_key}", summary="获取单个配置")
async def get_config(
    config_key: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取指定配置项"""
    config = db.query(SystemConfig).filter(
        SystemConfig.config_key == config_key
    ).first()

    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")

    return {
        "code": 200,
        "message": "success",
        "data": config.to_dict()
    }


@router.put("/{config_key}", summary="更新配置")
async def update_config(
    config_key: str,
    update_data: ConfigUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新配置"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限修改")

    config = db.query(SystemConfig).filter(
        SystemConfig.config_key == config_key
    ).first()

    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")

    config.config_value = update_data.config_value
    if update_data.description:
        config.description = update_data.description

    db.commit()

    logger.info(f"用户 {current_user.get('username')} 更新了系统配置: {config_key} = {update_data.config_value}")

    return {
        "code": 200,
        "message": "配置更新成功",
        "data": config.to_dict()
    }


def get_company_config(db: Session, key: str, default: str = "") -> str:
    """获取公司配置的工具函数"""
    config = db.query(SystemConfig).filter(
        SystemConfig.config_key == key
    ).first()
    return config.config_value if config else default


def get_print_config(db: Session, key: str, default: str = "") -> str:
    """获取打印配置的工具函数"""
    config = db.query(SystemConfig).filter(
        SystemConfig.config_key == key
    ).first()
    return config.config_value if config else default
