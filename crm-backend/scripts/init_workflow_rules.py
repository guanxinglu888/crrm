"""
智能工作流规则配置初始化脚本
将默认规则写入 workflow_config 表，支持后续在后台界面配置
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.models.workflow_config import WorkflowConfig
import json


DEFAULT_WORKFLOW_RULES = [
    {
        "category": "suggestion",
        "config_key": "customer_status_0",
        "config_name": "公海客户建议",
        "config_value": json.dumps({
            "status": 0,
            "status_label": "公海客户",
            "next_action": "领取客户",
            "action_type": "claim",
            "action_label": "领取",
            "action_icon": "📥",
            "description": "从公海领取客户，开启跟进流程",
            "priority": "high",
            "quick_actions": ["follow", "call"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "客户状态为公海时的下一步建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 1,
        "group_name": "客户建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "customer_status_1",
        "config_name": "私有客户建议",
        "config_value": json.dumps({
            "status": 1,
            "status_label": "私有客户",
            "next_action": "创建商机",
            "action_type": "create_opportunity",
            "action_label": "创建商机",
            "action_icon": "🏆",
            "description": "创建商机，开始销售漏斗推进",
            "priority": "high",
            "quick_actions": ["follow", "call", "create_opportunity"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "客户状态为私有（跟进中）时的下一步建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 2,
        "group_name": "客户建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "customer_status_2",
        "config_name": "成交客户建议",
        "config_value": json.dumps({
            "status": 2,
            "status_label": "已成交客户",
            "next_action": "创建交付计划",
            "action_type": "create_delivery",
            "action_label": "创建交付",
            "action_icon": "🚚",
            "description": "客户已成交，创建交付计划开始售后服务",
            "priority": "medium",
            "quick_actions": ["follow", "create_delivery"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "客户状态为已成交时的下一步建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 3,
        "group_name": "客户建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "customer_status_3",
        "config_name": "流失客户建议",
        "config_value": json.dumps({
            "status": 3,
            "status_label": "已流失客户",
            "next_action": "激活客户",
            "action_type": "activate",
            "action_label": "激活客户",
            "action_icon": "🔄",
            "description": "客户已流失，尝试重新激活或回收公海",
            "priority": "low",
            "quick_actions": ["follow", "call"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "客户状态为已流失时的下一步建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 4,
        "group_name": "客户建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "opportunity_stage_需求确认",
        "config_name": "商机-需求确认阶段建议",
        "config_value": json.dumps({
            "stage": "需求确认",
            "next_action": "创建报价",
            "action_type": "create_quotation",
            "action_label": "创建报价",
            "action_icon": "📋",
            "description": "需求已确认，创建报价方案发送给客户",
            "priority": "high",
            "quick_actions": ["create_quotation", "follow"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "商机处于需求确认阶段时的建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 11,
        "group_name": "商机建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "opportunity_stage_方案报价",
        "config_name": "商机-方案报价阶段建议",
        "config_value": json.dumps({
            "stage": "方案报价",
            "next_action": "跟进报价状态",
            "action_type": "check_quotation",
            "action_label": "跟进报价",
            "action_icon": "📞",
            "description": "报价已发送，跟进客户确认情况",
            "priority": "high",
            "quick_actions": ["follow", "call"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "商机处于方案报价阶段时的建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 12,
        "group_name": "商机建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "opportunity_stage_谈判审核",
        "config_name": "商机-谈判审核阶段建议",
        "config_value": json.dumps({
            "stage": "谈判审核",
            "next_action": "创建合同",
            "action_type": "create_contract",
            "action_label": "创建合同",
            "action_icon": "📝",
            "description": "谈判完成，准备签署合同",
            "priority": "high",
            "quick_actions": ["create_contract", "follow"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "商机处于谈判审核阶段时的建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 13,
        "group_name": "商机建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "opportunity_stage_赢单",
        "config_name": "商机-赢单阶段建议",
        "config_value": json.dumps({
            "stage": "赢单",
            "next_action": "创建合同",
            "action_type": "create_contract",
            "action_label": "创建合同",
            "action_icon": "🎉",
            "description": "恭喜赢单！请尽快创建正式合同",
            "priority": "critical",
            "quick_actions": ["create_contract", "follow"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "商机赢单时的建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 14,
        "group_name": "商机建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "quotation_status_draft",
        "config_name": "报价单-草稿状态建议",
        "config_value": json.dumps({
            "status": "draft",
            "status_label": "草稿",
            "next_action": "发送报价",
            "action_type": "send_quotation",
            "action_label": "发送报价",
            "action_icon": "📤",
            "description": "报价单已起草，发送给客户确认",
            "priority": "high",
            "quick_actions": ["send_quotation", "follow"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "报价单为草稿状态时的建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 21,
        "group_name": "报价建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "quotation_status_accepted",
        "config_name": "报价单-已接受状态建议",
        "config_value": json.dumps({
            "status": "accepted",
            "status_label": "已接受",
            "next_action": "创建合同",
            "action_type": "create_contract",
            "action_label": "创建合同",
            "action_icon": "📝",
            "description": "报价已接受，转化为正式合同",
            "priority": "critical",
            "quick_actions": ["create_contract"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "报价单已被接受时的建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 22,
        "group_name": "报价建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "contract_status_0",
        "config_name": "合同-草稿状态建议",
        "config_value": json.dumps({
            "status": 0,
            "status_label": "草稿",
            "next_action": "提交审批",
            "action_type": "submit_approval",
            "action_label": "提交审批",
            "action_icon": "📤",
            "description": "合同草稿已创建，提交审批流程",
            "priority": "high",
            "quick_actions": ["submit_approval", "follow"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "合同为草稿状态时的建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 31,
        "group_name": "合同建议规则"
    },
    {
        "category": "suggestion",
        "config_key": "contract_status_1",
        "config_name": "合同-执行中状态建议",
        "config_value": json.dumps({
            "status": 1,
            "status_label": "执行中",
            "next_action": "跟进回款",
            "action_type": "track_payment",
            "action_label": "跟进回款",
            "action_icon": "💰",
            "description": "合同执行中，跟进回款进度",
            "priority": "high",
            "quick_actions": ["follow", "create_reminder"]
        }),
        "value_type": "json",
        "default_value": "",
        "description": "合同执行中时的建议",
        "is_enabled": True,
        "is_system": True,
        "display_order": 32,
        "group_name": "合同建议规则"
    }
]


def init_workflow_rules():
    """初始化工作流规则配置"""
    db = SessionLocal()

    try:
        print("=" * 60)
        print("开始初始化智能工作流规则配置...")
        print("=" * 60)

        created_count = 0
        updated_count = 0
        skipped_count = 0

        for rule in DEFAULT_WORKFLOW_RULES:
            existing = db.query(WorkflowConfig).filter(
                WorkflowConfig.config_key == rule["config_key"]
            ).first()

            if existing:
                for key, value in rule.items():
                    if key not in ["config_key"]:
                        setattr(existing, key, value)
                updated_count += 1
                print(f"  📝 更新: {rule['config_name']} ({rule['config_key']})")
            else:
                new_rule = WorkflowConfig(**rule)
                db.add(new_rule)
                created_count += 1
                print(f"  ✅ 创建: {rule['config_name']} ({rule['config_key']})")

        db.commit()

        print("")
        print("=" * 60)
        print(f"初始化完成！")
        print(f"  - 新增规则: {created_count} 条")
        print(f"  - 更新规则: {updated_count} 条")
        print(f"  - 跳过: {skipped_count} 条")
        print("=" * 60)

        return True

    except Exception as e:
        db.rollback()
        print(f"❌ 初始化失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_workflow_rules()
