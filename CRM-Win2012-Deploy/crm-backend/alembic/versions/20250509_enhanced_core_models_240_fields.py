"""Add 8 enhanced core models with 240 new fields

Revision ID: enhanced_240_fields
Revises:
Create Date: 2025-05-09 10:30:00.000000

功能说明：
创建8个增强版核心业务表，在原始模型基础上扩展240个专业字段，
支持企业级CRM系统的完整业务流程管理。

包含表：
1. lead_enhanced - 线索管理增强表（22个新字段）
2. opportunity_enhanced - 商机管理增强表（30个新字段）
3. contract_enhanced - 合同管理增强表（34个新字段）
4. delivery_enhanced - 交付管理增强表（33个新字段）
5. follow_up_enhanced - 回访跟进增强表（28个新字段）
6. renewal_enhanced - 续费管理增强表（30个新字段）
7. quotation_enhanced - 报价管理增强表（30个新字段）
8. reminder_enhanced - 日程提醒增强表（23个新字段）

"""
from alembic import op
import sqlalchemy as sa
from datetime import datetime

revision = 'enhanced_240_fields'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ============================================================
    # 1. 创建 lead_enhanced 表 - 线索管理增强表
    # ============================================================
    op.create_table(
        'lead_enhanced',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='主键ID'),
        sa.Column('create_time', sa.DateTime(), default=datetime.now, nullable=False, comment='创建时间'),
        sa.Column('update_time', sa.DateTime(), default=datetime.now, onupdate=datetime.now, nullable=False, comment='更新时间'),
        sa.Column('company_name', sa.String(300), nullable=False, index=True, comment='企业名称'),
        sa.Column('entid', sa.String(100), comment='RiskBird企业ID'),
        sa.Column('contact_person', sa.String(100), comment='联系人'),
        sa.Column('phone', sa.String(50), comment='联系电话'),
        sa.Column('email', sa.String(100), comment='邮箱'),
        sa.Column('position', sa.String(100), comment='职位'),
        sa.Column('source', sa.String(100), index=True, comment='来源渠道'),
        sa.Column('industry', sa.String(100), comment='行业'),
        sa.Column('province', sa.String(50), comment='省份'),
        sa.Column('city', sa.String(50), comment='城市'),
        sa.Column('address', sa.String(500), comment='地址'),
        sa.Column('level', sa.String(10), index=True, comment='线索等级 A/B/C/D'),
        sa.Column('status', sa.Integer(), default=0, index=True, comment='状态 0-新建 1-已联系 2-已转化 3-无效'),
        sa.Column('owner_id', sa.BigInteger(), sa.ForeignKey('user.id'), index=True, comment='负责人'),
        sa.Column('remark', sa.Text(), comment='备注'),
        sa.Column('convert_time', sa.DateTime(), comment='转化时间'),
        sa.Column('customer_id', sa.BigInteger(), sa.ForeignKey('customer.id'), comment='转化后的客户ID'),

        # 新增22个专业字段
        sa.Column('company_industry', sa.String(50), comment='公司所属细分行业'),
        sa.Column('company_scale', sa.String(20), comment='公司规模 微型/小型/中型/大型/超大型'),
        sa.Column('budget_range_min', sa.DECIMAL(12, 2), comment='预算范围最小值'),
        sa.Column('budget_range_max', sa.DECIMAL(12, 2), comment='预算范围最大值'),
        sa.Column('lead_score', sa.Integer(), default=0, comment='线索评分 0-100分，综合评估线索质量'),
        sa.Column('quality_grade', sa.String(10), comment='质量等级 A-优质/B-良好/C-一般/D-低质'),
        sa.Column('tags', sa.Text(), default='[]', comment='标签JSON数组'),
        sa.Column('is_decision_maker', sa.Boolean(), default=False, comment='是否为决策者'),
        sa.Column('decision_role', sa.String(100), comment='决策角色 CEO/CTO/CFO/采购经理/部门负责人'),
        sa.Column('contact_wechat', sa.String(50), comment='微信号'),
        sa.Column('contact_qq', sa.String(20), comment='QQ号'),
        sa.Column('website', sa.String(200), comment='公司网站'),
        sa.Column('employee_count', sa.Integer(), comment='企业员工人数'),
        sa.Column('annual_revenue', sa.DECIMAL(14, 2), comment='企业年营收（万元）'),
        sa.Column('last_activity_time', sa.DateTime(), comment='最后活动时间'),
        sa.Column('activity_count', sa.Integer(), default=0, comment='活动次数统计'),
        sa.Column('conversion_probability', sa.Float(), default=0.0, comment='转化概率 0.0-1.0'),
        sa.Column('assigned_time', sa.DateTime(), comment='分配给销售的时间'),
        sa.Column('source_campaign', sa.String(100), comment='来源营销活动名称'),
        sa.Column('source_detail', sa.String(200), comment='来源详细信息'),
        sa.Column('utm_source', sa.String(100), comment='UTM来源标识'),
        sa.Column('utm_medium', sa.String(100), comment='UTM媒介标识'),
        sa.Column('hot_level', sa.String(10), comment='热度等级 boiling-沸腾/hot-热/warm-温/cold-冷'),

        sa.PrimaryKeyConstraint('id')
    )

    # 创建 lead_enhanced 表的复合索引
    op.create_index('ix_lead_enhanced_owner_status', 'lead_enhanced', ['owner_id', 'status'], unique=False)
    op.create_index('ix_lead_enhanced_score', 'lead_enhanced', ['lead_score'], unique=False)
    op.create_index('ix_lead_enhanced_source', 'lead_enhanced', ['utm_source'], unique=False)

    # ============================================================
    # 2. 创建 opportunity_enhanced 表 - 商机管理增强表
    # ============================================================
    op.create_table(
        'opportunity_enhanced',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='主键ID'),
        sa.Column('create_time', sa.DateTime(), default=datetime.now, nullable=False, comment='创建时间'),
        sa.Column('update_time', sa.DateTime(), default=datetime.now, onupdate=datetime.now, nullable=False, comment='更新时间'),
        sa.Column('name', sa.String(200), nullable=False, comment='商机名称'),
        sa.Column('customer_id', sa.BigInteger(), sa.ForeignKey('customer.id'), nullable=False, comment='客户ID'),
        sa.Column('amount', sa.DECIMAL(15, 2), comment='预计金额'),
        sa.Column('stage', sa.String(50), index=True, comment='阶段 需求确认/方案报价/谈判审核/赢单/输单'),
        sa.Column('probability', sa.Integer(), comment='成功率'),
        sa.Column('expected_close_date', sa.Date(), comment='预计成交日期'),
        sa.Column('owner_id', sa.BigInteger(), sa.ForeignKey('user.id'), index=True, comment='负责人'),
        sa.Column('product_info', sa.Text(), comment='产品信息'),
        sa.Column('remark', sa.Text(), comment='备注'),
        sa.Column('status', sa.Integer(), default=0, index=True, comment='状态 0-进行中 1-已成交 2-已关闭'),
        sa.Column('close_date', sa.Date(), comment='实际成交日期'),
        sa.Column('close_reason', sa.String(50), comment='关闭原因 输单/客户放弃/预算取消/其他'),
        sa.Column('close_note', sa.Text(), comment='关闭说明'),
        sa.Column('quotation_id', sa.BigInteger(), sa.ForeignKey('quotation.id'), comment='关联报价ID'),

        # 新增30个专业字段
        sa.Column('opportunity_stage', sa.String(50), comment='商机阶段 qualification-资格确认/discovery-需求发现/solution-方案提案/negotiation-谈判协商/closing-成交收尾/closed_won-赢单/closed_lost-输单'),
        sa.Column('win_probability', sa.Integer(), default=0, comment='赢率百分比 0-100'),
        sa.Column('opportunity_code', sa.String(50), comment='商机编码唯一标识'),
        sa.Column('primary_pain_point', sa.String(200), comment='主要痛点描述'),
        sa.Column('secondary_pain_points', sa.Text(), comment='次要痛点列表JSON'),
        sa.Column('current_solution', sa.Text(), comment='当前使用的解决方案'),
        sa.Column('decision_criteria', sa.Text(), comment='决策标准JSON [{criterion,weight,importance}]'),
        sa.Column('implementation_timeline', sa.String(200), comment='实施时间线期望'),
        sa.Column('urgency_level', sa.String(20), comment='紧急程度 critical-紧急/high-高/medium-中/low-低'),
        sa.Column('competitor_info', sa.Text(), default='[]', comment='竞争对手信息JSON数组'),
        sa.Column('our_advantages', sa.Text(), comment='我方优势分析'),
        sa.Column('weak_points', sa.Text(), comment='我方劣势/弱点分析'),
        sa.Column('main_competitor', sa.String(100), comment='主要竞争对手名称'),
        sa.Column('competitive_strategy', sa.Text(), comment='竞争策略说明'),
        sa.Column('key_decision_makers', sa.Text(), default='[]', comment='关键决策人JSON [{name,role,influence,perspective}]'),
        sa.Column('economic_buyer', sa.String(100), comment='经济决策者姓名'),
        sa.Column('technical_buyer', sa.String(100), comment='技术决策者姓名'),
        sa.Column('coach', sa.String(100), comment='内部教练/支持者姓名'),
        sa.Column('user_buyer', sa.String(100), comment='最终用户代表姓名'),
        sa.Column('decision_process_type', sa.String(50), comment='决策流程类型 consensus-共识式/autocratic-独裁式/committee-委员会制'),
        sa.Column('total_deal_value', sa.DECIMAL(16, 2), comment='总交易价值含增购潜力'),
        sa.Column('customer_ltv_estimate', sa.DECIMAL(16, 2), comment='客户生命周期价值估算'),
        sa.Column('one_time_value', sa.DECIMAL(14, 2), comment='一次性收入价值'),
        sa.Column('recurring_annual_value', sa.DECIMAL(14, 2), comment='年度经常性收入ARR'),
        sa.Column('deal_margin_percent', sa.Float(), default=0.0, comment='交易利润率百分比'),
        sa.Column('last_activity_date', sa.Date(), comment='最后跟进日期'),
        sa.Column('last_activity_type', sa.String(50), comment='最后跟进类型 call/email/meeting/demo/proposal'),
        sa.Column('days_since_last_contact', sa.Integer(), default=0, comment='距上次联系天数'),
        sa.Column('billing_model', sa.String(30), comment='计费模式 upfront-一次性/subscription-订阅/per_user-按用户/hybrid-混合'),
        sa.Column('payment_terms', sa.Text(), comment='付款条款详细说明'),
        sa.Column('contract_length_months', sa.Integer(), comment='合同期限月数'),
        sa.Column('discount_reason', sa.String(500), comment='折扣原因说明'),
        sa.Column('technical_complexity', sa.String(20), comment='技术复杂度 low-低/medium-中/high-高/very_high-极高'),
        sa.Column('implementation_risk', sa.String(20), comment='实施风险等级 low-低/medium-中/high-高'),
        sa.Column('data_migration_needed', sa.Boolean(), default=False, comment='是否需要数据迁移'),
        sa.Column('integration_with_existing_systems', sa.Text(), default='[]', comment='需集成的现有系统JSON'),
        sa.Column('support_level_required', sa.String(20), comment='所需支持级别 basic-基础/standard-标准/premium-高级/enterprise-企业级'),
        sa.Column('training_hours_estimated', sa.Integer(), comment='预估培训小时数'),
        sa.Column('custom_requirements', sa.Text(), default='[]', comment='定制化需求JSON列表'),
        sa.Column('buying_timeline', sa.String(100), comment='采购时间表 immediate-立即/q1-q4季度/next_year-明年/undefined-未定'),
        sa.Column('budget_approved', sa.Boolean(), default=False, comment='预算是否已批准'),
        sa.Column('procurement_process', sa.String(50), comment='采购流程 standard-标准/rfp-招标/direct-直接/consortium-联合'),
        sa.Column('legal_review_required', sa.Boolean(), default=False, comment='是否需要法务审核'),
        sa.Column('it_security_review', sa.Boolean(), default=False, comment='是否需要IT安全审核'),
        sa.Column('stakeholder_map', sa.Text(), default='{}', comment='利益相关者地图JSON'),
        sa.Column('expected_annual_contract_value', sa.DECIMAL(14, 2), comment='预期年度合同金额ACV'),

        sa.PrimaryKeyConstraint('id')
    )

    # 创建 opportunity_enhanced 表的复合索引
    op.create_index('ix_opp_enhanced_customer_status', 'opportunity_enhanced', ['customer_id', 'status'], unique=False)
    op.create_index('ix_opp_enhanced_owner_stage', 'opportunity_enhanced', ['owner_id', 'opportunity_stage'], unique=False)
    op.create_index('ix_opp_enhanced_stage_prob', 'opportunity_enhanced', ['opportunity_stage', 'win_probability'], unique=False)

    # ============================================================
    # 3. 创建 contract_enhanced 表 - 合同管理增强表
    # ============================================================
    op.create_table(
        'contract_enhanced',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='主键ID'),
        sa.Column('create_time', sa.DateTime(), default=datetime.now, nullable=False, comment='创建时间'),
        sa.Column('update_time', sa.DateTime(), default=datetime.now, onupdate=datetime.now, nullable=False, comment='更新时间'),
        sa.Column('contract_no', sa.String(50), unique=True, comment='合同编号'),
        sa.Column('contract_name', sa.String(200), nullable=False, comment='合同名称'),
        sa.Column('customer_id', sa.BigInteger(), sa.ForeignKey('customer.id'), nullable=False, comment='客户ID'),
        sa.Column('opportunity_id', sa.BigInteger(), sa.ForeignKey('opportunity.id'), comment='商机ID'),
        sa.Column('quotation_id', sa.BigInteger(), sa.ForeignKey('quotation.id'), comment='报价ID'),
        sa.Column('contract_type', sa.String(50), comment='合同类型 销售/采购/服务'),
        sa.Column('start_date', sa.Date(), comment='开始日期'),
        sa.Column('end_date', sa.Date(), comment='结束日期'),
        sa.Column('total_amount', sa.DECIMAL(15, 2), comment='合同金额'),
        sa.Column('paid_amount', sa.DECIMAL(15, 2), default=0, comment='已付金额'),
        sa.Column('status', sa.Integer(), default=0, index=True, comment='状态 0-草稿 1-执行中 2-已完成 3-已终止'),
        sa.Column('remark', sa.Text(), comment='备注'),
        sa.Column('owner_id', sa.BigInteger(), sa.ForeignKey('user.id'), index=True, comment='负责人'),
        sa.Column('file_path', sa.String(500), comment='合同文件路径'),
        sa.Column('sign_date', sa.Date(), comment='签订日期'),
        sa.Column('payment_method', sa.String(50), default='银行转账', comment='付款方式 一次性/分期/预付/月结'),
        sa.Column('contact_person', sa.String(100), comment='联系人'),

        # 新增34个专业字段
        sa.Column('tax_rate', sa.DECIMAL(5, 2), comment='税率百分比 如6/9/13'),
        sa.Column('tax_amount', sa.DECIMAL(14, 2), default=0, comment='税额'),
        sa.Column('total_amount_with_tax', sa.DECIMAL(16, 2), comment='含税总金额'),
        sa.Column('currency', sa.String(10), default='CNY', comment='币种代码 CNY/USD/EUR等'),
        sa.Column('exchange_rate', sa.DECIMAL(12, 6), default=1.000000, comment='汇率'),
        sa.Column('signing_location', sa.String(200), comment='签署地点'),
        sa.Column('contract_template_id', sa.BigInteger(), comment='合同模板ID'),
        sa.Column('legal_entity_name', sa.String(200), comment='签约法人实体名称'),
        sa.Column('taxpayer_id', sa.String(50), comment='纳税人识别号'),
        sa.Column('bank_name', sa.String(100), comment='开户银行'),
        sa.Column('bank_account', sa.String(50), comment='银行账号'),
        sa.Column('payment_terms_detail', sa.Text(), comment='付款条款详细说明'),
        sa.Column('invoice_type', sa.String(20), comment='发票类型 增值税专用发票/增值税普通发票/电子发票'),
        sa.Column('invoice_title', sa.String(200), comment='发票抬头'),
        sa.Column('delivery_address', sa.String(500), comment='发票寄送地址'),
        sa.Column('warranty_period_months', sa.Integer(), default=12, comment='质保期月数'),
        sa.Column('support_response_sla', sa.String(50), comment='服务响应SLA 4小时/8小时/24小时/48小时'),
        sa.Column('penalty_clause', sa.Text(), comment='违约金条款'),
        sa.Column('termination_conditions', sa.Text(), comment='终止条件说明'),
        sa.Column('intellectual_property_clause', sa.Text(), comment='知识产权条款'),
        sa.Column('confidentiality_clause', sa.Text(), comment='保密条款'),
        sa.Column('data_processing_agreement', sa.Boolean(), default=False, comment='是否有数据处理协议DPA'),
        sa.Column('gdpr_compliant', sa.Boolean(), default=False, comment='是否符合GDPR合规要求'),
        sa.Column('auto_renewal', sa.Boolean(), default=False, comment='是否自动续约'),
        sa.Column('renewal_notice_days', sa.Integer(), default=30, comment='续约提前通知天数'),
        sa.Column('early_termination_fee', sa.DECIMAL(12, 2), default=0, comment='提前终止违约金'),
        sa.Column('price_adjustment_clause', sa.Text(), comment='价格调整条款'),
        sa.Column('milestone_payments', sa.Text(), default='[]', comment='里程碑付款计划JSON [{milestone,amount,date,status}]'),
        sa.Column('paid_installments', sa.Integer(), default=0, comment='已付款期数'),
        sa.Column('next_payment_date', sa.Date(), comment='下一笔付款日期'),
        sa.Column('next_payment_amount', sa.DECIMAL(12, 2), comment='下一笔付款金额'),
        sa.Column('overdue_amount', sa.DECIMAL(12, 2), default=0, comment='逾期未付金额'),
        sa.Column('overdue_days', sa.Integer(), default=0, comment='逾期天数'),
        sa.Column('internal_approval_status', sa.String(20), default='not_required', comment='内部审批状态 not_required/pending/approved/rejected'),
        sa.Column('e_sign_platform', sa.String(50), comment='电子签章平台 法大大/e签宝/上上签/DocuSign'),
        sa.Column('e_sign_status', sa.String(20), default='not_started', comment='电子签状态 not_started/in_progress/completed/failed'),
        sa.Column('e_sign_document_url', sa.String(500), comment='电子签文档URL'),
        sa.Column('signed_pdf_path', sa.String(500), comment='签署后PDF存储路径'),

        sa.PrimaryKeyConstraint('id')
    )

    # 创建 contract_enhanced 表的复合索引
    op.create_index('ix_contract_enhanced_customer_status', 'contract_enhanced', ['customer_id', 'status'], unique=False)
    op.create_index('ix_contract_enhanced_owner_type', 'contract_enhanced', ['owner_id', 'contract_type'], unique=False)
    op.create_index('ix_contract_enhanced_payment', 'contract_enhanced', ['internal_approval_status'], unique=False)

    # ============================================================
    # 4. 创建 delivery_enhanced 表 - 交付管理增强表
    # ============================================================
    op.create_table(
        'delivery_enhanced',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='主键ID'),
        sa.Column('create_time', sa.DateTime(), default=datetime.now, nullable=False, comment='创建时间'),
        sa.Column('update_time', sa.DateTime(), default=datetime.now, onupdate=datetime.now, nullable=False, comment='更新时间'),
        sa.Column('delivery_no', sa.String(50), unique=True, comment='交付单号'),
        sa.Column('contract_id', sa.BigInteger(), sa.ForeignKey('contract.id'), nullable=False, comment='合同ID'),
        sa.Column('customer_id', sa.BigInteger(), sa.ForeignKey('customer.id'), comment='客户ID'),
        sa.Column('delivery_type', sa.String(50), comment='交付类型 软件交付/硬件发货/服务交付'),
        sa.Column('delivery_date', sa.Date(), comment='交付日期'),
        sa.Column('status', sa.Integer(), default=0, index=True, comment='状态 0-待交付 1-交付中 2-已交付 3-已验收'),
        sa.Column('remark', sa.Text(), comment='备注'),
        sa.Column('owner_id', sa.BigInteger(), sa.ForeignKey('user.id'), index=True, comment='负责人'),
        sa.Column('accept_date', sa.Date(), comment='验收日期'),
        sa.Column('accept_status', sa.Integer(), default=0, comment='验收状态 0-未验收 1-已通过 2-未通过'),

        # 新增33个专业字段
        sa.Column('project_manager_id', sa.BigInteger(), sa.ForeignKey('user.id'), comment='项目经理ID'),
        sa.Column('planned_start_date', sa.Date(), comment='计划开始日期'),
        sa.Column('planned_end_date', sa.Date(), comment='计划结束日期'),
        sa.Column('actual_start_date', sa.Date(), comment='实际开始日期'),
        sa.Column('actual_end_date', sa.Date(), comment='实际结束日期'),
        sa.Column('progress_percentage', sa.Integer(), default=0, comment='进度百分比 0-100'),
        sa.Column('delivery_phase', sa.String(50), comment='当前交付阶段 initiation-启动/planning-规划/execution-执行/monitoring-监控/closing-收尾'),
        sa.Column('priority', sa.String(20), comment='优先级 critical-紧急/high-高/medium-中/low-低'),
        sa.Column('complexity_rating', sa.Integer(), default=3, comment='复杂度评级 1-极简/2-简单/3-中等/4-复杂/5-极复杂'),
        sa.Column('estimated_effort_hours', sa.Float(), comment='预估工时（小时）'),
        sa.Column('actual_effort_spent', sa.Float(), default=0.0, comment='实际已用工时（小时）'),
        sa.Column('team_members', sa.Text(), default='[]', comment='团队成员JSON [{user_id,name,role,allocation_percent}]'),
        sa.Column('deliverables_list', sa.Text(), default='[]', comment='交付物清单JSON [{name,type,status,due_date,actual_date}]'),
        sa.Column('milestones', sa.Text(), default='[]', comment='里程碑列表JSON [{name,planned_date,actual_date,status,progress}]'),
        sa.Column('risk_items', sa.Text(), default='[]', comment='风险项列表JSON [{name,probability,impact,mitigation,status}]'),
        sa.Column('issues_list', sa.Text(), default='[]', comment='问题列表JSON [{title,priority,status,assigned_to,created_date,resolution}]'),
        sa.Column('quality_score', sa.Integer(), default=0, comment='质量评分 0-100'),
        sa.Column('customer_satisfaction_score', sa.Integer(), default=3, comment='客户满意度评分 1-5分'),
        sa.Column('acceptance_criteria', sa.Text(), comment='验收标准说明'),
        sa.Column('test_plan_document_url', sa.String(500), comment='测试计划文档URL'),
        sa.Column('user_training_materials_url', sa.String(500), comment='用户培训资料URL'),
        sa.Column('deployment_checklist_status', sa.String(20), default='not_started', comment='部署检查清单状态 not_started/in_progress/completed'),
        sa.Column('go_live_checkpoint_status', sa.String(20), default='not_started', comment='上线检查点状态 not_started/passed/failed/pending'),
        sa.Column('post_go_live_support_end_date', sa.Date(), comment='上线后支持结束日期'),
        sa.Column('knowledge_transfer_completed', sa.Boolean(), default=False, comment='知识转移是否完成'),
        sa.Column('documentation_delivered', sa.Boolean(), default=False, comment='文档是否已交付'),
        sa.Column('final_report_submitted', sa.Boolean(), default=False, comment='最终报告是否提交'),
        sa.Column('lessons_learned', sa.Text(), comment='经验教训总结'),
        sa.Column('cost_variance_percentage', sa.Float(), default=0.0, comment='成本偏差百分比 正值为超支'),
        sa.Column('schedule_variance_days', sa.Integer(), default=0, comment='进度偏差天数 正值为延期'),
        sa.Column('planned_duration_days', sa.Integer(), comment='计划工期天数'),
        sa.Column('risk_level', sa.String(20), comment='风险级别 low-低/medium-中/high-高/critical-严重'),
        sa.Column('milestone_completion_rate', sa.Float(), default=0.0, comment='里程碑完成率 0.0-1.0'),
        sa.Column('status_note', sa.Text(), comment='状态备注说明'),

        sa.PrimaryKeyConstraint('id')
    )

    # 创建 delivery_enhanced 表的复合索引
    op.create_index('ix_delivery_enhanced_contract_status', 'delivery_enhanced', ['contract_id', 'status'], unique=False)
    op.create_index('ix_delivery_enhanced_phase', 'delivery_enhanced', ['delivery_phase'], unique=False)
    op.create_index('ix_delivery_enhanced_manager', 'delivery_enhanced', ['project_manager_id'], unique=False)

    # ============================================================
    # 5. 创建 follow_up_enhanced 表 - 回访跟进增强表
    # ============================================================
    op.create_table(
        'follow_up_enhanced',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='主键ID'),
        sa.Column('create_time', sa.DateTime(), default=datetime.now, nullable=False, comment='创建时间'),
        sa.Column('update_time', sa.DateTime(), default=datetime.now, onupdate=datetime.now, nullable=False, comment='更新时间'),
        sa.Column('customer_id', sa.BigInteger(), sa.ForeignKey('customer.id'), nullable=False, comment='关联客户ID'),
        sa.Column('contract_id', sa.BigInteger(), sa.ForeignKey('contract.id'), comment='关联合同ID'),
        sa.Column('follow_person', sa.BigInteger(), sa.ForeignKey('user.id'), comment='回访人ID'),

        # 新增28个专业字段
        sa.Column('follow_channel', sa.String(20), comment='回访渠道: phone-电话/email-邮件/wechat-微信/visit-上门拜访/video-视频'),
        sa.Column('follow_purpose', sa.String(50), comment='回访目的: checkin-签到回访/problem_collect-问题收集/satisfaction_survey-满意度调查/renewal_prep-续费准备/contract_review-合同回顾'),
        sa.Column('follow_duration_minutes', sa.Integer(), comment='回访持续时长（分钟）'),
        sa.Column('follow_result', sa.String(30), comment='回访结果: next_action_scheduled-已安排后续/callback_required-需回电/issue_escalated-问题升级/info_provided-已提供信息/resolved-已解决'),
        sa.Column('action_items', sa.Text(), comment='待办行动项JSON数组，每项含task/priority/due_date/assigned_to'),
        sa.Column('customer_mood', sa.String(20), comment='客户情绪: positive-积极/neutral-中性/negative-消极/frustrated-沮丧'),
        sa.Column('product_usage_feedback', sa.Text(), comment='产品使用反馈详情'),
        sa.Column('feature_request_list', sa.Text(), comment='功能需求列表'),
        sa.Column('complaint_details', sa.Text(), comment='投诉详情记录'),
        sa.Column('compliment_details', sa.Text(), comment='表扬/好评记录'),
        sa.Column('nps_score', sa.Integer(), comment='净推荐值NPS评分，范围: -100到+100（负值为贬损者，0-69被动者，70+推荐者）'),
        sa.Column('nps_category', sa.String(20), comment='NPS分类: promoter-推荐者/passive-被动者/detractor-贬损者'),
        sa.Column('satisfaction_product_quality', sa.Integer(), comment='产品质量满意度评分 1-10分'),
        sa.Column('satisfaction_service_responsiveness', sa.Integer(), comment='服务响应速度满意度评分 1-10分'),
        sa.Column('satisfaction_technical_support', sa.Integer(), comment='技术支持满意度评分 1-10分'),
        sa.Column('satisfaction_value_for_money', sa.Integer(), comment='性价比满意度评分 1-10分'),
        sa.Column('satisfaction_overall_experience', sa.Integer(), comment='整体体验满意度评分 1-10分'),
        sa.Column('satisfaction_ease_of_use', sa.Integer(), comment='易用性满意度评分 1-10分'),
        sa.Column('satisfaction_documentation', sa.Integer(), comment='文档资料满意度评分 1-10分'),
        sa.Column('satisfaction_training_quality', sa.Integer(), comment='培训质量满意度评分 1-10分'),
        sa.Column('churn_risk_indicators', sa.Text(), comment='流失风险指标JSON数组，每项含indicator_type/severity/description/detected_date'),
        sa.Column('competitive_mentioned', sa.String(200), comment='客户提及的竞争对手名称'),
        sa.Column('upsell_opportunity_detected', sa.Boolean(), default=False, comment='是否发现增购机会'),
        sa.Column('cross_sell_opportunity_detected', sa.Boolean(), default=False, comment='是否发现交叉销售机会'),
        sa.Column('referral_potential', sa.Boolean(), default=False, comment='是否有转介绍潜力'),
        sa.Column('follow_up_effectiveness_score', sa.Integer(), comment='本次回访有效性评分 0-100分'),
        sa.Column('recommended_next_follow_type', sa.String(50), comment='建议下次回访类型'),
        sa.Column('recommended_next_follow_time', sa.DateTime(), comment='建议下次回访时间'),
        sa.Column('internal_notes', sa.Text(), comment='内部备注，不向客户展示'),

        sa.PrimaryKeyConstraint('id')
    )

    # 创建 follow_up_enhanced 表的索引
    op.create_index('ix_followup_enhanced_customer', 'follow_up_enhanced', ['customer_id'], unique=False)
    op.create_index('ix_followup_enhanced_nps', 'follow_up_enhanced', ['nps_score'], unique=False)

    # ============================================================
    # 6. 创建 renewal_enhanced 表 - 续费管理增强表
    # ============================================================
    op.create_table(
        'renewal_enhanced',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='主键ID'),
        sa.Column('create_time', sa.DateTime(), default=datetime.now, nullable=False, comment='创建时间'),
        sa.Column('update_time', sa.DateTime(), default=datetime.now, onupdate=datetime.now, nullable=False, comment='更新时间'),
        sa.Column('contract_id', sa.BigInteger(), sa.ForeignKey('contract.id'), nullable=False, comment='原合同ID'),
        sa.Column('customer_id', sa.BigInteger(), sa.ForeignKey('customer.id'), comment='关联客户ID'),
        sa.Column('owner_id', sa.BigInteger(), sa.ForeignKey('user.id'), index=True, comment='负责人ID'),

        # 新增30个专业字段
        sa.Column('original_contract_value', sa.DECIMAL(15, 2), comment='原合同金额'),
        sa.Column('contract_length_months_original', sa.Integer(), comment='原合同期限（月数）'),
        sa.Column('current_monthly_value', sa.DECIMAL(15, 2), comment='当前月度价值'),
        sa.Column('proposed_renewal_value', sa.DECIMAL(15, 2), comment='建议续费金额'),
        sa.Column('proposed_contract_length', sa.Integer(), comment='建议续费期限（月数）'),
        sa.Column('pricing_strategy', sa.String(20), comment='定价策略: maintain-维持原价/increase-提价/decrease-降价/custom-自定义'),
        sa.Column('proposed_discount_percent', sa.DECIMAL(5, 2), comment='建议折扣率百分比'),
        sa.Column('proposed_discount_amount', sa.DECIMAL(12, 2), comment='建议折扣金额'),
        sa.Column('value_added_services', sa.Text(), comment='增值服务JSON数组，每项含service_name/service_type/is_included/original_price/discounted_price/description'),
        sa.Column('renewal_negotiation_status', sa.String(20), comment='续费谈判状态: not_started-未开始/in_progress-进行中/near_complete-接近完成/stalled-停滞'),
        sa.Column('key_negotiating_points', sa.Text(), comment='关键谈判要点记录'),
        sa.Column('customer_budget_constraints', sa.Text(), comment='客户预算限制说明'),
        sa.Column('competing_vendors_considered', sa.Text(), comment='正在考虑的竞品厂商JSON数组'),
        sa.Column('our_unique_value_proposition', sa.Text(), comment='我方独特价值主张说明'),
        sa.Column('risk_of_churn_score', sa.Integer(), default=0, comment='流失风险评分 0-100分，分数越高风险越大'),
        sa.Column('churn_risk_factors', sa.Text(), comment='流失风险因素JSON数组'),
        sa.Column('revenue_impact_if_lost', sa.DECIMAL(15, 2), comment='若流失造成的年度收入影响'),
        sa.Column('lcv_lifetime_customer_value', sa.DECIMAL(16, 2), comment='客户生命周期总价值LCV'),
        sa.Column('historical_total_revenue', sa.DECIMAL(16, 2), comment='历史累计收入总额'),
        sa.Column('historical_contract_count', sa.Integer(), default=0, comment='历史合同总数'),
        sa.Column('avg_contract_length_months', sa.DECIMAL(6, 2), comment='平均合同期限（月数）'),
        sa.Column('usage_statistics', sa.Text(), comment='使用统计详情'),
        sa.Column('feature_adoption_rate', sa.Integer(), comment='功能采用率百分比 0-100'),
        sa.Column('support_ticket_trend', sa.String(20), comment='工单趋势: improving-改善中/stable-稳定/worsening-恶化'),
        sa.Column('customer_health_score', sa.Integer(), default=0, comment='客户健康度综合评分 0-100'),
        sa.Column('account_growth_potential', sa.String(20), comment='账户增长潜力: high-高/medium-中/low-低'),
        sa.Column('expansion_opportunities', sa.Text(), comment='业务扩展机会描述'),
        sa.Column('special_terms_requested', sa.Text(), comment='客户申请的特殊条款'),
        sa.Column('previous_renewals_history', sa.Text(), comment='历史续费记录JSON数组，每项含renewal_date/renewal_amount/renewal_term_months/discount_percent/notes'),
        sa.Column('renewal_forecast_confidence', sa.String(20), comment='续费预测置信度: high-高/medium-中/low-低'),
        sa.Column('internal_approval_required', sa.Boolean(), default=False, comment='是否需要内部审批'),
        sa.Column('approved_by_id', sa.BigInteger(), sa.ForeignKey('user.id'), comment='审批人ID'),
        sa.Column('approval_notes', sa.Text(), comment='审批备注'),

        sa.PrimaryKeyConstraint('id')
    )

    # 创建 renewal_enhanced 表的索引
    op.create_index('ix_renewal_enhanced_contract', 'renewal_enhanced', ['contract_id'], unique=False)
    op.create_index('ix_renewal_enhanced_churn_risk', 'renewal_enhanced', ['risk_of_churn_score'], unique=False)
    op.create_index('ix_renewal_enhanced_customer_health', 'renewal_enhanced', ['customer_health_score'], unique=False)

    # ============================================================
    # 7. 创建 quotation_enhanced 表 - 报价管理增强表
    # ============================================================
    op.create_table(
        'quotation_enhanced',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='主键ID'),
        sa.Column('create_time', sa.DateTime(), default=datetime.now, nullable=False, comment='创建时间'),
        sa.Column('update_time', sa.DateTime(), default=datetime.now, onupdate=datetime.now, nullable=False, comment='更新时间'),
        sa.Column('customer_id', sa.BigInteger(), sa.ForeignKey('customer.id'), nullable=False, comment='关联客户ID'),
        sa.Column('opportunity_id', sa.BigInteger(), sa.ForeignKey('opportunity.id'), comment='商机ID'),
        sa.Column('owner_id', sa.BigInteger(), sa.ForeignKey('user.id'), index=True, comment='负责人ID'),

        # 新增30个专业字段
        sa.Column('quotation_version', sa.Integer(), default=1, comment='报价版本号，默认为1，每次修订递增'),
        sa.Column('parent_quotation_id', sa.BigInteger(), sa.ForeignKey('quotation_enhanced.id'), comment='父报价ID，用于版本追溯'),
        sa.Column('quotation_status', sa.String(20), comment='报价状态: draft-草稿/sent-已发送/under_review-审核中/accepted-已接受/rejected-已拒绝/expired-已过期/withdrawn-已撤回/superseeded-已被替代/archive-归档'),
        sa.Column('currency', sa.String(10), default='CNY', comment='币种代码，默认CNY人民币'),
        sa.Column('exchange_rate', sa.Float(), default=1.0, comment='汇率，默认1.0表示本币'),
        sa.Column('tax_rate', sa.DECIMAL(5, 2), comment='税率百分比'),
        sa.Column('tax_amount', sa.DECIMAL(14, 2), default=0, comment='税额'),
        sa.Column('grand_total', sa.DECIMAL(16, 2), default=0, comment='报价总金额（含税）'),
        sa.Column('cost_breakdown', sa.Text(), comment='成本分解JSON，包含各分类成本明细'),
        sa.Column('total_cost', sa.DECIMAL(16, 2), default=0, comment='总成本'),
        sa.Column('gross_profit', sa.DECIMAL(16, 2), default=0, comment='毛利润'),
        sa.Column('profit_margin_percent', sa.DECIMAL(6, 2), default=0, comment='利润率百分比'),
        sa.Column('margin_warning', sa.Boolean(), default=False, comment='毛利预警标记，低于目标毛利率时自动置True'),
        sa.Column('discount_type', sa.String(20), comment='折扣方式: percent-按比例/fixed-固定金额/tiered-阶梯折扣'),
        sa.Column('discount_reason', sa.String(500), comment='折扣原因说明'),
        sa.Column('valid_from', sa.Date(), comment='报价生效日期'),
        sa.Column('pricing_strategy', sa.String(20), comment='定价策略: standard-标准/premium-高端/economy-经济/custom-自定义'),
        sa.Column('payment_terms', sa.Text(), comment='付款条款说明'),
        sa.Column('delivery_terms', sa.Text(), comment='交付条款说明'),
        sa.Column('warranty_terms', sa.Text(), comment='质保条款说明'),
        sa.Column('support_included', sa.Boolean(), default=False, comment='是否包含技术支持服务'),
        sa.Column('training_included', sa.Boolean(), default=False, comment='是否包含培训服务'),
        sa.Column('customization_details', sa.Text(), comment='定制化需求详情'),
        sa.Column('competitor_comparison', sa.Text(), comment='竞品对比分析JSON'),
        sa.Column('internal_notes', sa.Text(), comment='内部备注'),
        sa.Column('version_changes_log', sa.Text(), comment='版本变更日志'),
        sa.Column('approval_status', sa.String(20), default='not_required', comment='审批状态: not_required-无需审批/pending-待审批/approved-已通过/rejected-已拒绝'),
        sa.Column('approval_history', sa.Text(), comment='审批历史JSON数组，每项含approver_id/action/comment/approved_at'),
        sa.Column('pdf_generated_path', sa.String(500), comment='生成的PDF文件存储路径'),
        sa.Column('sent_via', sa.String(20), comment='发送方式: email-邮件/manual-手动/portal-门户/api-接口'),
        sa.Column('view_count', sa.Integer(), default=0, comment='查看次数'),
        sa.Column('last_viewed_time', sa.DateTime(), comment='最后查看时间'),

        sa.PrimaryKeyConstraint('id')
    )

    # 创建 quotation_enhanced 表的索引
    op.create_index('ix_quotation_enhanced_customer', 'quotation_enhanced', ['customer_id'], unique=False)
    op.create_index('ix_quotation_enhanced_status', 'quotation_enhanced', ['quotation_status'], unique=False)
    op.create_index('ix_quotation_enhanced_version', 'quotation_enhanced', ['parent_quotation_id', 'quotation_version'], unique=False)

    # ============================================================
    # 8. 创建 reminder_enhanced 表 - 日程提醒增强表
    # ============================================================
    op.create_table(
        'reminder_enhanced',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='主键ID'),
        sa.Column('create_time', sa.DateTime(), default=datetime.now, nullable=False, comment='创建时间'),
        sa.Column('update_time', sa.DateTime(), default=datetime.now, onupdate=datetime.now, nullable=False, comment='更新时间'),
        sa.Column('title', sa.String(200), nullable=False, comment='提醒标题'),
        sa.Column('content', sa.Text(), comment='提醒内容详情'),
        sa.Column('owner_id', sa.BigInteger(), sa.ForeignKey('user.id'), index=True, comment='负责人ID'),
        sa.Column('status', sa.Integer(), default=0, index=True, comment='状态 0-待处理 1-已完成 2-已取消 3-已忽略'),

        # 新增23个专业字段
        sa.Column('reminder_category', sa.String(50), comment='提醒分类 meeting-会议/task-任务/followup-跟进/deadline-截止日/personal-个人/birthday-生日/anniversary-纪念日/payment-付款/contract_renewal-合同续费/license_expiry-许可证到期'),
        sa.Column('priority_level', sa.String(20), default='medium', comment='优先级 low-低/medium-中/high-高/urgent-紧急/critical-严重'),
        sa.Column('start_time', sa.DateTime(), comment='事件开始时间'),
        sa.Column('end_time', sa.DateTime(), comment='事件结束时间'),
        sa.Column('all_day_event', sa.Boolean(), default=False, comment='是否为全天事件'),
        sa.Column('location', sa.String(200), comment='事件地点'),
        sa.Column('online_meeting_url', sa.String(500), comment='在线会议链接URL'),
        sa.Column('online_meeting_platform', sa.String(20), comment='在线会议平台 zoom-Zoom/teams-Microsoft Teams/meet-Google Meet/wechat-微信会议/dingtalk-钉钉会议/feishu-飞书会议/custom-自定义'),
        sa.Column('attendees', sa.Text(), default='[]', comment='参会人员JSON数组 [{id,name,email,required}]'),
        sa.Column('description', sa.Text(), comment='详细描述说明'),
        sa.Column('preparation_notes', sa.Text(), comment='准备事项备注'),

        # 重复规则相关字段
        sa.Column('recurrence_enabled', sa.Boolean(), default=False, comment='是否启用重复规则'),
        sa.Column('recurrence_frequency', sa.String(10), comment='重复频率 DAILY-每日/WEEKLY-每周/MONTHLY-每月/YEARLY-每年'),
        sa.Column('recurrence_interval', sa.Integer(), default=1, comment='重复间隔 默认1表示每次'),
        sa.Column('recurrence_end_date', sa.Date(), comment='重复结束日期'),
        sa.Column('recurrence_count', sa.Integer(), comment='重复次数限制 0表示无限次'),

        # 通知相关字段
        sa.Column('reminder_advance_minutes', sa.Integer(), default=15, comment='提前通知分钟数 可选值[15,30,60,120,1440] 默认15分钟'),
        sa.Column('notification_channels', sa.Text(), default='["system"]', comment='通知渠道JSON数组 [system/email/sms/wechat/dingtalk/feishu/webhook]'),
        sa.Column('notification_sent_count', sa.Integer(), default=0, comment='已发送通知次数'),
        sa.Column('last_notification_time', sa.DateTime(), comment='最后通知发送时间'),

        # 完成状态相关字段
        sa.Column('completion_deadline', sa.DateTime(), comment='完成截止时间'),
        sa.Column('completed_time', sa.DateTime(), comment='实际完成时间'),
        sa.Column('completion_note', sa.Text(), comment='完成时的备注说明'),
        sa.Column('sub_tasks', sa.Text(), default='[]', comment='子任务JSON数组'),

        # 父子关系和依赖
        sa.Column('parent_reminder_id', sa.BigInteger(), sa.ForeignKey('reminder_enhanced.id'), comment='父提醒ID 用于重复提醒关联'),
        sa.Column('dependency_rule', sa.String(20), comment='依赖规则 start_after-在父任务后开始/end_with-与父任务同时结束'),

        # 日历同步相关字段
        sa.Column('calendar_sync_status', sa.String(20), default='not_synced', comment='日历同步状态 not_synced-未同步/synced-已同步/failed-同步失败'),
        sa.Column('external_calendar_id', sa.String(200), comment='外部日历事件ID'),
        sa.Column('google_calendar_event_id', sa.String(200), comment='Google Calendar事件ID'),
        sa.Column('outlook_event_id', sa.String(200), comment='Outlook日历事件ID'),

        # 模板和重复终止条件
        sa.Column('created_from_template', sa.Boolean(), default=False, comment='是否从模板创建'),
        sa.Column('template_id', sa.BigInteger(), comment='来源模板ID'),
        sa.Column('repeat_until_condition', sa.String(20), comment='重复终止条件 date-按日期/count-按次数/forever-永久'),

        sa.PrimaryKeyConstraint('id')
    )

    # 创建 reminder_enhanced 表的索引
    op.create_index('ix_reminder_enhanced_owner_status', 'reminder_enhanced', ['owner_id', 'status'], unique=False)
    op.create_index('ix_reminder_enhanced_category_time', 'reminder_enhanced', ['reminder_category', 'start_time'], unique=False)
    op.create_index('ix_reminder_enhanced_priority', 'reminder_enhanced', ['priority_level'], unique=False)
    op.create_index('ix_reminder_enhanced_parent', 'reminder_enhanced', ['parent_reminder_id'], unique=False)


def downgrade() -> None:
    """回滚：删除所有8个增强表"""
    # 按照依赖关系的逆序删除表
    op.drop_table('reminder_enhanced')
    op.drop_table('quotation_enhanced')
    op.drop_table('renewal_enhanced')
    op.drop_table('follow_up_enhanced')
    op.drop_table('delivery_enhanced')
    op.drop_table('contract_enhanced')
    op.drop_table('opportunity_enhanced')
    op.drop_table('lead_enhanced')
