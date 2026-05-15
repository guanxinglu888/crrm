"""
审批流引擎模块 - 处理报价/合同的审批流程
"""
from sqlalchemy.orm import Session
from app.models import User
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ApprovalRule:
    """审批规则"""
    QUOTATION_RULES = [
        {"min_amount": 1000000, "max_amount": None, "approvers": ["销售总监", "总经理"], "reason": "金额>100万"},
        {"min_amount": 500000, "max_amount": 1000000, "approvers": ["销售经理", "销售总监"], "reason": "金额50-100万"},
        {"min_amount": 100000, "max_amount": 500000, "approvers": ["销售经理"], "reason": "金额>10万"},
        {"min_amount": 0, "max_amount": 100000, "approvers": [], "reason": "金额≤10万无需审批"},
    ]
    
    CONTRACT_RULES = [
        {"min_amount": 1000000, "max_amount": None, "approvers": ["销售总监", "总经理"], "reason": "金额>100万"},
        {"min_amount": 500000, "max_amount": 1000000, "approvers": ["销售经理", "销售总监"], "reason": "金额50-100万"},
        {"min_amount": 100000, "max_amount": 500000, "approvers": ["销售经理"], "reason": "金额>10万"},
        {"min_amount": 0, "max_amount": 100000, "approvers": [], "reason": "金额≤10万无需审批"},
    ]
    
    DISCOUNT_RULES = [
        {"min_discount": 20, "max_discount": None, "approvers": ["财务经理"], "reason": "折扣>20%需财务审批"},
    ]


def get_approver_id(db: Session, role: str) -> int | None:
    """获取指定角色的用户ID"""
    user = db.query(User).filter(
        User.role == role,
        User.status == 1
    ).first()
    return user.id if user else None


def check_quotation_approval(db: Session, amount: float, discount: float = 0) -> dict:
    """
    检查报价需要的审批节点
    返回: {"needs_approval": bool, "nodes": [...], "reasons": [...]}
    """
    nodes = []
    reasons = []
    
    amount_rules = ApprovalRule.QUOTATION_RULES
    for rule in amount_rules:
        if amount >= rule["min_amount"] and (rule["max_amount"] is None or amount < rule["max_amount"]):
            for approver_role in rule["approvers"]:
                approver_id = get_approver_id(db, approver_role)
                if approver_id:
                    nodes.append({
                        "approver_role": approver_role,
                        "approver_id": approver_id,
                        "level": len(nodes) + 1,
                        "status": "pending"
                    })
            reasons.append(rule["reason"])
            break
    
    discount_rules = ApprovalRule.DISCOUNT_RULES
    for rule in discount_rules:
        if discount >= rule["min_discount"] and (rule["max_discount"] is None or discount < rule["max_discount"]):
            for approver_role in rule["approvers"]:
                approver_id = get_approver_id(db, approver_role)
                if approver_id:
                    nodes.append({
                        "approver_role": approver_role,
                        "approver_id": approver_id,
                        "level": len(nodes) + 1,
                        "status": "pending"
                    })
            reasons.append(rule["reason"])
            break
    
    needs_approval = len(nodes) > 0
    logger.info("报价审批检查: 金额=%.2f, 折扣=%.1f%%, 需要审批=%s, 节点数=%d",
                amount, discount, needs_approval, len(nodes))
    
    return {
        "needs_approval": needs_approval,
        "nodes": nodes,
        "reasons": reasons,
        "node_count": len(nodes)
    }


def check_contract_approval(db: Session, amount: float, payment_terms: str = "standard") -> dict:
    """
    检查合同需要的审批节点
    返回: {"needs_approval": bool, "nodes": [...], "reasons": [...]}
    """
    nodes = []
    reasons = []
    
    amount_rules = ApprovalRule.CONTRACT_RULES
    for rule in amount_rules:
        if amount >= rule["min_amount"] and (rule["max_amount"] is None or amount < rule["max_amount"]):
            for approver_role in rule["approvers"]:
                approver_id = get_approver_id(db, approver_role)
                if approver_id:
                    nodes.append({
                        "approver_role": approver_role,
                        "approver_id": approver_id,
                        "level": len(nodes) + 1,
                        "status": "pending"
                    })
            reasons.append(rule["reason"])
            break
    
    if payment_terms and payment_terms != "standard":
        approver_id = get_approver_id(db, "finance")
        if approver_id:
            nodes.append({
                "approver_role": "财务经理",
                "approver_id": approver_id,
                "level": len(nodes) + 1,
                "status": "pending"
            })
        reasons.append("付款方式非标准")
    
    needs_approval = len(nodes) > 0
    logger.info("合同审批检查: 金额=%.2f, 付款方式=%s, 需要审批=%s, 节点数=%d",
                amount, payment_terms, needs_approval, len(nodes))
    
    return {
        "needs_approval": needs_approval,
        "nodes": nodes,
        "reasons": reasons,
        "node_count": len(nodes)
    }


def get_approval_status_display(status: str) -> str:
    """获取审批状态显示文本"""
    status_map = {
        "not_required": "无需审批",
        "pending": "待审批",
        "approved": "已通过",
        "rejected": "已拒绝"
    }
    return status_map.get(status, status)


def can_user_approve(user_role: str, approver_role: str) -> bool:
    """检查用户是否有权限审批"""
    if user_role == "admin":
        return True
    role_map = {
        "sales_manager": "销售经理",
        "sales_director": "销售总监",
        "general_manager": "总经理",
        "finance": "财务经理"
    }
    return role_map.get(user_role) == approver_role
