"""
编码规则管理API
支持自定义配置各种业务编码的生成规则
"""

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.code_rule import CodeRuleConfig, CodeSequence, DEFAULT_CODE_RULES
from app.services.code_generator import CodeGenerator, init_code_rules
from app.core.security import get_current_user
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/code-rules", tags=["编码规则管理"])


class CodeRuleCreate(BaseModel):
    business_type: str
    rule_name: str
    prefix: Optional[str] = ""
    date_format: Optional[str] = "YYYYMMDD"
    sequence_length: Optional[int] = 4
    suffix: Optional[str] = ""
    separator: Optional[str] = ""
    reset_type: Optional[str] = "yearly"
    description: Optional[str] = ""


class CodeRuleUpdate(BaseModel):
    rule_name: Optional[str] = None
    prefix: Optional[str] = None
    date_format: Optional[str] = None
    sequence_length: Optional[int] = None
    suffix: Optional[str] = None
    separator: Optional[str] = None
    reset_type: Optional[str] = None
    description: Optional[str] = None


@router.get("/list", summary="获取编码规则列表")
async def get_code_rules(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取所有编码规则"""
    try:
        rules = db.query(CodeRuleConfig).order_by(CodeRuleConfig.business_type).all()
        
        result = []
        for rule in rules:
            rule_dict = rule.to_dict()
            rule_dict["preview"] = ""
            result.append(rule_dict)
        
        total = len(result)
        start = (page - 1) * size
        end = start + size
        page_items = result[start:end]
        
        return {
            "code": 200,
            "message": "success",
            "data": {
                "items": page_items,
                "total": total,
                "page": page,
                "size": size
            }
        }
    except Exception:
        logger.error("获取编码规则列表失败", exc_info=True)
        return {
            "code": 500,
            "message": "获取编码规则列表失败，请稍后重试",
            "data": {"items": [], "total": 0, "page": page, "size": size}
        }


@router.get("/rule/{business_type}", summary="获取指定业务类型的编码规则")
async def get_rule(
    business_type: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取指定业务类型的编码规则"""
    rule = db.query(CodeRuleConfig).filter(
        CodeRuleConfig.business_type == business_type
    ).first()

    if not rule:
        raise HTTPException(status_code=404, detail="编码规则不存在")

    result = rule.to_dict()
    result["preview"] = CodeGenerator.preview(db, business_type)

    sequence = db.query(CodeSequence).filter(
        CodeSequence.business_type == business_type
    ).first()
    if sequence:
        result["current_sequence"] = sequence.current_sequence

    return {
        "code": 200,
        "message": "success",
        "data": result
    }


@router.put("/rule/{business_type}", summary="更新编码规则")
async def update_rule(
    business_type: str,
    update_data: CodeRuleUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新编码规则"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="只有管理员可以修改编码规则")

    rule = db.query(CodeRuleConfig).filter(
        CodeRuleConfig.business_type == business_type
    ).first()

    if not rule:
        raise HTTPException(status_code=404, detail="编码规则不存在")

    update_dict = update_data.dict(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(rule, key, value)

    db.commit()

    logger.info("用户 %s 更新了编码规则: %s", current_user.get('username'), business_type)

    return {
        "code": 200,
        "message": "编码规则更新成功",
        "data": rule.to_dict()
    }


@router.post("/init-defaults", summary="初始化默认编码规则")
async def init_defaults(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """初始化默认编码规则"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="只有管理员可以初始化编码规则")

    init_code_rules(db)

    return {
        "code": 200,
        "message": f"已初始化 {len(DEFAULT_CODE_RULES)} 个编码规则",
        "data": DEFAULT_CODE_RULES
    }


@router.post("/reset-sequence/{business_type}", summary="重置序号")
async def reset_sequence(
    business_type: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """重置指定业务类型的序号，从1重新开始"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="只有管理员可以重置序号")

    sequence = db.query(CodeSequence).filter(
        CodeSequence.business_type == business_type
    ).first()

    if sequence:
        sequence.current_sequence = 0
        db.commit()

    logger.info("用户 %s 重置了编码序号: %s", current_user.get('username'), business_type)

    return {
        "code": 200,
        "message": f"已重置 {business_type} 的序号"
    }


@router.get("/generate/{business_type}", summary="生成编码预览")
async def generate_preview(
    business_type: str,
    format_str: Optional[str] = Query(None, description="自定义格式"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """预览下一个将生成的编码"""
    preview = CodeGenerator.preview(db, business_type, format_str)

    return {
        "code": 200,
        "message": "success",
        "data": {
            "business_type": business_type,
            "preview": preview,
            "format": format_str or "默认规则"
        }
    }


@router.post("/test-format", summary="测试编码格式")
async def test_format(
    format_str: str = Query(..., description="编码格式，如: C{YYYY}{MM}{SEQ}"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """测试编码格式，返回3个示例"""
    samples = []
    for i in range(3):
        sample = CodeGenerator.preview(db, "test", format_str)
        samples.append(sample)

    return {
        "code": 200,
        "message": "success",
        "data": {
            "format": format_str,
            "samples": samples,
            "variables": {
                "{YYYY}": "4位年份 (2026)",
                "{YY}": "2位年份 (26)",
                "{MM}": "月份 (05)",
                "{DD}": "日期 (09)",
                "{HH}": "小时 (14)",
                "{SEQ}": "流水号 (0001)"
            }
        }
    }


@router.get("/business-types", summary="获取支持的业务类型")
async def get_business_types(
    current_user: dict = Depends(get_current_user)
):
    """获取所有支持的业务类型列表"""
    types = [
        {"value": "customer", "label": "客户", "prefix": "CU", "example": "CU202605090001"},
        {"value": "opportunity", "label": "商机", "prefix": "O", "example": "O202605090001"},
        {"value": "quotation", "label": "报价单", "prefix": "Q", "example": "Q202605090001"},
        {"value": "contract", "label": "合同", "prefix": "C", "example": "C202605090001"},
        {"value": "delivery", "label": "交付计划", "prefix": "D", "example": "D202605090001"},
        {"value": "follow_up", "label": "回访记录", "prefix": "F", "example": "F202605090001"},
        {"value": "renewal", "label": "续费记录", "prefix": "R", "example": "R202605090001"},
        {"value": "reminder", "label": "日程提醒", "prefix": "RM", "example": "RM202605090001"},
        {"value": "invoice", "label": "发票", "prefix": "INV", "example": "INV202605090001"},
        {"value": "payment", "label": "回款记录", "prefix": "P", "example": "P202605090001"},
    ]

    return {
        "code": 200,
        "message": "success",
        "data": types
    }
