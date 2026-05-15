"""
增强模型
包含付款计划、客户健康度等增强功能
"""

from sqlalchemy import Column, String, Integer, BigInteger, DateTime, Date, Text, DECIMAL, Float, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.models.base import BaseMixin
from app.core.database import Base


class ContractPaymentPlan(BaseMixin, Base):
    """合同付款计划表"""
    __tablename__ = "contract_payment_plan"

    contract_id = Column(Integer, ForeignKey("contract.id"), nullable=False, comment="合同ID")
    installment_no = Column(Integer, comment="期次 第1期/第2期...")
    plan_amount = Column(DECIMAL(15, 2), comment="计划金额")
    plan_date = Column(DateTime, comment="计划付款日期")
    payment_condition = Column(String(200), comment="付款条件")
    status = Column(Integer, default=0, comment="状态 0-未付 1-已付 2-逾期")
    actual_amount = Column(DECIMAL(15, 2), comment="实际金额")
    actual_date = Column(DateTime, comment="实际付款日期")
    remark = Column(Text, comment="备注")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class CustomerHealthScore(BaseMixin, Base):
    """客户健康度评分表"""
    __tablename__ = "customer_health_score"

    customer_id = Column(Integer, ForeignKey("customer.id"), nullable=False, unique=True, comment="客户ID")
    engagement_score = Column(Integer, comment="互动参与度评分 0-100")
    payment_health_score = Column(Integer, comment="付款健康度评分 0-100")
    product_usage_score = Column(Integer, comment="产品使用率评分 0-100")
    support_ticket_trend = Column(String(20), comment="工单趋势 increasing/stable/decreasing")
    overall_score = Column(Integer, comment="综合健康评分 0-100")
    health_grade = Column(String(10), comment="健康等级 A/B/C/D/F")
    trend = Column(String(10), comment="趋势 improving/stable/declining")
    last_calculated = Column(DateTime, comment="最后计算时间")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class ChurnAnalysis(BaseMixin, Base):
    """客户流失分析表"""
    __tablename__ = "churn_analysis"

    customer_id = Column(Integer, ForeignKey("customer.id"), nullable=False, unique=True, comment="客户ID")
    churn_risk_level = Column(String(20), comment="流失风险 low/medium/high/critical")
    risk_factors = Column(Text, comment="风险因素 JSON")
    upsell_opportunity = Column(Integer, comment="增购/扩容机会 0-100")
    renewal_likelihood = Column(Integer, comment="续费可能性 0-100")
    executive_sponsorship_change = Column(String(20), comment="高管支持度变化 strengthening/stable/weakening")
    last_analysis_date = Column(DateTime, comment="最后分析日期")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class DeliveryPhase(BaseMixin, Base):
    """交付阶段表"""
    __tablename__ = "delivery_phase"
    __table_args__ = (
        Index('ix_delivery_phase_delivery', 'delivery_id'),
    )

    delivery_id = Column(Integer, ForeignKey("delivery.id"), nullable=False, comment="交付单ID")
    phase_name = Column(String(200), nullable=False, comment="阶段名称")
    description = Column(Text, comment="阶段描述")
    plan_start_date = Column(Date, comment="计划开始日期")
    plan_end_date = Column(Date, comment="计划结束日期")
    actual_start_date = Column(Date, comment="实际开始日期")
    actual_end_date = Column(Date, comment="实际结束日期")
    status = Column(Integer, default=0, index=True, comment="状态 0-未开始 1-进行中 2-已完成 3-已延期")
    progress = Column(Integer, default=0, comment="进度百分比 0-100")
    remark = Column(Text, comment="备注")

    delivery = relationship("Delivery", foreign_keys=[delivery_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Notification(BaseMixin, Base):
    """消息通知表"""
    __tablename__ = "notification"
    __table_args__ = (
        Index('ix_notification_user_read', 'user_id', 'is_read'),
        Index('ix_notification_user_type', 'user_id', 'notification_type'),
    )

    user_id = Column(Integer, ForeignKey("user.id"), nullable=False, index=True, comment="接收用户ID")
    title = Column(String(200), nullable=False, comment="通知标题")
    content = Column(Text, comment="通知内容")
    notification_type = Column(String(50), default="system", comment="通知类型 system/workflow/reminder/todo/success/warning/error")
    is_read = Column(Integer, default=0, index=True, comment="是否已读 0-未读 1-已读")
    read_time = Column(DateTime, comment="阅读时间")
    related_type = Column(String(50), comment="关联业务类型 customer/contract/opportunity等")
    related_id = Column(BigInteger, comment="关联业务ID")
    sender_id = Column(Integer, ForeignKey("user.id"), comment="发送人ID")

    user = relationship("User", foreign_keys=[user_id])
    sender = relationship("User", foreign_keys=[sender_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


# R12: ReminderEnhanced 已移至 all_enhanced_core_models.py，此处删除避免 SQLAlchemy 表名冲突
