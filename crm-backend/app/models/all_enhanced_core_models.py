"""
完整8模块增强ORM模型统一文件
包含：LeadEnhanced, OpportunityEnhanced, ContractEnhanced, DeliveryEnhanced, FollowUpEnhanced, RenewalEnhanced, QuotationEnhanced, ReminderEnhanced
基于原始模型的扩展版本，新增企业级专业字段体系
"""

from sqlalchemy import Column, String, Integer, BigInteger, DateTime, Date, Text, DECIMAL, Float, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.models.base import BaseMixin
from app.core.database import Base


class LeadEnhanced(BaseMixin, Base):
    """线索管理增强表 - 在原Lead基础上扩展22个专业字段"""
    __tablename__ = "lead_enhanced"
    __table_args__ = (
        Index('ix_lead_enhanced_owner_status', 'owner_id', 'status'),
        Index('ix_lead_enhanced_score', 'lead_score'),
        Index('ix_lead_enhanced_source', 'utm_source'),
    )

    company_name = Column(String(300), index=True, nullable=False, comment="企业名称")
    entid = Column(String(100), comment="RiskBird企业ID")
    contact_person = Column(String(100), comment="联系人")
    phone = Column(String(50), comment="联系电话")
    email = Column(String(100), comment="邮箱")
    position = Column(String(100), comment="职位")
    source = Column(String(100), index=True, comment="来源渠道")
    industry = Column(String(100), comment="行业")
    province = Column(String(50), comment="省份")
    city = Column(String(50), comment="城市")
    address = Column(String(500), comment="地址")
    level = Column(String(10), index=True, comment="线索等级 A/B/C/D")
    status = Column(Integer, default=0, index=True, comment="状态 0-新建 1-已联系 2-已转化 3-无效")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    remark = Column(Text, comment="备注")
    convert_time = Column(DateTime, comment="转化时间")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), comment="转化后的客户ID")

    company_industry = Column(String(50), comment="公司所属细分行业")
    company_scale = Column(String(20), comment="公司规模 微型/小型/中型/大型/超大型")
    budget_range_min = Column(DECIMAL(12, 2), comment="预算范围最小值")
    budget_range_max = Column(DECIMAL(12, 2), comment="预算范围最大值")
    lead_score = Column(Integer, default=0, comment="线索评分 0-100分，综合评估线索质量")
    quality_grade = Column(String(10), comment="质量等级 A-优质/B-良好/C-一般/D-低质")
    tags = Column(Text, default="[]", comment="标签JSON数组")
    is_decision_maker = Column(Boolean, default=False, comment="是否为决策者")
    decision_role = Column(String(100), comment="决策角色 CEO/CTO/CFO/采购经理/部门负责人")
    contact_wechat = Column(String(50), comment="微信号")
    contact_qq = Column(String(20), comment="QQ号")
    website = Column(String(200), comment="公司网站")
    employee_count = Column(Integer, comment="企业员工人数")
    annual_revenue = Column(DECIMAL(14, 2), comment="企业年营收（万元）")
    last_activity_time = Column(DateTime, comment="最后活动时间")
    activity_count = Column(Integer, default=0, comment="活动次数统计")
    conversion_probability = Column(Float, default=0.0, comment="转化概率 0.0-1.0")
    assigned_time = Column(DateTime, comment="分配给销售的时间")
    source_campaign = Column(String(100), comment="来源营销活动名称")
    source_detail = Column(String(200), comment="来源详细信息")
    utm_source = Column(String(100), comment="UTM来源标识")
    utm_medium = Column(String(100), comment="UTM媒介标识")
    hot_level = Column(String(10), comment="热度等级 boiling-沸腾/hot-热/warm-温/cold-冷")

    owner = relationship("User", foreign_keys=[owner_id])
    converted_customer = relationship("Customer", foreign_keys=[customer_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class OpportunityEnhanced(BaseMixin, Base):
    """商机管理增强表 - 在原Opportunity基础上扩展30个专业字段"""
    __tablename__ = "opportunity_enhanced"
    __table_args__ = (
        Index('ix_opp_enhanced_customer_status', 'customer_id', 'status'),
        Index('ix_opp_enhanced_owner_stage', 'owner_id', 'opportunity_stage'),
        Index('ix_opp_enhanced_stage_prob', 'opportunity_stage', 'win_probability'),
    )

    name = Column(String(200), nullable=False, comment="商机名称")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), nullable=False, comment="客户ID")
    amount = Column(DECIMAL(15, 2), comment="预计金额")
    stage = Column(String(50), index=True, comment="阶段 需求确认/方案报价/谈判审核/赢单/输单")
    probability = Column(Integer, comment="成功率")
    expected_close_date = Column(Date, comment="预计成交日期")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    product_info = Column(Text, comment="产品信息")
    remark = Column(Text, comment="备注")
    status = Column(Integer, default=0, index=True, comment="状态 0-进行中 1-已成交 2-已关闭")
    close_date = Column(Date, comment="实际成交日期")
    close_reason = Column(String(50), comment="关闭原因 输单/客户放弃/预算取消/其他")
    close_note = Column(Text, comment="关闭说明")
    quotation_id = Column(BigInteger, ForeignKey("quotation.id"), comment="关联报价ID")

    opportunity_stage = Column(String(50), comment="商机阶段 qualification-资格确认/discovery-需求发现/solution-方案提案/negotiation-谈判协商/closing-成交收尾/closed_won-赢单/closed_lost-输单")
    win_probability = Column(Integer, default=0, comment="赢率百分比 0-100")
    opportunity_code = Column(String(50), comment="商机编码唯一标识")
    primary_pain_point = Column(String(200), comment="主要痛点描述")
    secondary_pain_points = Column(Text, comment="次要痛点列表JSON")
    current_solution = Column(Text, comment="当前使用的解决方案")
    decision_criteria = Column(Text, comment="决策标准JSON [{criterion,weight,importance}]")
    implementation_timeline = Column(String(200), comment="实施时间线期望")
    urgency_level = Column(String(20), comment="紧急程度 critical-紧急/high-高/medium-中/low-低")
    competitor_info = Column(Text, default="[]", comment="竞争对手信息JSON数组")
    our_advantages = Column(Text, comment="我方优势分析")
    weak_points = Column(Text, comment="我方劣势/弱点分析")
    main_competitor = Column(String(100), comment="主要竞争对手名称")
    competitive_strategy = Column(Text, comment="竞争策略说明")
    key_decision_makers = Column(Text, default="[]", comment="关键决策人JSON [{name,role,influence,perspective}]")
    economic_buyer = Column(String(100), comment="经济决策者姓名")
    technical_buyer = Column(String(100), comment="技术决策者姓名")
    coach = Column(String(100), comment="内部教练/支持者姓名")
    user_buyer = Column(String(100), comment="最终用户代表姓名")
    decision_process_type = Column(String(50), comment="决策流程类型 consensus-共识式/autocratic-独裁式/committee-委员会制")
    total_deal_value = Column(DECIMAL(16, 2), comment="总交易价值含增购潜力")
    customer_ltv_estimate = Column(DECIMAL(16, 2), comment="客户生命周期价值估算")
    one_time_value = Column(DECIMAL(14, 2), comment="一次性收入价值")
    recurring_annual_value = Column(DECIMAL(14, 2), comment="年度经常性收入ARR")
    deal_margin_percent = Column(Float, default=0.0, comment="交易利润率百分比")
    last_activity_date = Column(Date, comment="最后跟进日期")
    last_activity_type = Column(String(50), comment="最后跟进类型 call/email/meeting/demo/proposal")
    days_since_last_contact = Column(Integer, default=0, comment="距上次联系天数")
    billing_model = Column(String(30), comment="计费模式 upfront-一次性/subscription-订阅/per_user-按用户/hybrid-混合")
    payment_terms = Column(Text, comment="付款条款详细说明")
    contract_length_months = Column(Integer, comment="合同期限月数")
    discount_reason = Column(String(500), comment="折扣原因说明")
    technical_complexity = Column(String(20), comment="技术复杂度 low-低/medium-中/high-高/very_high-极高")
    implementation_risk = Column(String(20), comment="实施风险等级 low-低/medium-中/high-高")
    data_migration_needed = Column(Boolean, default=False, comment="是否需要数据迁移")
    integration_with_existing_systems = Column(Text, default="[]", comment="需集成的现有系统JSON")
    support_level_required = Column(String(20), comment="所需支持级别 basic-基础/standard-标准/premium-高级/enterprise-企业级")
    training_hours_estimated = Column(Integer, comment="预估培训小时数")
    custom_requirements = Column(Text, default="[]", comment="定制化需求JSON列表")
    buying_timeline = Column(String(100), comment="采购时间表 immediate-立即/q1-q4季度/next_year-明年/undefined-未定")
    budget_approved = Column(Boolean, default=False, comment="预算是否已批准")
    procurement_process = Column(String(50), comment="采购流程 standard-标准/rfp-招标/direct-直接/consortium-联合")
    legal_review_required = Column(Boolean, default=False, comment="是否需要法务审核")
    it_security_review = Column(Boolean, default=False, comment="是否需要IT安全审核")
    stakeholder_map = Column(Text, default="{}", comment="利益相关者地图JSON")
    expected_annual_contract_value = Column(DECIMAL(14, 2), comment="预期年度合同金额ACV")

    customer = relationship("Customer", foreign_keys=[customer_id])
    owner = relationship("User", foreign_keys=[owner_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class ContractEnhanced(BaseMixin, Base):
    """合同管理增强表 - 在原Contract基础上扩展34个专业字段"""
    __tablename__ = "contract_enhanced"
    __table_args__ = (
        Index('ix_contract_enhanced_customer_status', 'customer_id', 'status'),
        Index('ix_contract_enhanced_owner_type', 'owner_id', 'contract_type'),
        Index('ix_contract_enhanced_payment', 'internal_approval_status'),
    )

    contract_no = Column(String(50), unique=True, comment="合同编号")
    contract_name = Column(String(200), nullable=False, comment="合同名称")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), nullable=False, comment="客户ID")
    opportunity_id = Column(BigInteger, ForeignKey("opportunity.id"), comment="商机ID")
    quotation_id = Column(BigInteger, ForeignKey("quotation.id"), comment="报价ID")
    contract_type = Column(String(50), comment="合同类型 销售/采购/服务")
    start_date = Column(Date, comment="开始日期")
    end_date = Column(Date, comment="结束日期")
    total_amount = Column(DECIMAL(15, 2), comment="合同金额")
    paid_amount = Column(DECIMAL(15, 2), default=0, comment="已付金额")
    status = Column(Integer, default=0, index=True, comment="状态 0-草稿 1-执行中 2-已完成 3-已终止")
    remark = Column(Text, comment="备注")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    file_path = Column(String(500), comment="合同文件路径")
    sign_date = Column(Date, comment="签订日期")
    payment_method = Column(String(50), default="银行转账", comment="付款方式 一次性/分期/预付/月结")
    contact_person = Column(String(100), comment="联系人")

    tax_rate = Column(DECIMAL(5, 2), comment="税率百分比 如6/9/13")
    tax_amount = Column(DECIMAL(14, 2), default=0, comment="税额")
    total_amount_with_tax = Column(DECIMAL(16, 2), comment="含税总金额")
    currency = Column(String(10), default="CNY", comment="币种代码 CNY/USD/EUR等")
    exchange_rate = Column(DECIMAL(12, 6), default=1.000000, comment="汇率")
    signing_location = Column(String(200), comment="签署地点")
    contract_template_id = Column(BigInteger, comment="合同模板ID")
    legal_entity_name = Column(String(200), comment="签约法人实体名称")
    taxpayer_id = Column(String(50), comment="纳税人识别号")
    bank_name = Column(String(100), comment="开户银行")
    bank_account = Column(String(50), comment="银行账号")
    payment_terms_detail = Column(Text, comment="付款条款详细说明")
    invoice_type = Column(String(20), comment="发票类型 增值税专用发票/增值税普通发票/电子发票")
    invoice_title = Column(String(200), comment="发票抬头")
    delivery_address = Column(String(500), comment="发票寄送地址")
    warranty_period_months = Column(Integer, default=12, comment="质保期月数")
    support_response_sla = Column(String(50), comment="服务响应SLA 4小时/8小时/24小时/48小时")
    penalty_clause = Column(Text, comment="违约金条款")
    termination_conditions = Column(Text, comment="终止条件说明")
    intellectual_property_clause = Column(Text, comment="知识产权条款")
    confidentiality_clause = Column(Text, comment="保密条款")
    data_processing_agreement = Column(Boolean, default=False, comment="是否有数据处理协议DPA")
    gdpr_compliant = Column(Boolean, default=False, comment="是否符合GDPR合规要求")
    auto_renewal = Column(Boolean, default=False, comment="是否自动续约")
    renewal_notice_days = Column(Integer, default=30, comment="续约提前通知天数")
    early_termination_fee = Column(DECIMAL(12, 2), default=0, comment="提前终止违约金")
    price_adjustment_clause = Column(Text, comment="价格调整条款")
    milestone_payments = Column(Text, default="[]", comment="里程碑付款计划JSON [{milestone,amount,date,status}]")
    paid_installments = Column(Integer, default=0, comment="已付款期数")
    next_payment_date = Column(Date, comment="下一笔付款日期")
    next_payment_amount = Column(DECIMAL(12, 2), comment="下一笔付款金额")
    overdue_amount = Column(DECIMAL(12, 2), default=0, comment="逾期未付金额")
    overdue_days = Column(Integer, default=0, comment="逾期天数")
    internal_approval_status = Column(String(20), default="not_required", comment="内部审批状态 not_required/pending/approved/rejected")
    e_sign_platform = Column(String(50), comment="电子签章平台 法大大/e签宝/上上签/DocuSign")
    e_sign_status = Column(String(20), default="not_started", comment="电子签状态 not_started/in_progress/completed/failed")
    e_sign_document_url = Column(String(500), comment="电子签文档URL")
    signed_pdf_path = Column(String(500), comment="签署后PDF存储路径")

    customer = relationship("Customer", foreign_keys=[customer_id])
    owner = relationship("User", foreign_keys=[owner_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class DeliveryEnhanced(BaseMixin, Base):
    """交付管理增强表 - 在原Delivery基础上扩展33个专业字段"""
    __tablename__ = "delivery_enhanced"
    __table_args__ = (
        Index('ix_delivery_enhanced_contract_status', 'contract_id', 'status'),
        Index('ix_delivery_enhanced_phase', 'delivery_phase'),
        Index('ix_delivery_enhanced_manager', 'project_manager_id'),
    )

    delivery_no = Column(String(50), unique=True, comment="交付单号")
    contract_id = Column(BigInteger, ForeignKey("contract.id"), nullable=False, comment="合同ID")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), comment="客户ID")
    delivery_type = Column(String(50), comment="交付类型 软件交付/硬件发货/服务交付")
    delivery_date = Column(Date, comment="交付日期")
    status = Column(Integer, default=0, index=True, comment="状态 0-待交付 1-交付中 2-已交付 3-已验收")
    remark = Column(Text, comment="备注")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    accept_date = Column(Date, comment="验收日期")
    accept_status = Column(Integer, default=0, comment="验收状态 0-未验收 1-已通过 2-未通过")

    project_manager_id = Column(BigInteger, ForeignKey("user.id"), comment="项目经理ID")
    planned_start_date = Column(Date, comment="计划开始日期")
    planned_end_date = Column(Date, comment="计划结束日期")
    actual_start_date = Column(Date, comment="实际开始日期")
    actual_end_date = Column(Date, comment="实际结束日期")
    progress_percentage = Column(Integer, default=0, comment="进度百分比 0-100")
    delivery_phase = Column(String(50), comment="当前交付阶段 initiation-启动/planning-规划/execution-执行/monitoring-监控/closing-收尾")
    priority = Column(String(20), comment="优先级 critical-紧急/high-高/medium-中/low-低")
    complexity_rating = Column(Integer, default=3, comment="复杂度评级 1-极简/2-简单/3-中等/4-复杂/5-极复杂")
    estimated_effort_hours = Column(Float, comment="预估工时（小时）")
    actual_effort_spent = Column(Float, default=0.0, comment="实际已用工时（小时）")
    team_members = Column(Text, default="[]", comment="团队成员JSON [{user_id,name,role,allocation_percent}]")
    deliverables_list = Column(Text, default="[]", comment="交付物清单JSON [{name,type,status,due_date,actual_date}]")
    milestones = Column(Text, default="[]", comment="里程碑列表JSON [{name,planned_date,actual_date,status,progress}]")
    risk_items = Column(Text, default="[]", comment="风险项列表JSON [{name,probability,impact,mitigation,status}]")
    issues_list = Column(Text, default="[]", comment="问题列表JSON [{title,priority,status,assigned_to,created_date,resolution}]")
    quality_score = Column(Integer, default=0, comment="质量评分 0-100")
    customer_satisfaction_score = Column(Integer, default=3, comment="客户满意度评分 1-5分")
    acceptance_criteria = Column(Text, comment="验收标准说明")
    test_plan_document_url = Column(String(500), comment="测试计划文档URL")
    user_training_materials_url = Column(String(500), comment="用户培训资料URL")
    deployment_checklist_status = Column(String(20), default="not_started", comment="部署检查清单状态 not_started/in_progress/completed")
    go_live_checkpoint_status = Column(String(20), default="not_started", comment="上线检查点状态 not_started/passed/failed/pending")
    post_go_live_support_end_date = Column(Date, comment="上线后支持结束日期")
    knowledge_transfer_completed = Column(Boolean, default=False, comment="知识转移是否完成")
    documentation_delivered = Column(Boolean, default=False, comment="文档是否已交付")
    final_report_submitted = Column(Boolean, default=False, comment="最终报告是否提交")
    lessons_learned = Column(Text, comment="经验教训总结")
    cost_variance_percentage = Column(Float, default=0.0, comment="成本偏差百分比 正值为超支")
    schedule_variance_days = Column(Integer, default=0, comment="进度偏差天数 正值为延期")
    planned_duration_days = Column(Integer, comment="计划工期天数")
    risk_level = Column(String(20), comment="风险级别 low-低/medium-中/high-高/critical-严重")
    milestone_completion_rate = Column(Float, default=0.0, comment="里程碑完成率 0.0-1.0")
    status_note = Column(Text, comment="状态备注说明")

    contract = relationship("Contract", foreign_keys=[contract_id])
    customer = relationship("Customer", foreign_keys=[customer_id])
    owner = relationship("User", foreign_keys=[owner_id])
    project_manager = relationship("User", foreign_keys=[project_manager_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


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


class ReminderEnhanced(BaseMixin, Base):
    """增强版日程提醒表 - 支持33个扩展字段"""
    __tablename__ = "reminder_enhanced"
    __table_args__ = (
        Index('ix_reminder_enhanced_owner_status', 'owner_id', 'status'),
        Index('ix_reminder_enhanced_category_time', 'reminder_category', 'start_time'),
        Index('ix_reminder_enhanced_priority', 'priority_level'),
        Index('ix_reminder_enhanced_parent', 'parent_reminder_id'),
    )

    title = Column(String(200), nullable=False, comment="提醒标题")
    content = Column(Text, comment="提醒内容详情")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人ID")
    status = Column(Integer, default=0, index=True, comment="状态 0-待处理 1-已完成 2-已取消 3-已忽略")

    reminder_category = Column(String(50), comment="提醒分类 meeting-会议/task-任务/followup-跟进/deadline-截止日/personal-个人/birthday-生日/anniversary-纪念日/payment-付款/contract_renewal-合同续费/license_expiry-许可证到期")
    priority_level = Column(String(20), default="medium", comment="优先级 low-低/medium-中/high-高/urgent-紧急/critical-严重")
    start_time = Column(DateTime, comment="事件开始时间")
    end_time = Column(DateTime, comment="事件结束时间")
    all_day_event = Column(Boolean, default=False, comment="是否为全天事件")
    location = Column(String(200), comment="事件地点")
    online_meeting_url = Column(String(500), comment="在线会议链接URL")
    online_meeting_platform = Column(String(20), comment="在线会议平台 zoom-Zoom/teams-Microsoft Teams/meet-Google Meet/wechat-微信会议/dingtalk-钉钉会议/feishu-飞书会议/custom-自定义")
    attendees = Column(Text, default="[]", comment="参会人员JSON数组 [{id,name,email,required}]")
    description = Column(Text, comment="详细描述说明")
    preparation_notes = Column(Text, comment="准备事项备注")

    recurrence_enabled = Column(Boolean, default=False, comment="是否启用重复规则")
    recurrence_frequency = Column(String(10), comment="重复频率 DAILY-每日/WEEKLY-每周/MONTHLY-每月/YEARLY-每年")
    recurrence_interval = Column(Integer, default=1, comment="重复间隔 默认1表示每次")
    recurrence_end_date = Column(Date, comment="重复结束日期")
    recurrence_count = Column(Integer, comment="重复次数限制 0表示无限次")

    reminder_advance_minutes = Column(Integer, default=15, comment="提前通知分钟数 可选值[15,30,60,120,1440] 默认15分钟")
    notification_channels = Column(Text, default='["system"]', comment="通知渠道JSON数组 [system/email/sms/wechat/dingtalk/feishu/webhook]")
    notification_sent_count = Column(Integer, default=0, comment="已发送通知次数")
    last_notification_time = Column(DateTime, comment="最后通知发送时间")

    completion_deadline = Column(DateTime, comment="完成截止时间")
    completed_time = Column(DateTime, comment="实际完成时间")
    completion_note = Column(Text, comment="完成时的备注说明")
    sub_tasks = Column(Text, default="[]", comment="子任务JSON数组")

    parent_reminder_id = Column(BigInteger, ForeignKey("reminder_enhanced.id"), comment="父提醒ID 用于重复提醒关联")
    dependency_rule = Column(String(20), comment="依赖规则 start_after-在父任务后开始/end_with-与父任务同时结束")

    calendar_sync_status = Column(String(20), default="not_synced", comment="日历同步状态 not_synced-未同步/synced-已同步/failed-同步失败")
    external_calendar_id = Column(String(200), comment="外部日历事件ID")
    google_calendar_event_id = Column(String(200), comment="Google Calendar事件ID")
    outlook_event_id = Column(String(200), comment="Outlook日历事件ID")

    created_from_template = Column(Boolean, default=False, comment="是否从模板创建")
    template_id = Column(BigInteger, comment="来源模板ID")
    repeat_until_condition = Column(String(20), comment="重复终止条件 date-按日期/count-按次数/forever-永久")

    owner = relationship("User", foreign_keys=[owner_id])
    parent_reminder = relationship("ReminderEnhanced", remote_side="ReminderEnhanced.id", foreign_keys=[parent_reminder_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
