from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_user
from app.services.workflow_rule_engine import get_suggestion, WorkflowRuleEngine

router = APIRouter(prefix="/api/workflow", tags=["智能流程推荐"])


class SuggestionResponse(BaseModel):
    has_suggestion: bool
    current_status: Optional[str] = None
    current_status_code: Optional[str] = None
    next_action: Optional[str] = None
    action_type: Optional[str] = None
    action_label: Optional[str] = None
    action_icon: Optional[str] = None
    action_url: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    quick_actions: Optional[list] = None
    tips: Optional[list] = None
    context: Optional[dict] = None


@router.get("/suggest-next", response_model=dict)
def suggest_next_action(
    entity_type: str = Query(..., description="实体类型: customer/opportunity/quotation/contract"),
    entity_id: int = Query(..., description="实体ID"),
    status: Optional[str] = Query(None, description="当前状态（部分实体需要）"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取实体的下一步建议操作

    根据实体类型和当前状态，返回系统推荐的下一步操作建议。

    Args:
        entity_type: 实体类型 (customer/opportunity/quotation/contract)
        entity_id: 实体ID
        status: 当前状态（客户状态0-3，商机组-阶段名，报价单状态字符串，合同状态0-3）

    Returns:
        {
            "has_suggestion": true/false,
            "current_status": "当前状态描述",
            "next_action": "建议的下一步操作",
            "action_type": "操作类型标识",
            "action_label": "操作按钮文本",
            "action_icon": "操作图标",
            "action_url": "跳转路径",
            "description": "操作描述",
            "priority": "优先级 high/medium/low/critical",
            "quick_actions": ["快速操作列表"],
            "tips": ["提示信息列表"],
            "context": {关联的商机/合同等上下文信息}
        }
    """
    logger = __import__('logging').getLogger(__name__)

    logger.info(f"[智能推荐] 获取建议 - 类型:{entity_type}, ID:{entity_id}, 状态:{status}")

    try:
        result = get_suggestion(db, entity_type, entity_id, status)

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        return {
            "code": 200,
            "message": "获取建议成功",
            "data": result
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[智能推荐] 获取建议失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取建议失败: {str(e)}")


@router.get("/customer/{customer_id}/suggestion", response_model=dict)
def get_customer_suggestion(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取指定客户的下一步建议

    快捷接口，直接根据客户ID获取建议，无需传入状态参数。
    系统会自动查询客户当前状态并返回建议。
    """
    logger = __import__('logging').getLogger(__name__)

    try:
        from app.models import Customer

        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(status_code=404, detail="客户不存在")

        result = get_suggestion(db, "customer", customer_id, customer.status)

        return {
            "code": 200,
            "message": "获取客户建议成功",
            "data": result
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[智能推荐] 获取客户建议失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取建议失败: {str(e)}")


@router.get("/opportunity/{opportunity_id}/suggestion", response_model=dict)
def get_opportunity_suggestion(
    opportunity_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取指定商机的下一步建议
    """
    logger = __import__('logging').getLogger(__name__)

    try:
        from app.models import Opportunity

        opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
        if not opportunity:
            raise HTTPException(status_code=404, detail="商机不存在")

        result = get_suggestion(db, "opportunity", opportunity_id, opportunity.stage)

        return {
            "code": 200,
            "message": "获取商机建议成功",
            "data": result
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[智能推荐] 获取商机建议失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取建议失败: {str(e)}")


@router.post("/quick-action", response_model=dict)
def execute_quick_action(
    action_type: str,
    entity_type: str,
    entity_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    执行快速操作

    根据建议卡片中的快速操作按钮执行相应操作。

    Args:
        action_type: 操作类型 (follow/call/create_opportunity/create_quotation等)
        entity_type: 实体类型
        entity_id: 实体ID
    """
    logger = __import__('logging').getLogger(__name__)

    logger.info(f"[快速操作] 执行 - 类型:{action_type}, 实体:{entity_type}, ID:{entity_id}")

    try:
        result = {"action_type": action_type, "entity_type": entity_type, "entity_id": entity_id}

        if action_type == "follow":
            result["redirect_url"] = f"/follow-up?{entity_type}_id={entity_id}&action=create"

        elif action_type == "call":
            from app.models import Customer
            customer = db.query(Customer).filter(Customer.id == entity_id).first()
            if customer and customer.phone:
                result["phone"] = customer.phone
                result["action"] = "call"
            else:
                raise HTTPException(status_code=400, detail="该客户没有登记电话号码")

        elif action_type == "create_opportunity":
            result["redirect_url"] = f"/opportunity?customer_id={entity_id}&action=create"

        elif action_type == "create_quotation":
            result["redirect_url"] = f"/quotation?customer_id={entity_id}&action=create"

        elif action_type == "create_contract":
            result["redirect_url"] = f"/contract?customer_id={entity_id}&action=create"

        elif action_type == "create_delivery":
            result["redirect_url"] = f"/delivery?customer_id={entity_id}&action=create"

        else:
            raise HTTPException(status_code=400, detail=f"不支持的操作类型: {action_type}")

        return {
            "code": 200,
            "message": "操作准备完成",
            "data": result
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[快速操作] 执行失败: {e}")
        raise HTTPException(status_code=500, detail=f"操作执行失败: {str(e)}")
