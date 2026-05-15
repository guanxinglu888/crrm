"""
增强核心模型 - FollowUpEnhanced / RenewalEnhanced / QuotationEnhanced
基于原始模型的扩展版本，新增企业级专业字段体系
"""

from sqlalchemy import Column, String, Integer, BigInteger, DateTime, Date, Text, DECIMAL, Float, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.models.base import BaseMixin
from app.core.database import Base


class FollowUpEnhanced(BaseMixin, Base):
    """回访跟进增强表 - 在原FollowUp基础上扩展28个专业字段"""
    __tablename__ = "follow_up_enhanced"
    __table_args__ = (
        Index('ix_followup_enhanced_customer', 'customer_id'),
        Index('ix_followup_enhanced_nps', 'nps_score'),
    )

    customer_id = Column(BigInteger, ForeignKey("customer.id"), nullable=False, comment="关联客户ID")
    contract_id = Column(BigInteger, ForeignKey("contract.id"), comment="关联合同ID")
    follow_person = Column(BigInteger, ForeignKey("user.id"), comment="回访人ID")

    follow_channel = Column(String(20), comment="回访渠道: phone-电话/email-邮件/wechat-微信/visit-上门拜访/video-视频")
    follow_purpose = Column(String(50), comment="回访目的: checkin-签到回访/problem_collect-问题收集/satisfaction_survey-满意度调查/renewal_prep-续费准备/contract_review-合同回顾")
    follow_duration_minutes = Column(Integer, comment="回访持续时长（分钟）")
    follow_result = Column(String(30), comment="回访结果: next_action_scheduled-已安排后续/callback_required-需回电/issue_escalated-问题升级/info_provided-已提供信息/resolved-已解决")
    action_items = Column(Text, comment="待办行动项JSON数组，每项含task/priority/due_date/assigned_to")
    customer_mood = Column(String(20), comment="客户情绪: positive-积极/neutral-中性/negative-消极/frustrated-沮丧")
    product_usage_feedback = Column(Text, comment="产品使用反馈详情")
    feature_request_list = Column(Text, comment="功能需求列表")
    complaint_details = Column(Text, comment="投诉详情记录")
    compliment_details = Column(Text, comment="表扬/好评记录")
    nps_score = Column(Integer, comment="净推荐值NPS评分，范围: -100到+100（负值为贬损者，0-69被动者，70+推荐者）")
    nps_category = Column(String(20), comment="NPS分类: promoter-推荐者/passive-被动者/detractor-贬损者")
    satisfaction_product_quality = Column(Integer, comment="产品质量满意度评分 1-10分")
    satisfaction_service_responsiveness = Column(Integer, comment="服务响应速度满意度评分 1-10分")
    satisfaction_technical_support = Column(Integer, comment="技术支持满意度评分 1-10分")
    satisfaction_value_for_money = Column(Integer, comment="性价比满意度评分 1-10分")
    satisfaction_overall_experience = Column(Integer, comment="整体体验满意度评分 1-10分")
    satisfaction_ease_of_use = Column(Integer, comment="易用性满意度评分 1-10分")
    satisfaction_documentation = Column(Integer, comment="文档资料满意度评分 1-10分")
    satisfaction_training_quality = Column(Integer, comment="培训质量满意度评分 1-10分")
    churn_risk_indicators = Column(Text, comment="流失风险指标JSON数组，每项含indicator_type/severity/description/detected_date")
    competitive_mentioned = Column(String(200), comment="客户提及的竞争对手名称")
    upsell_opportunity_detected = Column(Boolean, default=False, comment="是否发现增购机会")
    cross_sell_opportunity_detected = Column(Boolean, default=False, comment="是否发现交叉销售机会")
    referral_potential = Column(Boolean, default=False, comment="是否有转介绍潜力")
    follow_up_effectiveness_score = Column(Integer, comment="本次回访有效性评分 0-100分")
    recommended_next_follow_type = Column(String(50), comment="建议下次回访类型")
    recommended_next_follow_time = Column(DateTime, comment="建议下次回访时间")
    internal_notes = Column(Text, comment="内部备注，不向客户展示")

    customer = relationship("Customer", foreign_keys=[customer_id])
    contract = relationship("Contract", foreign_keys=[contract_id])
    follower = relationship("User", foreign_keys=[follow_person])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class RenewalEnhanced(BaseMixin, Base):
    """续费管理增强表 - 在原Renewal基础上扩展30个专业字段"""
    __tablename__ = "renewal_enhanced"
    __table_args__ = (
        Index('ix_renewal_enhanced_contract', 'contract_id'),
        Index('ix_renewal_enhanced_churn_risk', 'risk_of_churn_score'),
        Index('ix_renewal_enhanced_customer_health', 'customer_health_score'),
    )

    contract_id = Column(BigInteger, ForeignKey("contract.id"), nullable=False, comment="原合同ID")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), comment="关联客户ID")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人ID")

    original_contract_value = Column(DECIMAL(15, 2), comment="原合同金额")
    contract_length_months_original = Column(Integer, comment="原合同期限（月数）")
    current_monthly_value = Column(DECIMAL(15, 2), comment="当前月度价值")
    proposed_renewal_value = Column(DECIMAL(15, 2), comment="建议续费金额")
    proposed_contract_length = Column(Integer, comment="建议续费期限（月数）")
    pricing_strategy = Column(String(20), comment="定价策略: maintain-维持原价/increase-提价/decrease-降价/custom-自定义")
    proposed_discount_percent = Column(DECIMAL(5, 2), comment="建议折扣率百分比")
    proposed_discount_amount = Column(DECIMAL(12, 2), comment="建议折扣金额")
    value_added_services = Column(Text, comment="增值服务JSON数组，每项含service_name/service_type/is_included/original_price/discounted_price/description")
    renewal_negotiation_status = Column(String(20), comment="续费谈判状态: not_started-未开始/in_progress-进行中/near_complete-接近完成/stalled-停滞")
    key_negotiating_points = Column(Text, comment="关键谈判要点记录")
    customer_budget_constraints = Column(Text, comment="客户预算限制说明")
    competing_vendors_considered = Column(Text, comment="正在考虑的竞品厂商JSON数组")
    our_unique_value_proposition = Column(Text, comment="我方独特价值主张说明")
    risk_of_churn_score = Column(Integer, default=0, comment="流失风险评分 0-100分，分数越高风险越大")
    churn_risk_factors = Column(Text, comment="流失风险因素JSON数组")
    revenue_impact_if_lost = Column(DECIMAL(15, 2), comment="若流失造成的年度收入影响")
    lcv_lifetime_customer_value = Column(DECIMAL(16, 2), comment="客户生命周期总价值LCV")
    historical_total_revenue = Column(DECIMAL(16, 2), comment="历史累计收入总额")
    historical_contract_count = Column(Integer, default=0, comment="历史合同总数")
    avg_contract_length_months = Column(DECIMAL(6, 2), comment="平均合同期限（月数）")
    usage_statistics = Column(Text, comment="使用统计详情")
    feature_adoption_rate = Column(Integer, comment="功能采用率百分比 0-100")
    support_ticket_trend = Column(String(20), comment="工单趋势: improving-改善中/stable-稳定/worsening-恶化")
    customer_health_score = Column(Integer, default=0, comment="客户健康度综合评分 0-100")
    account_growth_potential = Column(String(20), comment="账户增长潜力: high-高/medium-中/low-低")
    expansion_opportunities = Column(Text, comment="业务扩展机会描述")
    special_terms_requested = Column(Text, comment="客户申请的特殊条款")
    previous_renewals_history = Column(Text, comment="历史续费记录JSON数组，每项含renewal_date/renewal_amount/renewal_term_months/discount_percent/notes")
    renewal_forecast_confidence = Column(String(20), comment="续费预测置信度: high-高/medium-中/low-低")
    internal_approval_required = Column(Boolean, default=False, comment="是否需要内部审批")
    approved_by_id = Column(BigInteger, ForeignKey("user.id"), comment="审批人ID")
    approval_notes = Column(Text, comment="审批备注")

    contract = relationship("Contract", foreign_keys=[contract_id])
    customer = relationship("Customer", foreign_keys=[customer_id])
    owner = relationship("User", foreign_keys=[owner_id])
    approver = relationship("User", foreign_keys=[approved_by_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class QuotationEnhanced(BaseMixin, Base):
    """报价管理增强表 - 在原Quotation基础上扩展30个专业字段"""
    __tablename__ = "quotation_enhanced"
    __table_args__ = (
        Index('ix_quotation_enhanced_customer', 'customer_id'),
        Index('ix_quotation_enhanced_status', 'quotation_status'),
        Index('ix_quotation_enhanced_version', 'parent_quotation_id', 'quotation_version'),
    )

    customer_id = Column(BigInteger, ForeignKey("customer.id"), nullable=False, comment="关联客户ID")
    opportunity_id = Column(BigInteger, ForeignKey("opportunity.id"), comment="商机ID")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人ID")

    quotation_version = Column(Integer, default=1, comment="报价版本号，默认为1，每次修订递增")
    parent_quotation_id = Column(BigInteger, ForeignKey("quotation_enhanced.id"), comment="父报价ID，用于版本追溯")
    quotation_status = Column(String(20), comment="报价状态: draft-草稿/sent-已发送/under_review-审核中/accepted-已接受/rejected-已拒绝/expired-已过期/withdrawn-已撤回/superseeded-已被替代/archive-归档")
    currency = Column(String(10), default="CNY", comment="币种代码，默认CNY人民币")
    exchange_rate = Column(Float, default=1.0, comment="汇率，默认1.0表示本币")
    tax_rate = Column(DECIMAL(5, 2), comment="税率百分比")
    tax_amount = Column(DECIMAL(14, 2), default=0, comment="税额")
    grand_total = Column(DECIMAL(16, 2), default=0, comment="报价总金额（含税）")
    cost_breakdown = Column(Text, comment="成本分解JSON，包含各分类成本明细")
    total_cost = Column(DECIMAL(16, 2), default=0, comment="总成本")
    gross_profit = Column(DECIMAL(16, 2), default=0, comment="毛利润")
    profit_margin_percent = Column(DECIMAL(6, 2), default=0, comment="利润率百分比")
    margin_warning = Column(Boolean, default=False, comment="毛利预警标记，低于目标毛利率时自动置True")
    discount_type = Column(String(20), comment="折扣方式: percent-按比例/fixed-固定金额/tiered-阶梯折扣")
    discount_reason = Column(String(500), comment="折扣原因说明")
    valid_from = Column(Date, comment="报价生效日期")
    pricing_strategy = Column(String(20), comment="定价策略: standard-标准/premium-高端/economy-经济/custom-自定义")
    payment_terms = Column(Text, comment="付款条款说明")
    delivery_terms = Column(Text, comment="交付条款说明")
    warranty_terms = Column(Text, comment="质保条款说明")
    support_included = Column(Boolean, default=False, comment="是否包含技术支持服务")
    training_included = Column(Boolean, default=False, comment="是否包含培训服务")
    customization_details = Column(Text, comment="定制化需求详情")
    competitor_comparison = Column(Text, comment="竞品对比分析JSON")
    internal_notes = Column(Text, comment="内部备注")
    version_changes_log = Column(Text, comment="版本变更日志")
    approval_status = Column(String(20), default="not_required", comment="审批状态: not_required-无需审批/pending-待审批/approved-已通过/rejected-已拒绝")
    approval_history = Column(Text, comment="审批历史JSON数组，每项含approver_id/action/comment/approved_at")
    pdf_generated_path = Column(String(500), comment="生成的PDF文件存储路径")
    sent_via = Column(String(20), comment="发送方式: email-邮件/manual-手动/portal-门户/api-接口")
    view_count = Column(Integer, default=0, comment="查看次数")
    last_viewed_time = Column(DateTime, comment="最后查看时间")

    customer = relationship("Customer", foreign_keys=[customer_id])
    opportunity = relationship("Opportunity", foreign_keys=[opportunity_id])
    owner = relationship("User", foreign_keys=[owner_id])
    parent_quotation = relationship("QuotationEnhanced", remote_side='QuotationEnhanced.id', foreign_keys=[parent_quotation_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
