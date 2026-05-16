"""
智能工作流规则引擎
根据客户/商机等实体的当前状态，自动计算并返回下一步建议操作
"""
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class WorkflowRuleEngine:
    """
    工作流规则引擎

    根据实体的当前状态，从workflow_config表读取规则配置，
    计算并返回下一步应该执行的操作建议
    """

    # 默认规则定义（当数据库无配置时使用）
    DEFAULT_RULES = {
        "customer": {
            0: {
                "next_action": "领取客户",
                "action_type": "claim",
                "action_label": "领取",
                "action_icon": "📥",
                "description": "从公海领取客户，开启跟进流程",
                "priority": "high",
                "quick_actions": ["follow", "call"]
            },
            1: {
                "next_action": "创建商机",
                "action_type": "create_opportunity",
                "action_label": "创建商机",
                "action_icon": "🏆",
                "description": "创建商机，开始销售漏斗推进",
                "priority": "high",
                "quick_actions": ["follow", "call", "create_opportunity"]
            },
            2: {
                "next_action": "创建交付计划",
                "action_type": "create_delivery",
                "action_label": "创建交付",
                "action_icon": "🚚",
                "description": "客户已成交，创建交付计划开始售后服务",
                "priority": "medium",
                "quick_actions": ["follow", "create_delivery"]
            },
            3: {
                "next_action": "激活客户",
                "action_type": "activate",
                "action_label": "激活客户",
                "action_icon": "🔄",
                "description": "客户已流失，尝试重新激活或回收公海",
                "priority": "low",
                "quick_actions": ["follow", "call"]
            }
        },
        "opportunity": {
            "需求确认": {
                "next_action": "创建报价",
                "action_type": "create_quotation",
                "action_label": "创建报价",
                "action_icon": "📋",
                "description": "需求已确认，创建报价方案发送给客户",
                "priority": "high",
                "quick_actions": ["create_quotation", "follow"]
            },
            "方案报价": {
                "next_action": "跟进报价状态",
                "action_type": "check_quotation",
                "action_label": "跟进报价",
                "action_icon": "📞",
                "description": "报价已发送，跟进客户确认情况",
                "priority": "high",
                "quick_actions": ["follow", "call"]
            },
            "谈判审核": {
                "next_action": "创建合同",
                "action_type": "create_contract",
                "action_label": "创建合同",
                "action_icon": "📝",
                "description": "谈判完成，准备签署合同",
                "priority": "high",
                "quick_actions": ["create_contract", "follow"]
            },
            "赢单": {
                "next_action": "创建合同",
                "action_type": "create_contract",
                "action_label": "创建合同",
                "action_icon": "🎉",
                "description": "恭喜赢单！请尽快创建正式合同",
                "priority": "critical",
                "quick_actions": ["create_contract", "follow"]
            },
            "输单": {
                "next_action": "分析输单原因",
                "action_type": "analyze_loss",
                "action_label": "记录分析",
                "action_icon": "📊",
                "description": "记录输单原因，为后续改进提供参考",
                "priority": "low",
                "quick_actions": ["follow"]
            }
        },
        "quotation": {
            "draft": {
                "next_action": "发送报价",
                "action_type": "send_quotation",
                "action_label": "发送报价",
                "action_icon": "📤",
                "description": "报价单已起草，发送给客户确认",
                "priority": "high",
                "quick_actions": ["send_quotation", "follow"]
            },
            "sent": {
                "next_action": "跟进报价",
                "action_type": "follow_quotation",
                "action_label": "跟进报价",
                "action_icon": "📞",
                "description": "等待客户确认报价，及时跟进",
                "priority": "high",
                "quick_actions": ["follow", "call"]
            },
            "accepted": {
                "next_action": "创建合同",
                "action_type": "create_contract",
                "action_label": "创建合同",
                "action_icon": "📝",
                "description": "报价已接受，转化为正式合同",
                "priority": "critical",
                "quick_actions": ["create_contract"]
            },
            "rejected": {
                "next_action": "调整报价",
                "action_type": "adjust_quotation",
                "action_label": "调整报价",
                "action_icon": "✏️",
                "description": "报价被拒绝，了解原因并调整方案",
                "priority": "medium",
                "quick_actions": ["follow", "call"]
            },
            "expired": {
                "next_action": "重新报价",
                "action_type": "recreate_quotation",
                "action_label": "重新报价",
                "action_icon": "🔄",
                "description": "报价已过期，需要重新生成报价单",
                "priority": "medium",
                "quick_actions": ["create_quotation"]
            }
        },
        "contract": {
            0: {
                "next_action": "提交审批",
                "action_type": "submit_approval",
                "action_label": "提交审批",
                "action_icon": "📤",
                "description": "合同草稿已创建，提交审批流程",
                "priority": "high",
                "quick_actions": ["submit_approval", "follow"]
            },
            1: {
                "next_action": "跟进回款",
                "action_type": "track_payment",
                "action_label": "跟进回款",
                "action_icon": "💰",
                "description": "合同执行中，跟进回款进度",
                "priority": "high",
                "quick_actions": ["follow", "create_reminder"]
            },
            2: {
                "next_action": "发起续费",
                "action_type": "start_renewal",
                "action_label": "发起续费",
                "action_icon": "🔄",
                "description": "合同已完成，发起续费流程",
                "priority": "medium",
                "quick_actions": ["start_renewal", "follow"]
            },
            3: {
                "next_action": "处理终止",
                "action_type": "handle_termination",
                "action_label": "处理终止",
                "action_icon": "⚠️",
                "description": "合同已终止，完成后续处理",
                "priority": "low",
                "quick_actions": ["follow"]
            }
        }
    }

    def __init__(self, db: Session):
        self.db = db
        self._config_cache: Dict[str, Any] = {}

    def _get_config_value(self, config_key: str) -> Optional[Any]:
        """从数据库获取配置值，带缓存"""
        if config_key in self._config_cache:
            return self._config_cache[config_key]

        try:
            from app.models import WorkflowConfig
            config = self.db.query(WorkflowConfig).filter(
                WorkflowConfig.config_key == config_key,
                WorkflowConfig.is_enabled == True
            ).first()

            if config and config.config_value:
                import json
                value = json.loads(config.config_value)
                self._config_cache[config_key] = value
                return value
        except Exception as e:
            logger.warning(f"获取配置失败 {config_key}: {e}")

        return None

    def _get_customer_status_label(self, status: int) -> str:
        """获取客户状态标签"""
        labels = {
            0: "公海客户",
            1: "私有客户",
            2: "已成交客户",
            3: "已流失客户"
        }
        return labels.get(status, f"未知状态({status})")

    def _get_customer_context(self, customer_id: int) -> Dict[str, Any]:
        """获取客户的上下文信息（关联的商机、合同等）"""
        context = {
            "has_opportunity": False,
            "has_contract": False,
            "has_quotation": False,
            "last_follow_days": None,
            "opportunity_count": 0,
            "contract_count": 0,
            "total_contract_amount": 0
        }

        try:
            from app.models import Opportunity, Contract, FollowUp
            from sqlalchemy import func

            opp_count = self.db.query(func.count(Opportunity.id)).filter(
                Opportunity.customer_id == customer_id
            ).scalar() or 0
            context["has_opportunity"] = opp_count > 0
            context["opportunity_count"] = opp_count

            contract_count = self.db.query(func.count(Contract.id)).filter(
                Contract.customer_id == customer_id
            ).scalar() or 0
            context["has_contract"] = contract_count > 0
            context["contract_count"] = contract_count

            last_follow = self.db.query(FollowUp).filter(
                FollowUp.customer_id == customer_id
            ).order_by(FollowUp.follow_time.desc()).first()

            if last_follow and last_follow.follow_time:
                days = (datetime.now() - last_follow.follow_time).days
                context["last_follow_days"] = days

        except Exception as e:
            logger.warning(f"获取客户上下文失败 {customer_id}: {e}")

        return context

    def _get_opportunity_context(self, opportunity_id: int) -> Dict[str, Any]:
        """获取商机的上下文信息"""
        context = {
            "has_quotation": False,
            "has_contract": False,
            "days_in_stage": None
        }

        try:
            from app.models import Quotation, Contract
            from sqlalchemy import func

            quo_count = self.db.query(func.count(Quotation.id)).filter(
                Quotation.opportunity_id == opportunity_id
            ).scalar() or 0
            context["has_quotation"] = quo_count > 0

            con_count = self.db.query(func.count(Contract.id)).filter(
                Contract.opportunity_id == opportunity_id
            ).scalar() or 0
            context["has_contract"] = con_count > 0

        except Exception as e:
            logger.warning(f"获取商机上下文失败 {opportunity_id}: {e}")

        return context

    def _generate_tips(self, entity_type: str, status: Any, context: Dict[str, Any]) -> List[str]:
        """根据上下文生成提示信息"""
        tips = []

        if entity_type == "customer":
            last_follow_days = context.get("last_follow_days")
            if last_follow_days and last_follow_days > 7:
                tips.append(f"⚠️ 客户已{last_follow_days}天未跟进，存在流失风险")

            if last_follow_days and last_follow_days > 30:
                tips.append("🚨 超过30天未跟进，建议立即联系或回收公海")

            if status == 1 and context.get("opportunity_count", 0) == 0:
                tips.append("💡 建议创建商机，开始销售漏斗推进")

            if status == 1 and context.get("has_opportunity"):
                tips.append(f"📊 该客户已有{context['opportunity_count']}个商机")

        elif entity_type == "opportunity":
            if status == "方案报价":
                if not context.get("has_quotation"):
                    tips.append("📋 建议同时创建报价单，提高赢单率")
                else:
                    tips.append("✅ 已创建报价单，等待客户确认")

            if status == "赢单" and not context.get("has_contract"):
                tips.append("🎉 恭喜赢单！请尽快创建正式合同")

        return tips

    def get_customer_suggestion(self, customer_id: int, status: int) -> Dict[str, Any]:
        """获取客户的建议"""
        context = self._get_customer_context(customer_id)
        status_label = self._get_customer_status_label(status)

        default_rule = self.DEFAULT_RULES["customer"].get(status, {})
        if not default_rule:
            return {
                "current_status": status_label,
                "current_status_code": status,
                "has_suggestion": False
            }

        action_type = default_rule.get("action_type")
        action_url = self._build_action_url(action_type, customer_id)
        tips = self._generate_tips("customer", status, context)

        result = {
            "current_status": status_label,
            "current_status_code": status,
            "has_suggestion": True,
            "next_action": default_rule.get("next_action", ""),
            "action_type": action_type,
            "action_label": default_rule.get("action_label", ""),
            "action_icon": default_rule.get("action_icon", "➡️"),
            "action_url": action_url,
            "description": default_rule.get("description", ""),
            "priority": default_rule.get("priority", "medium"),
            "quick_actions": default_rule.get("quick_actions", []),
            "tips": tips,
            "context": context
        }

        return result

    def get_opportunity_suggestion(self, opportunity_id: int, stage: str) -> Dict[str, Any]:
        """获取商机的建议"""
        context = self._get_opportunity_context(opportunity_id)

        default_rule = self.DEFAULT_RULES["opportunity"].get(stage, {})
        if not default_rule:
            return {
                "current_status": stage,
                "has_suggestion": False
            }

        action_type = default_rule.get("action_type")
        action_url = self._build_action_url(action_type, None, opportunity_id)
        tips = self._generate_tips("opportunity", stage, context)

        result = {
            "current_status": stage,
            "has_suggestion": True,
            "next_action": default_rule.get("next_action", ""),
            "action_type": action_type,
            "action_label": default_rule.get("action_label", ""),
            "action_icon": default_rule.get("action_icon", "➡️"),
            "action_url": action_url,
            "description": default_rule.get("description", ""),
            "priority": default_rule.get("priority", "medium"),
            "quick_actions": default_rule.get("quick_actions", []),
            "tips": tips,
            "context": context
        }

        return result

    def get_quotation_suggestion(self, quotation_id: int, quotation_status: str) -> Dict[str, Any]:
        """获取报价单的建议"""
        default_rule = self.DEFAULT_RULES["quotation"].get(quotation_status, {})
        if not default_rule:
            return {
                "current_status": quotation_status,
                "has_suggestion": False
            }

        action_type = default_rule.get("action_type")
        action_url = self._build_action_url(action_type, None, None, quotation_id)

        result = {
            "current_status": self._get_quotation_status_label(quotation_status),
            "current_status_code": quotation_status,
            "has_suggestion": True,
            "next_action": default_rule.get("next_action", ""),
            "action_type": action_type,
            "action_label": default_rule.get("action_label", ""),
            "action_icon": default_rule.get("action_icon", "➡️"),
            "action_url": action_url,
            "description": default_rule.get("description", ""),
            "priority": default_rule.get("priority", "medium"),
            "quick_actions": default_rule.get("quick_actions", []),
            "tips": []
        }

        return result

    def get_contract_suggestion(self, contract_id: int, status: int) -> Dict[str, Any]:
        """获取合同的建议"""
        default_rule = self.DEFAULT_RULES["contract"].get(status, {})
        if not default_rule:
            return {
                "current_status": status,
                "has_suggestion": False
            }

        action_type = default_rule.get("action_type")
        action_url = self._build_action_url(action_type, None, None, None, contract_id)

        result = {
            "current_status": self._get_contract_status_label(status),
            "current_status_code": status,
            "has_suggestion": True,
            "next_action": default_rule.get("next_action", ""),
            "action_type": action_type,
            "action_label": default_rule.get("action_label", ""),
            "action_icon": default_rule.get("action_icon", "➡️"),
            "action_url": action_url,
            "description": default_rule.get("description", ""),
            "priority": default_rule.get("priority", "medium"),
            "quick_actions": default_rule.get("quick_actions", []),
            "tips": []
        }

        return result

    def _get_quotation_status_label(self, status: str) -> str:
        """获取报价单状态标签"""
        labels = {
            "draft": "草稿",
            "sent": "已发送",
            "under_review": "审核中",
            "accepted": "已接受",
            "rejected": "已拒绝",
            "expired": "已过期",
            "withdrawn": "已撤回",
            "superseded": "已被替代",
            "archive": "已归档"
        }
        return labels.get(status, status)

    def _get_contract_status_label(self, status: int) -> str:
        """获取合同状态标签"""
        labels = {
            0: "草稿",
            1: "执行中",
            2: "已完成",
            3: "已终止"
        }
        return labels.get(status, f"未知({status})")

    def _build_action_url(self, action_type: str, customer_id: int = None,
                          opportunity_id: int = None, quotation_id: int = None,
                          contract_id: int = None) -> str:
        """构建操作跳转URL"""
        base_url = ""

        url_map = {
            "claim": "/customer",
            "create_opportunity": "/opportunity",
            "create_quotation": "/quotation",
            "create_contract": "/contract",
            "create_delivery": "/delivery",
            "follow": "/follow-up",
            "call": None,
            "send_quotation": "/quotation",
            "follow_quotation": "/quotation",
            "submit_approval": "/approval",
            "track_payment": "/contract",
            "start_renewal": "/renewal",
            "adjust_quotation": "/quotation",
            "recreate_quotation": "/quotation"
        }

        url = url_map.get(action_type, "")

        if url and customer_id:
            url += f"?customer_id={customer_id}"
        elif url and opportunity_id:
            url += f"?opportunity_id={opportunity_id}"

        if action_type in ["create_opportunity", "create_quotation",
                           "create_contract", "create_delivery"]:
            url += "&action=create" if "?" in url else "?action=create"

        return url


def get_suggestion(db: Session, entity_type: str, entity_id: int,
                   status: Any = None) -> Dict[str, Any]:
    """
    获取实体的下一步建议

    Args:
        db: 数据库会话
        entity_type: 实体类型 (customer/opportunity/quotation/contract)
        entity_id: 实体ID
        status: 当前状态

    Returns:
        包含建议的字典
    """
    engine = WorkflowRuleEngine(db)

    if entity_type == "customer":
        return engine.get_customer_suggestion(entity_id, status)
    elif entity_type == "opportunity":
        return engine.get_opportunity_suggestion(entity_id, status)
    elif entity_type == "quotation":
        return engine.get_quotation_suggestion(entity_id, status)
    elif entity_type == "contract":
        return engine.get_contract_suggestion(entity_id, status)
    else:
        return {"has_suggestion": False, "error": f"不支持的实体类型: {entity_type}"}
