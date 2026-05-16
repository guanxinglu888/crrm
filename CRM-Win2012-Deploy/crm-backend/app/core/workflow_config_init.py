"""
工作流配置初始化脚本
在系统启动时自动初始化默认配置到数据库
"""

import logging
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def init_workflow_configs(db: Session):
    """
    初始化工作流配置到数据库

    Args:
        db: 数据库会话
    """
    from app.models.workflow_config import (
        WorkflowConfig, DeliveryPhaseTemplate, FollowupTemplate,
        RenewalScheduleTemplate, PaymentPlanTemplate, ReminderTemplate
    )

    initialized_count = 0

    existing_keys = {c.config_key for c in db.query(WorkflowConfig.config_key).all()}
    for config_data in _get_default_configs():
        if config_data["config_key"] not in existing_keys:
            config = WorkflowConfig(**config_data)
            db.add(config)
            initialized_count += 1

    if initialized_count > 0:
        db.commit()
        logger.info(f"初始化了 {initialized_count} 个工作流配置")

    init_templates(db)


def init_templates(db: Session):
    """初始化各种模板"""
    from app.models.workflow_config import (
        DeliveryPhaseTemplate, FollowupTemplate,
        RenewalScheduleTemplate, PaymentPlanTemplate, ReminderTemplate
    )

    if db.query(DeliveryPhaseTemplate).count() == 0:
        for template_data in _get_delivery_templates():
            template = DeliveryPhaseTemplate(**template_data)
            db.add(template)
        db.commit()
        logger.info("初始化了交付阶段模板")

    if db.query(FollowupTemplate).count() == 0:
        for template_data in _get_followup_templates():
            template = FollowupTemplate(**template_data)
            db.add(template)
        db.commit()
        logger.info("初始化了回访模板")

    if db.query(RenewalScheduleTemplate).count() == 0:
        for template_data in _get_renewal_templates():
            template = RenewalScheduleTemplate(**template_data)
            db.add(template)
        db.commit()
        logger.info("初始化了续费提醒模板")

    if db.query(PaymentPlanTemplate).count() == 0:
        for template_data in _get_payment_templates():
            template = PaymentPlanTemplate(**template_data)
            db.add(template)
        db.commit()
        logger.info("初始化了分期付款模板")

    if db.query(ReminderTemplate).count() == 0:
        for template_data in _get_reminder_templates():
            template = ReminderTemplate(**template_data)
            db.add(template)
        db.commit()
        logger.info("初始化了提醒模板")


def _get_default_configs():
    """获取默认配置列表"""
    import json
    return [
        {"category": "delivery", "config_key": "auto_create_delivery", "config_name": "合同签订后自动创建交付计划", "value_type": "bool", "default_value": "true", "description": "开启后，合同签订会自动创建交付计划", "is_system": True, "display_order": 1},
        {"category": "delivery", "config_key": "default_delivery_type", "config_name": "默认交付类型", "value_type": "string", "default_value": "软件交付", "options": json.dumps(["软件交付", "硬件交付", "项目交付", "服务交付"]), "is_system": True, "display_order": 2},

        {"category": "followup", "config_key": "auto_create_followup", "config_name": "合同签订后自动创建回访计划", "value_type": "bool", "default_value": "true", "description": "开启后，合同签订会自动创建回访计划", "is_system": True, "display_order": 1},
        {"category": "followup", "config_key": "first_followup_days", "config_name": "首次回访天数(合同签订后)", "value_type": "int", "default_value": "7", "min_value": 1, "max_value": 365, "description": "合同签订后第几天进行首次回访", "is_system": True, "display_order": 2},
        {"category": "followup", "config_key": "periodic_followup_days", "config_name": "定期回访间隔天数", "value_type": "int", "default_value": "30", "min_value": 7, "max_value": 365, "description": "定期回访的间隔天数", "is_system": True, "display_order": 3},

        {"category": "renewal", "config_key": "auto_create_renewal", "config_name": "合同到期前自动创建续费记录", "value_type": "bool", "default_value": "true", "description": "开启后，会在合同到期前自动创建续费记录", "is_system": True, "display_order": 1},
        {"category": "renewal", "config_key": "renewal_start_days", "config_name": "续费开始提前天数", "value_type": "int", "default_value": "60", "min_value": 15, "max_value": 180, "description": "合同到期前多少天开始续费流程", "is_system": True, "display_order": 2},
        {"category": "renewal", "config_key": "critical_warning_days", "config_name": "紧急预警提前天数", "value_type": "int", "default_value": "15", "min_value": 1, "max_value": 60, "description": "到期前多少天开始发送紧急预警", "is_system": True, "display_order": 3},

        {"category": "payment", "config_key": "auto_create_payment_plan", "config_name": "大额合同自动分期", "value_type": "bool", "default_value": "true", "description": "开启后，大额合同(>5万)会自动创建分期付款计划", "is_system": True, "display_order": 1},
        {"category": "payment", "config_key": "payment_threshold", "config_name": "分期门槛金额(元)", "value_type": "float", "default_value": "50000", "min_value": 0, "max_value": 10000000, "description": "超过此金额的合同自动分期", "is_system": True, "display_order": 2},

        {"category": "reminder", "config_key": "followup_overdue_warning_days", "config_name": "跟进逾期警告天数", "value_type": "int", "default_value": "7", "min_value": 1, "max_value": 90, "description": "客户超过此天数未跟进，发送普通提醒", "is_system": True, "display_order": 1},
        {"category": "reminder", "config_key": "followup_overdue_critical_days", "config_name": "跟进逾期严重警告天数", "value_type": "int", "default_value": "14", "min_value": 1, "max_value": 90, "description": "客户超过此天数未跟进，发送严重警告", "is_system": True, "display_order": 2},
        {"category": "reminder", "config_key": "followup_overdue_churn_days", "config_name": "跟进逾期流失警告天数", "value_type": "int", "default_value": "30", "min_value": 7, "max_value": 180, "description": "客户超过此天数未跟进，发送流失预警并自动回收", "is_system": True, "display_order": 3},
        {"category": "reminder", "config_key": "opportunity_stage_stagnant_days", "config_name": "商机停滞预警天数", "value_type": "int", "default_value": "21", "min_value": 3, "max_value": 90, "description": "商机在同一阶段停留超过此天数，发送停滞预警", "is_system": True, "display_order": 4},

        {"category": "recommendation", "config_key": "enable_ai_recommendation", "config_name": "启用AI智能推荐", "value_type": "bool", "default_value": "true", "description": "开启后，会在客户/商机详情页显示AI推荐", "is_system": True, "display_order": 1},
        {"category": "recommendation", "config_key": "recommendation_max_items", "config_name": "最大推荐数量", "value_type": "int", "default_value": "5", "min_value": 1, "max_value": 10, "description": "最多显示多少条推荐", "is_system": True, "display_order": 2},

        {"category": "quotation", "config_key": "quotation_followup_days", "config_name": "报价单跟进提醒天数", "value_type": "int", "default_value": "3", "min_value": 1, "max_value": 30, "description": "报价单发送后多少天提醒跟进", "is_system": True, "display_order": 1},
    ]


def _get_delivery_templates():
    """获取交付阶段模板"""
    import json
    return [
        {
            "template_name": "标准软件交付",
            "template_category": "software",
            "description": "适用于标准SaaS软件或定制开发项目",
            "phases": json.dumps([
                {"name": "需求调研", "duration": 7, "type": "milestone", "order": 1, "description": "需求调研和确认"},
                {"name": "方案设计", "duration": 10, "type": "milestone", "order": 2, "description": "系统设计和方案确认"},
                {"name": "开发配置", "duration": 30, "type": "milestone", "order": 3, "description": "开发、测试、配置"},
                {"name": "测试验收", "duration": 10, "type": "milestone", "order": 4, "description": "UAT测试和验收"},
                {"name": "部署上线", "duration": 5, "type": "milestone", "order": 5, "description": "生产环境部署和上线"},
                {"name": "培训交付", "duration": 3, "type": "milestone", "order": 6, "description": "用户培训和文档交付"},
            ]),
            "is_default": True
        },
        {
            "template_name": "快速部署",
            "template_category": "software",
            "description": "适用于标准化产品快速上线",
            "phases": json.dumps([
                {"name": "环境准备", "duration": 2, "type": "milestone", "order": 1, "description": "服务器和域名准备"},
                {"name": "系统部署", "duration": 3, "type": "milestone", "order": 2, "description": "系统安装和配置"},
                {"name": "测试上线", "duration": 2, "type": "milestone", "order": 3, "description": "测试和正式上线"},
                {"name": "培训交付", "duration": 1, "type": "milestone", "order": 4, "description": "用户培训"},
            ]),
            "is_default": False
        },
        {
            "template_name": "硬件交付",
            "template_category": "hardware",
            "description": "适用于硬件设备采购和交付",
            "phases": json.dumps([
                {"name": "采购备货", "duration": 7, "type": "milestone", "order": 1, "description": "设备采购和备货"},
                {"name": "物流发货", "duration": 3, "type": "milestone", "order": 2, "description": "物流发货"},
                {"name": "安装调试", "duration": 5, "type": "milestone", "order": 3, "description": "现场安装调试"},
                {"name": "验收培训", "duration": 2, "type": "milestone", "order": 4, "description": "验收和培训"},
            ]),
            "is_default": False
        },
    ]


def _get_followup_templates():
    """获取回访模板"""
    import json
    return [
        {
            "template_name": "标准客户回访",
            "template_category": "initial",
            "description": "新客户的标准回访计划",
            "followup_schedule": json.dumps([
                {"days_after": 7, "type": "首次回访", "content": "确认产品使用情况，了解基本需求"},
                {"days_after": 30, "type": "使用回访", "content": "深入了解使用体验，收集改进建议"},
                {"days_after": 90, "type": "季度回访", "content": "全面满意度调查，续费意向探查"},
            ]),
            "is_default": True
        },
        {
            "template_name": "VIP客户回访",
            "template_category": "periodic",
            "description": "VIP客户的高频回访计划",
            "followup_schedule": json.dumps([
                {"days_after": 3, "type": "首次回访", "content": "VIP客户专属快速回访"},
                {"days_after": 14, "type": "使用回访", "content": "使用情况跟踪"},
                {"days_after": 30, "type": "月度回访", "content": "月度满意度调查"},
                {"days_after": 60, "type": "季度回访", "content": "全面沟通和需求挖掘"},
            ]),
            "is_default": False
        },
    ]


def _get_renewal_templates():
    """获取续费提醒模板"""
    import json
    return [
        {
            "template_name": "标准续费提醒",
            "notice_days_before": json.dumps([60, 45, 30, 15, 7]),
            "notice_contents": json.dumps([
                {"days": 60, "title": "📋 续费评估启动", "content": "建议开始评估客户续费意向，了解使用情况和需求变化", "priority": "medium"},
                {"days": 45, "title": "📞 续费洽谈", "content": "建议与客户沟通续费事宜，确认续费意向", "priority": "medium"},
                {"days": 30, "title": "📝 续费方案", "content": "请准备续费方案和报价，发给客户确认", "priority": "high"},
                {"days": 15, "title": "⚠️ 续费紧迫", "content": "合同即将到期，请加快续费进度", "priority": "high"},
                {"days": 7, "title": "🚨 紧急续费", "content": "合同即将到期，请立即处理！", "priority": "critical"},
            ]),
            "auto_create_renewal": True,
            "auto_create_reminders": True,
            "is_default": True
        },
    ]


def _get_payment_templates():
    """获取分期付款模板"""
    import json
    return [
        {
            "template_name": "大额合同分期(3331)",
            "min_amount": 500000,
            "max_amount": None,
            "installments": json.dumps([
                {"no": 1, "percentage": 0.30, "condition": "合同签署后", "days_after_start": 0},
                {"no": 2, "percentage": 0.30, "condition": "系统上线后", "days_after_start": 30},
                {"no": 3, "percentage": 0.30, "condition": "验收通过后", "days_after_start": 60},
                {"no": 4, "percentage": 0.10, "condition": "质保期满后", "days_after_start": 365},
            ]),
            "auto_adjust": True,
            "is_default": True
        },
        {
            "template_name": "中等合同分期(55)",
            "min_amount": 200000,
            "max_amount": 500000,
            "installments": json.dumps([
                {"no": 1, "percentage": 0.50, "condition": "合同签署后", "days_after_start": 0},
                {"no": 2, "percentage": 0.50, "condition": "验收通过后", "days_after_start": 60},
            ]),
            "auto_adjust": True,
            "is_default": False
        },
    ]


def _get_reminder_templates():
    """获取提醒模板"""
    return [
        {"template_type": "followup_overdue", "template_name": "跟进逾期普通提醒", "title_template": "📅 客户跟进提醒 - {customer_name}", "content_template": "客户 {customer_name} 已{days}天未跟进，建议本周联系。", "default_priority": "medium", "default_reminder_days": 7},
        {"template_type": "followup_overdue", "template_name": "跟进逾期严重警告", "title_template": "⚠️ 客户跟进警告 - {customer_name}", "content_template": "客户 {customer_name} 已{days}天未跟进，存在流失风险！", "default_priority": "high", "default_reminder_days": 14},
        {"template_type": "followup_overdue", "template_name": "跟进逾期流失预警", "title_template": "🚨 客户流失预警 - {customer_name}", "content_template": "客户 {customer_name} 已{days}天未跟进，可能已流失！建议立即联系或回收公海。", "default_priority": "critical", "default_reminder_days": 30},
        {"template_type": "opportunity_stagnant", "template_name": "商机停滞预警", "title_template": "⚠️ 商机停滞预警 - {entity_name}", "content_template": "商机「{entity_name}」在「{stage}」阶段已停留{days}天，请关注推进。", "default_priority": "high", "default_reminder_days": 21},
        {"template_type": "renewal_urgent", "template_name": "续费紧急提醒", "title_template": "🚨 合同续费紧急 - {entity_name}", "content_template": "合同「{entity_name}」将在{days}天后到期，请立即处理续费！", "default_priority": "critical", "default_reminder_days": 7},
    ]


def reset_configs(db: Session, category: str = None):
    """
    重置配置为默认值

    Args:
        db: 数据库会话
        category: 指定分类，不指定则重置全部
    """
    from app.models.workflow_config import WorkflowConfig

    query = db.query(WorkflowConfig)
    if category:
        query = query.filter(WorkflowConfig.category == category)

    configs = query.all()
    for config in configs:
        config.config_value = config.default_value

    db.commit()
    logger.info(f"重置了 {len(configs)} 个配置为默认值")

    return len(configs)
