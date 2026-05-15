"""
智能工作流配置表
允许用户自定义所有智能自动化规则的参数
"""

from sqlalchemy import Column, String, Integer, BigInteger, DateTime, Text, JSON, Boolean, Float, Index
from app.models.base import BaseMixin
from app.core.database import Base


class WorkflowConfig(BaseMixin, Base):
    """
    工作流配置表
    
    用户可以自定义所有智能自动化规则的参数
    """
    __tablename__ = "workflow_config"
    __table_args__ = (
        Index('idx_wc_category', 'category'),
        Index('idx_wc_key', 'config_key'),
    )
    
    category = Column(String(50), nullable=False, comment="配置分类 delivery/followup/renewal/payment/reminder/notification")
    config_key = Column(String(100), nullable=False, unique=True, comment="配置键名 如: delivery_phase_1_days")
    config_name = Column(String(200), nullable=False, comment="配置名称")
    config_value = Column(Text, nullable=True, comment="配置值 (JSON格式)")
    value_type = Column(String(20), default='int', comment="值类型 int/float/string/json/bool")
    default_value = Column(Text, nullable=True, comment="默认值")
    description = Column(String(500), nullable=True, comment="配置说明")
    min_value = Column(Float, nullable=True, comment="最小值(数字类型)")
    max_value = Column(Float, nullable=True, comment="最大值(数字类型)")
    options = Column(Text, nullable=True, comment="可选值(JSON数组) 当value_type为select时使用")
    is_enabled = Column(Boolean, default=True, comment="是否启用")
    is_system = Column(Boolean, default=False, comment="是否系统配置(系统配置不可删除)")
    display_order = Column(Integer, default=0, comment="显示顺序")
    group_name = Column(String(100), nullable=True, comment="分组名称")
    
    def to_dict(self):
        return {
            'id': self.id,
            'category': self.category,
            'config_key': self.config_key,
            'config_name': self.config_name,
            'config_value': self._parse_value(),
            'value_type': self.value_type,
            'description': self.description,
            'is_enabled': self.is_enabled,
            'is_system': self.is_system,
            'options': self._parse_options(),
            'min_value': self.min_value,
            'max_value': self.max_value
        }
    
    def _parse_value(self):
        """解析配置值"""
        import json
        if not self.config_value:
            return self.default_value
        
        try:
            if self.value_type == 'json':
                return json.loads(self.config_value)
            elif self.value_type in ['int', 'float']:
                return float(self.config_value) if self.value_type == 'float' else int(self.config_value)
            return self.config_value
        except:
            return self.config_value
    
    def _parse_options(self):
        """解析可选值"""
        import json
        if not self.options:
            return None
        try:
            return json.loads(self.options)
        except:
            return None


class DeliveryPhaseTemplate(BaseMixin, Base):
    """
    交付阶段模板表
    
    用户可以自定义交付阶段的模板
    """
    __tablename__ = "delivery_phase_template"
    __table_args__ = (
        Index('idx_dpt_category', 'template_category'),
    )
    
    template_name = Column(String(100), nullable=False, comment="模板名称 如:标准软件交付/快速部署")
    template_category = Column(String(50), nullable=False, comment="模板分类 software/hardware/service/custom")
    description = Column(String(500), nullable=True, comment="模板描述")
    phases = Column(Text, nullable=False, comment="阶段配置(JSON) [{name, duration, type, order}]")
    is_default = Column(Boolean, default=False, comment="是否为默认模板")
    is_active = Column(Boolean, default=True, comment="是否启用")
    usage_count = Column(Integer, default=0, comment="使用次数")
    created_by = Column(BigInteger, nullable=True, comment="创建人")
    
    def to_dict(self):
        import json
        return {
            'id': self.id,
            'template_name': self.template_name,
            'template_category': self.template_category,
            'description': self.description,
            'phases': json.loads(self.phases) if self.phases else [],
            'is_default': self.is_default,
            'usage_count': self.usage_count
        }


class FollowupTemplate(BaseMixin, Base):
    """
    回访计划模板表
    
    用户可以自定义回访计划模板
    """
    __tablename__ = "followup_template"
    
    template_name = Column(String(100), nullable=False, comment="模板名称")
    template_category = Column(String(50), nullable=False, comment="模板分类 initial/periodic/annual/onboarding")
    description = Column(String(500), nullable=True, comment="模板描述")
    followup_schedule = Column(Text, nullable=False, comment="回访安排(JSON) [{days_after, type, content}]")
    is_default = Column(Boolean, default=False, comment="是否为默认模板")
    is_active = Column(Boolean, default=True, comment="是否启用")
    usage_count = Column(Integer, default=0, comment="使用次数")
    created_by = Column(BigInteger, nullable=True, comment="创建人")
    
    def to_dict(self):
        import json
        return {
            'id': self.id,
            'template_name': self.template_name,
            'template_category': self.template_category,
            'description': self.description,
            'followup_schedule': json.loads(self.followup_schedule) if self.followup_schedule else [],
            'is_default': self.is_default,
            'usage_count': self.usage_count
        }


class RenewalScheduleTemplate(BaseMixin, Base):
    """
    续费提醒模板表
    
    用户可以自定义续费提醒的触发时间点
    """
    __tablename__ = "renewal_schedule_template"
    
    template_name = Column(String(100), nullable=False, comment="模板名称")
    notice_days_before = Column(Text, nullable=False, comment="提醒天数列表(JSON) [60, 45, 30, 15, 7]")
    notice_contents = Column(Text, nullable=True, comment="各提醒内容(JSON) [{days, title, content, priority}]")
    auto_create_renewal = Column(Boolean, default=True, comment="是否自动创建续费记录")
    auto_create_reminders = Column(Boolean, default=True, comment="是否自动创建提醒")
    is_default = Column(Boolean, default=False, comment="是否为默认模板")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_by = Column(BigInteger, nullable=True, comment="创建人")
    
    def to_dict(self):
        import json
        return {
            'id': self.id,
            'template_name': self.template_name,
            'notice_days_before': json.loads(self.notice_days_before) if self.notice_days_before else [],
            'notice_contents': json.loads(self.notice_contents) if self.notice_contents else [],
            'auto_create_renewal': self.auto_create_renewal,
            'auto_create_reminders': self.auto_create_reminders,
            'is_default': self.is_default
        }


class PaymentPlanTemplate(BaseMixin, Base):
    """
    分期付款模板表
    
    用户可以自定义分期付款规则
    """
    __tablename__ = "payment_plan_template"
    
    template_name = Column(String(100), nullable=False, comment="模板名称")
    min_amount = Column(Float, nullable=True, comment="最小金额(为空表示不限)")
    max_amount = Column(Float, nullable=True, comment="最大金额")
    installments = Column(Text, nullable=False, comment="分期配置(JSON) [{no, percentage, condition, days_after_start}]")
    auto_adjust = Column(Boolean, default=True, comment="是否根据合同期限自动调整付款时间")
    is_default = Column(Boolean, default=False, comment="是否为默认模板")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_by = Column(BigInteger, nullable=True, comment="创建人")
    
    def to_dict(self):
        import json
        return {
            'id': self.id,
            'template_name': self.template_name,
            'min_amount': self.min_amount,
            'max_amount': self.max_amount,
            'installments': json.loads(self.installments) if self.installments else [],
            'auto_adjust': self.auto_adjust,
            'is_default': self.is_default
        }


class ReminderTemplate(BaseMixin, Base):
    """
    提醒模板表
    
    用户可以自定义各种提醒的内容和时间
    """
    __tablename__ = "reminder_template"
    
    template_type = Column(String(50), nullable=False, comment="模板类型 followup_overdue/opportunity_stagnant/churn_warning/renewal_urgent")
    template_name = Column(String(100), nullable=False, comment="模板名称")
    title_template = Column(String(200), nullable=False, comment="标题模板 支持变量: {customer_name}, {entity_name}, {days}")
    content_template = Column(Text, nullable=False, comment="内容模板")
    default_priority = Column(String(20), default='medium', comment="默认优先级 low/medium/high/critical")
    default_reminder_days = Column(Integer, default=0, comment="默认提前提醒天数 0表示立即")
    is_active = Column(Boolean, default=True, comment="是否启用")
    variables_help = Column(Text, nullable=True, comment="可用变量说明")
    
    def to_dict(self):
        return {
            'id': self.id,
            'template_type': self.template_type,
            'template_name': self.template_name,
            'title_template': self.title_template,
            'content_template': self.content_template,
            'default_priority': self.default_priority,
            'default_reminder_days': self.default_reminder_days
        }


# 默认配置数据
DEFAULT_WORKFLOW_CONFIGS = [
    # 交付配置
    {"category": "delivery", "config_key": "auto_create_delivery", "config_name": "合同签订后自动创建交付计划", "value_type": "bool", "default_value": "true", "description": "开启后，合同签订会自动创建交付计划", "is_system": True, "display_order": 1},
    {"category": "delivery", "config_key": "default_delivery_type", "config_name": "默认交付类型", "value_type": "string", "default_value": "软件交付", "options": '["软件交付","硬件交付","项目交付","服务交付"]', "is_system": True, "display_order": 2},
    
    # 回访配置
    {"category": "followup", "config_key": "auto_create_followup", "config_name": "合同签订后自动创建回访计划", "value_type": "bool", "default_value": "true", "description": "开启后，合同签订会自动创建回访计划", "is_system": True, "display_order": 1},
    {"category": "followup", "config_key": "first_followup_days", "config_name": "首次回访天数(合同签订后)", "value_type": "int", "default_value": "7", "min_value": 1, "max_value": 365, "description": "合同签订后第几天进行首次回访", "is_system": True, "display_order": 2},
    {"category": "followup", "config_key": "periodic_followup_days", "config_name": "定期回访间隔天数", "value_type": "int", "default_value": "30", "min_value": 7, "max_value": 365, "description": "定期回访的间隔天数", "is_system": True, "display_order": 3},
    
    # 续费配置
    {"category": "renewal", "config_key": "auto_create_renewal", "config_name": "合同到期前自动创建续费记录", "value_type": "bool", "default_value": "true", "description": "开启后，会在合同到期前自动创建续费记录", "is_system": True, "display_order": 1},
    {"category": "renewal", "config_key": "renewal_start_days", "config_name": "续费开始提前天数", "value_type": "int", "default_value": "60", "min_value": 15, "max_value": 180, "description": "合同到期前多少天开始续费流程", "is_system": True, "display_order": 2},
    {"category": "renewal", "config_key": "critical_warning_days", "config_name": "紧急预警提前天数", "value_type": "int", "default_value": "15", "min_value": 1, "max_value": 60, "description": "到期前多少天开始发送紧急预警", "is_system": True, "display_order": 3},
    
    # 付款配置
    {"category": "payment", "config_key": "auto_create_payment_plan", "config_name": "大额合同自动分期", "value_type": "bool", "default_value": "true", "description": "开启后，大额合同(>5万)会自动创建分期付款计划", "is_system": True, "display_order": 1},
    {"category": "payment", "config_key": "payment_threshold", "config_name": "分期门槛金额(元)", "value_type": "float", "default_value": "50000", "min_value": 0, "max_value": 10000000, "description": "超过此金额的合同自动分期", "is_system": True, "display_order": 2},
    
    # 提醒配置
    {"category": "reminder", "config_key": "followup_overdue_warning_days", "config_name": "跟进逾期警告天数", "value_type": "int", "default_value": "7", "min_value": 1, "max_value": 90, "description": "客户超过此天数未跟进，发送普通提醒", "is_system": True, "display_order": 1},
    {"category": "reminder", "config_key": "followup_overdue_critical_days", "config_name": "跟进逾期严重警告天数", "value_type": "int", "default_value": "14", "min_value": 1, "max_value": 90, "description": "客户超过此天数未跟进，发送严重警告", "is_system": True, "display_order": 2},
    {"category": "reminder", "config_key": "followup_overdue_churn_days", "config_name": "跟进逾期流失警告天数", "value_type": "int", "default_value": "30", "min_value": 7, "max_value": 180, "description": "客户超过此天数未跟进，发送流失预警并自动回收", "is_system": True, "display_order": 3},
    {"category": "reminder", "config_key": "opportunity_stage_stagnant_days", "config_name": "商机停滞预警天数", "value_type": "int", "default_value": "21", "min_value": 3, "max_value": 90, "description": "商机在同一阶段停留超过此天数，发送停滞预警", "is_system": True, "display_order": 4},
    
    # 智能推荐配置
    {"category": "recommendation", "config_key": "enable_ai_recommendation", "config_name": "启用AI智能推荐", "value_type": "bool", "default_value": "true", "description": "开启后，会在客户/商机详情页显示AI推荐", "is_system": True, "display_order": 1},
    {"category": "recommendation", "config_key": "recommendation_max_items", "config_name": "最大推荐数量", "value_type": "int", "default_value": "5", "min_value": 1, "max_value": 10, "description": "最多显示多少条推荐", "is_system": True, "display_order": 2},
]

DEFAULT_DELIVERY_TEMPLATES = [
    {
        "template_name": "标准软件交付",
        "template_category": "software",
        "description": "适用于标准SaaS软件或定制开发项目",
        "phases": [
            {"name": "需求调研", "duration": 7, "type": "milestone", "order": 1, "description": "需求调研和确认"},
            {"name": "方案设计", "duration": 10, "type": "milestone", "order": 2, "description": "系统设计和方案确认"},
            {"name": "开发配置", "duration": 30, "type": "milestone", "order": 3, "description": "开发、测试、配置"},
            {"name": "测试验收", "duration": 10, "type": "milestone", "order": 4, "description": "UAT测试和验收"},
            {"name": "部署上线", "duration": 5, "type": "milestone", "order": 5, "description": "生产环境部署和上线"},
            {"name": "培训交付", "duration": 3, "type": "milestone", "order": 6, "description": "用户培训和文档交付"},
        ],
        "is_default": True
    },
    {
        "template_name": "快速部署",
        "template_category": "software",
        "description": "适用于标准化产品快速上线",
        "phases": [
            {"name": "环境准备", "duration": 2, "type": "milestone", "order": 1, "description": "服务器和域名准备"},
            {"name": "系统部署", "duration": 3, "type": "milestone", "order": 2, "description": "系统安装和配置"},
            {"name": "测试上线", "duration": 2, "type": "milestone", "order": 3, "description": "测试和正式上线"},
            {"name": "培训交付", "duration": 1, "type": "milestone", "order": 4, "description": "用户培训"},
        ],
        "is_default": False
    },
    {
        "template_name": "硬件交付",
        "template_category": "hardware",
        "description": "适用于硬件设备采购和交付",
        "phases": [
            {"name": "采购备货", "duration": 7, "type": "milestone", "order": 1, "description": "设备采购和备货"},
            {"name": "物流发货", "duration": 3, "type": "milestone", "order": 2, "description": "物流发货"},
            {"name": "安装调试", "duration": 5, "type": "milestone", "order": 3, "description": "现场安装调试"},
            {"name": "验收培训", "duration": 2, "type": "milestone", "order": 4, "description": "验收和培训"},
        ],
        "is_default": False
    },
]

DEFAULT_FOLLOWUP_TEMPLATES = [
    {
        "template_name": "标准客户回访",
        "template_category": "initial",
        "description": "新客户的标准回访计划",
        "followup_schedule": [
            {"days_after": 7, "type": "首次回访", "content": "确认产品使用情况，了解基本需求"},
            {"days_after": 30, "type": "使用回访", "content": "深入了解使用体验，收集改进建议"},
            {"days_after": 90, "type": "季度回访", "content": "全面满意度调查，续费意向探查"},
        ],
        "is_default": True
    },
    {
        "template_name": "VIP客户回访",
        "template_category": "periodic",
        "description": "VIP客户的高频回访计划",
        "followup_schedule": [
            {"days_after": 3, "type": "首次回访", "content": "VIP客户专属快速回访"},
            {"days_after": 14, "type": "使用回访", "content": "使用情况跟踪"},
            {"days_after": 30, "type": "月度回访", "content": "月度满意度调查"},
            {"days_after": 60, "type": "季度回访", "content": "全面沟通和需求挖掘"},
        ],
        "is_default": False
    },
]

DEFAULT_RENEWAL_TEMPLATES = [
    {
        "template_name": "标准续费提醒",
        "notice_days_before": [60, 45, 30, 15, 7],
        "notice_contents": [
            {"days": 60, "title": "📋 续费评估启动", "content": "建议开始评估客户续费意向，了解使用情况和需求变化", "priority": "medium"},
            {"days": 45, "title": "📞 续费洽谈", "content": "建议与客户沟通续费事宜，确认续费意向", "priority": "medium"},
            {"days": 30, "title": "📝 续费方案", "content": "请准备续费方案和报价，发给客户确认", "priority": "high"},
            {"days": 15, "title": "⚠️ 续费紧迫", "content": "合同即将到期，请加快续费进度", "priority": "high"},
            {"days": 7, "title": "🚨 紧急续费", "content": "合同即将到期，请立即处理！", "priority": "critical"},
        ],
        "auto_create_renewal": True,
        "auto_create_reminders": True,
        "is_default": True
    },
]

DEFAULT_PAYMENT_TEMPLATES = [
    {
        "template_name": "大额合同分期(3331)",
        "min_amount": 500000,
        "max_amount": None,
        "installments": [
            {"no": 1, "percentage": 0.30, "condition": "合同签署后", "days_after_start": 0},
            {"no": 2, "percentage": 0.30, "condition": "系统上线后", "days_after_start": 30},
            {"no": 3, "percentage": 0.30, "condition": "验收通过后", "days_after_start": 60},
            {"no": 4, "percentage": 0.10, "condition": "质保期满后", "days_after_start": 365},
        ],
        "auto_adjust": True,
        "is_default": True
    },
    {
        "template_name": "中等合同分期(55)",
        "min_amount": 200000,
        "max_amount": 500000,
        "installments": [
            {"no": 1, "percentage": 0.50, "condition": "合同签署后", "days_after_start": 0},
            {"no": 2, "percentage": 0.50, "condition": "验收通过后", "days_after_start": 60},
        ],
        "auto_adjust": True,
        "is_default": False
    },
]

DEFAULT_REMINDER_TEMPLATES = [
    {"template_type": "followup_overdue", "template_name": "跟进逾期普通提醒", "title_template": "📅 客户跟进提醒 - {customer_name}", "content_template": "客户 {customer_name} 已{days}天未跟进，建议本周联系。", "default_priority": "medium", "default_reminder_days": 7},
    {"template_type": "followup_overdue", "template_name": "跟进逾期严重警告", "title_template": "⚠️ 客户跟进警告 - {customer_name}", "content_template": "客户 {customer_name} 已{days}天未跟进，存在流失风险！", "default_priority": "high", "default_reminder_days": 14},
    {"template_type": "followup_overdue", "template_name": "跟进逾期流失预警", "title_template": "🚨 客户流失预警 - {customer_name}", "content_template": "客户 {customer_name} 已{days}天未跟进，可能已流失！建议立即联系或回收公海。", "default_priority": "critical", "default_reminder_days": 30},
    {"template_type": "opportunity_stagnant", "template_name": "商机停滞预警", "title_template": "⚠️ 商机停滞预警 - {entity_name}", "content_template": "商机「{entity_name}」在「{stage}」阶段已停留{days}天，请关注推进。", "default_priority": "high", "default_reminder_days": 21},
    {"template_type": "renewal_urgent", "template_name": "续费紧急提醒", "title_template": "🚨 合同续费紧急 - {entity_name}", "content_template": "合同「{entity_name}」将在{days}天后到期，请立即处理续费！", "default_priority": "critical", "default_reminder_days": 7},
]
