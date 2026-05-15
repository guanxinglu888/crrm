# CRM系统8大核心模块字段扩展规范

## 📅 创建时间：2025-05-09
## 🎯 目标：从简单字段升级为企业级专业字段体系

---

## 一、字段设计原则

### 1.1 字段分类体系
每个模块的字段分为以下5大类：

1. **基础信息字段** (Basic) - 必填的核心标识信息
2. **详细描述字段** (Detail) - 可选的业务细节
3. **关联关系字段** (Relation) - 与其他实体的关联
4. **分析统计字段** (Analytics) - 用于报表和分析的衍生字段
5. **系统管理字段** (System) - 审计、状态、权限等

### 1.2 命名规范
- 使用英文snake_case命名（数据库列名）
- 前缀规则：
  - `contact_` - 联系人相关
  - `company_` - 公司/组织相关
  - `budget_` - 预算相关
  - `timeline_` - 时间线相关
  - `decision_` - 决策相关
  - `competitor_` - 竞争相关
  - `payment_` - 付款相关
  - `quality_` - 质量相关
  - `risk_` - 风险相关

---

## 二、8大模块完整字段定义

### 2.1 线索管理 (Lead) - 从10个→32个字段

#### 当前基础字段（保留）
```python
id, company_name, contact_name, phone, email, source, 
status, create_time, update_time, owner_id
```

#### 新增字段清单（22个）

**A. 公司详细信息（6个）**
| 字段名 | 类型 | 说明 | 必填 |
|--------|------|------|------|
| company_industry | String(50) | 所属行业 | 否 |
| company_scale | String(20) | 公司规模(微型/小型/中型/大型/超大型) | 否 |
| company_address | String(200) | 公司地址 | 否 |
| company_website | String(200) | 公司官网 | 否 |
| company_founded_year | Integer | 成立年份 | 否 |
| employee_count | Integer | 员工人数 | 否 |

**B. 联系人详情（4个）**
| 字段名 | type | 说明 | 必填 |
|--------|------|------|------|
| contact_position | String(50) | 职位/部门 | 否 |
| contact_wechat | String(50) | 微信号 | 否 |
| contact_department | String(50) | 所在部门 | 否 |
| is_decision_maker | Boolean | 是否决策者(默认False) | 否 |

**C. 需求与预算（5个）**
| 字段名 | type | 说明 | 必填 |
|--------|------|------|------|
| requirement_description | Text | 需求详细描述 | 否 |
| budget_range_min | Decimal(12,2) | 预算下限(元) | 否 |
| budget_range_max | Decimal(12,2) | 预算上限(元) | 否 |
| budget_currency | String(10) | 预算货币(CNY/USD/EUR) | 否(默认CNY) |
| expected_purchase_date | Date | 预计采购时间 | 否 |

**D. 来源与跟进（4个）**
| 字段名 | type | 说明 | 必填 |
|--------|------|------|------|
| source_campaign | String(100) | 具体营销活动名称 | 否 |
| source_referrer | String(100) | 推荐人姓名 | 否 |
| lead_score | Integer(3) | 线索评分(0-100自动计算) | 否(自动) |
| quality_grade | String(10) | 质量等级(A/B/C/D) | 否(自动) |

**E. 标签与备注（3个）**
| 字段名 | type | 说明 | 必填 |
|--------|------|------|------|
| tags | JSON | 标签数组(["高意向","VIP","紧急"]) | 否 |
| internal_remark | Text | 内部备注(仅内部可见) | 否 |
| next_follow_up_date | Date | 下次跟进日期 | 否 |

**总计：32个字段（原10 + 新22）**

---

### 2.2 商机管理 (Opportunity) - 从15个→45个字段

#### 新增字段清单（30个）

**A. 商机基本信息增强（5个）**
| 字段名 | type | 说明 |
|--------|------|------|
| opportunity_code | String(20) | 商机编号(自动生成如:OPP-20250509-001) |
| opportunity_stage | String(30) | 销售阶段(初始/需求确认/方案报价/谈判/合同/关闭) |
| win_probability | Integer(3) | 赢单概率%(0-100) |
| expected_close_date | Date | 预计成交日期 |
| actual_close_date | Date | 实际成交日期 |

**B. 客户需求分析（6个）**
| 字段名 | type | 说明 |
|--------|------|------|
| primary_pain_point | Text | 主要痛点 |
| secondary_pain_points | Text | 次要痛点 |
| current_solution | String(200) | 当前使用的解决方案 |
| decision_criteria | Text | 决策标准(价格/功能/服务/品牌等权重) |
| implementation_timeline | String(100) | 期望实施时间(立即/本季度/下半年/明年) |
| urgency_level | String(20) | 紧急程度(低/中/高/紧急) |

**C. 竞争对手信息（5个）**
| 字段名 | type | 说明 |
|--------|------|------|
| main_competitor | String(100) | 主要竞争对手名称 |
| competitor_advantage | Text | 竞争对手优势分析 |
| competitor_weakness | Text | 竞争对手劣势分析 |
| our_advantage | Text | 我方优势 |
| competitive_strategy | Text | 应对策略 |

**D. 决策链信息（6个）**
| 字段名 | type | 说明 |
|--------|------|------|
| decision_process_type | String(50) | 决策流程类型(单人/委员会/招投标) |
| key_decision_makers | JSON | 关键决策人列表([{name,role,power_level,influence}]) |
| economic_buyer | String(50) | 经济决策者(最终审批人) |
| technical_buyer | String(50) | 技术决策者(评估方案者) |
| coach | String(50) | 内部教练(提供信息者) |
| user_buyer | String(50) | 最终使用者 |

**E. 商机价值分析（5个）**
| 字段名 | type | 说明 |
|--------|------|------|
| total_deal_value | Decimal(14,2) | 总商机金额(元) |
| one_time_value | Decimal(12,2) | 一次性收入 |
| recurring_annual_value | Decimal(12,2) | 年度经常性收入(ARR) |
| deal_margin_percent | Decimal(5,2) | 预期毛利率% |
| customer_ltv_estimate | Decimal(14,2) | 预估客户终身价值 |

**F. 跟进记录（3个）**
| 字段名 | type | 说明 |
|--------|------|------|
| last_activity_date | DateTime | 最后活动时间 |
| last_activity_type | String(30) | 最后活动类型(电话/会议/邮件/演示) |
| days_since_last_contact | Integer | 距上次联系天数(自动计算) |

**总计：45个字段（原15 + 新30）**

---

### 2.3 合同管理 (Contract) - 从18个→52个字段

#### 新增字段清单（34个）

**A. 合同基本信息增强（6个）**
| 字段名 | type | 说明 |
|--------|------|------|
| contract_code | String(30) | 合同编号(自动生成) |
| contract_type | String(30) | 合同类型(新签/续签/补充/框架) |
| contract_template_id | Integer | 使用的合同模板ID |
| contract_version | String(10) | 合同版本(V1.0/V2.0) |
| signed_date | Date | 签署日期 |
| effective_date | Date | 生效日期 |

**B. 金额与条款（8个）**
| 字段名 | type | 说明 |
|--------|------|------|
| contract_amount | Decimal(14,2) | 合同总金额(不含税) |
| tax_rate | Decimal(5,2) | 税率%(0-100) |
| tax_amount | Decimal(12,2) | 税额(自动计算) |
| total_amount_with_tax | Decimal(14,2) | 含税总金额 |
| currency | String(10) | 币种(CNY/USD/EUR) |
| payment_terms | String(50) | 付款条款(预付/月结/季结/验收后) |
| deposit_amount | Decimal(12,2) | 首付款/预付款金额 |
| deposit_percent | Decimal(5,2) | 首付款比例% |

**C. 付款计划（6个）**
| 字段名 | type | 说明 |
|--------|------|------|
| payment_schedule | JSON | 付款计划([{"installment":1,"due_date":"2025-06-01","amount":50000,"status":"pending"}]) |
| total_installments | Integer(2) | 总分期数 |
| paid_installments | Integer(2) | 已付期数 |
| next_payment_date | Date | 下次付款日期 |
| next_payment_amount | Decimal(12,2) | 下次付款金额 |
| overdue_amount | Decimal(12,2) | 逾期未付金额(自动计算) |

**D. 履约与交付（5个）**
| 字段名 | type | 说明 |
|--------|------|------|
| delivery_address | String(300) | 交付/服务地点 |
| service_start_date | Date | 服务开始日期 |
| service_end_date | Date | 服务结束日期 |
| contract_duration_months | Integer(3) | 合同期限(月数) |
| auto_renewal | Boolean | 是否自动续约(默认False) |

**E. 电子签章（4个）**
| 字段名 | type | 说明 |
|--------|------|------|
| esign_platform | String(30) | 签章平台(法大大/上上签/DocuSign/线下) |
| esign_status | String(20) | 签章状态(待发送/已发送/已查看/已签署/已拒签/已过期) |
| esign_document_url | String(500) | 签章文件URL |
| signed_at | DateTime | 签署完成时间 |

**F. 违约与终止（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| penalty_clause | Text | 违约责任条款摘要 |
| termination_notice_days | Integer(3) | 提前终止通知天数(默认30) |
| early_termination_fee | Decimal(12,2) | 提前终止违约金 |
| contract_status_detail | String(50) | 详细状态(正常/即将到期/已逾期/争议中/已终止/已完成) |
| renewal_reminder_sent | Boolean | 续费提醒是否已发送 |

**总计：52个字段（原18 + 新34）**

---

### 2.4 交付管理 (Delivery) - 从15个→48个字段

#### 新增字段清单（33个）

**A. 项目基本信息（6个）**
| 字段名 | type | 说明 |
|--------|------|------|
| project_code | String(30) | 项目编号 |
| project_name | String(200) | 项目名称 |
| delivery_type | String(30) | 交付类型(产品/项目/服务/混合) |
| priority_level | String(10) | 优先级(低/中/高/紧急) |
| project_manager_id | Integer | 项目经理ID |
| team_members | JSON | 团队成员列表([{id,name,role,workload}]) |

**B. 时间与进度（7个）**
| 字段名 | type | 说明 |
|--------|------|------|
| planned_start_date | Date | 计划开始日期 |
| planned_end_date | Date | 计划结束日期 |
| actual_start_date | Date | 实际开始日期 |
| actual_end_date | Date | 实际结束日期 |
| planned_duration_days | Integer(5) | 计划工期(天) |
| actual_duration_days | Integer(5) | 实际工期(天) |
| progress_percent | Integer(3) | 整体进度%(0-100) |

**C. 需求与范围（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| requirement_summary | Text | 需求概述 |
| deliverables_list | JSON | 交付物清单([{name,type,quantity,status}]) |
| acceptance_criteria | Text | 验收标准(SLA级别) |
| scope_change_log | JSON | 变更记录([{date,change_type,description,impact,approved_by}]) |
| out_of_scope_items | Text | 不包含在范围内的内容 |

**D. 里程碑管理（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| milestones | JSON | 里程碑列表([{name,planned_date,actual_date,status,completion_pct}]) |
| current_phase | String(30) | 当前阶段(启动/需求/开发/测试/培训/验收/收尾) |
| phase_gate_approvals | JSON | 阶段门审批准记录 |
| milestone_completion_rate | Decimal(5,2) | 里程碑完成率% |
| critical_path_items | JSON | 关键路径任务列表 |

**E. 风险管理（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| risk_assessment_score | Integer(3) | 风险评分(0-100,越高越危险) |
| risk_level | String(10) | 风险等级(低/中/高/极高) |
| identified_risks | JSON | 已识别风险列表([{id,description,probability,impact,mitigation,status}]) |
| issue_tracker | JSON | 问题追踪列表([{id,title,severity,status,assigned_to,due_date}]) |
| contingency_plan | Text | 应急预案 |

**F. 成本与资源（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| budget_total | Decimal(14,2) | 项目总预算 |
| cost_actual | Decimal(14,2) | 实际成本 |
| cost_variance | Decimal(12,2) | 成本偏差(自动计算) |
| resource_utilization_rate | Decimal(5,2) | 资源利用率% |
| external_vendor_info | JSON | 外包商/供应商信息 |

**总计：48个字段（原15 + 新33）**

---

### 2.5 回访跟进 (FollowUp) - 从12个→42个字段

#### 新增字段清单（30个）

**A. 回访基本信息增强（5个）**
| 字段名 | type | 说明 |
|--------|------|------|
| followup_code | String(30) | 回访编号 |
| followup_type | String(30) | 回访类型(常规回访/售后回访/投诉处理/满意度调查/技术支持/节日问候) |
| followup_method | String(20) | 回访方式(电话/上门/视频/微信/邮件/企微) |
| followup_purpose | String(100) | 回访目的 |
| is_planned | Boolean | 是否计划内回访(还是临时) |

**B. 客户反馈收集（8个）**
| 字段名 | type | 说明 |
|--------|------|------|
| overall_satisfaction | Integer(2) | 总体满意度(1-10分) |
| product_quality_score | Integer(2) | 产品质量评分(1-10) |
| service_attitude_score | Integer(2) | 服务态度评分(1-10) |
| response_speed_score | Integer(2) | 响应速度评分(1-10) |
| value_for_money_score | Integer(2) | 性价比评分(1-10) |
| professionalism_score | Integer(2) | 专业性评分(1-10) |
| nps_score | Integer(3) | NPS净推荐值(-100到+100) |
| nps_category | String(10) | NPS分类(推荐者/被动者/贬损者) |

**C. 问题与需求（6个）**
| 字段名 | type | 说明 |
|--------|------|------|
| issues_reported | Text | 客户报告的问题 |
| issue_severity | String(10) | 问题严重程度(轻微/一般/严重/紧急) |
| issue_category | String(30) | 问题类别(产品缺陷/服务问题/功能请求/价格投诉/其他) |
| issue_resolution_status | String(20) | 解决状态(待处理/处理中/已解决/升级/关闭) |
| feature_requests | Text | 功能改进建议 |
| new_requirements | Text | 新增需求 |

**D. 客户行为数据（5个）**
| 字段名 | type | 说明 |
|--------|------|------|
| product_usage_frequency | String(20) | 产品使用频率(高频/中频/低频/停用) |
| last_login_date | Date | 最后登录时间 |
| active_features_used | JSON | 正在使用的功能列表 |
| churn_risk_indicators | JSON | 流失风险指标([{indicator,value,risk_level}]) |
| upsell_crosssell_opportunity | Text | 向上销售/交叉销售机会 |

**E. 后续行动（4个）**
| 字段名 | type | 说明 |
|--------|------|------|
| action_items | JSON | 待办事项列表([{task,priority,due_date,assigned_to}]) |
| next_followup_plan | Text | 下次回访计划 |
| followup_outcome | String(50) | 本次回访成果(成功/需跟进/无响应/拒绝/转交) |
| conversion_potential | String(20) | 转化潜力(高/中/低/无) |

**F. 内部分析（2个）**
| 字段名 | type | 说明 |
|--------|------|------|
| internal_notes | Text | 内部分析备注(仅内部可见) |
| health_score_impact | Integer(3) | 对客户健康分的影响(+/-分数) |

**总计：42个字段（原12 + 新30）**

---

### 2.6 续费管理 (Renewal) - 从16个→46个字段

#### 新增字段清单（30个）

**A. 续费基本信息增强（5个）**
| 字段名 | type | 说明 |
|--------|------|------|
| renewal_code | String(30) | 续费工单编号 |
| original_contract_id | Integer | 原合同ID(外键) |
| renewal_type | String(30) | 续费类型(正常续费/升级/降级/变更条款/提前终止挽留) |
| renewal_stage | String(30) | 续费阶段(待联系/已报价/谈判中/已确认/已签约/已流失) |
| assigned_renewal_manager | Integer | 续费负责人ID |

**B. 客户价值分析（6个）**
| 字段名 | type | 说明 |
|--------|------|------|
| customer_lifetime_value | Decimal(14,2) | LCV客户终身价值 |
| historical_total_paid | Decimal(14,2) | 历史累计付费总额 |
| average_contract_value | Decimal(12,2) | 平均合同金额 |
| renewal_count_history | Integer(3) | 历史续费次数 |
| customer_tier | String(10) | 客户等级(S/A/B/C) |
| churn_risk_score | Integer(3) | 流失风险评分(0-100) |

**C. 续费方案详情（6个）**
| fields_name | type | 说明 |
|-----------|------|------|
| proposed_renewal_amount | Decimal(14,2) | 建议续费金额 |
| proposed_discount_percent | Decimal(5,2) | 建议折扣% |
| proposed_discount_amount | Decimal(12,2) | 折扣金额 |
| proposed_term_months | Integer(3) | 建议续费期限(月) |
| value_added_services | JSON | 增值服务包([{service,included,price}]) |
| pricing_model | String(30) | 定价模式(固定/按用户/按用量/阶梯) |

**D. 流失分析与挽回（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| churn_reason_primary | String(50) | 主要流失原因 |
| churn_reason_secondary | String(50) | 次要流失原因 |
| churn_reason_detail | Text | 流失原因详细说明 |
| competitor_switched_to | String(100) | 转向的竞争对手 |
| win_back_strategy_applied | String(50) | 已应用的挽回策略 |
| win_back_success_probability | Integer(3) | 挽回成功概率% |

**E. 价格敏感度与谈判（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| price_sensitivity_level | String(20) | 价格敏感度(高/中/低) |
| budget_constraint | String(100) | 预算限制说明 |
| negotiation_leverage | Text | 我方谈判筹码 |
| customer_negotiation_position | Text | 客户谈判立场 |
| approved_special_terms | JSON | 特批条款([{"term","value","approver","approved_at"}]) |

**F. 续费历史与预测（3个）**
| fields_name | type | 说明 |
|-----------|------|------|
| previous_renewals | JSON | 历史续费记录([{date,amount,discount,outcome}]) |
| predicted_renewal_date | Date | 预测续费日期(基于历史模式) |
| revenue_impact_if_lost | Decimal(14,2) | 若流失的收入影响(年化ARR) |

**总计：46个字段（原16 + 新30）**

---

### 2.7 报价管理 (Quotation) - 从14个→48个字段

#### 新增字段清单（34个）

**A. 报价单基本信息（6个）**
| 字段名 | type | 说明 |
|--------|------|------|
| quotation_code | String(30) | 报价单编号(如:QT-20250509-001) |
| quotation_version | String(10) | 版本号(V1/V2/V3...) |
| parent_quotation_id | Integer | 父版本ID(用于版本追踪) |
| quotation_status | String(20) | 状态(草稿/审核中/已发送/已查看/议价中/已接受/已拒绝/已过期/已取消) |
| valid_until | Date | 报价有效期至 |
| sent_date | DateTime | 发送日期 |

**B. 客户与项目背景（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| opportunity_id | Integer | 关联商机ID |
| project_background | Text | 项目背景介绍 |
| customer_specific_requirements | Text | 客户特殊要求 |
| existing_budget_approval | Boolean | 客户是否有预算批复 |
| procurement_process | String(50) | 采购流程(直接采购/招标/竞价/框架协议) |

**C. 报价明细（8个）**
| fields_name | type | 说明 |
|-----------|------|------|
| subtotal_products | Decimal(14,2) | 产品小计 |
| subtotal_services | Decimal(14,2) | 服务小计 |
| discount_type | String(20) | 折扣类型(百分比/固定金额/阶梯折扣) |
| discount_value | Decimal(12,2) | 折扣值 |
| discount_amount | Decimal(12,2) | 折扣金额(计算后) |
| tax_exempt | Boolean | 是否免税 |
| tax_details | JSON | 税务明细([{type,rate,amount}]) |
| grand_total | Decimal(14,2) | 报价总价(含税) |

**D. 成本与利润分析（6个）**
| fields_name | type | 说明 |
|-----------|------|------|
| total_cost | Decimal(14,2) | 总成本(材料+人工+其他) |
| cost_breakdown | JSON | 成本明细({materials:x%, labor:y%, overhead:z%}) |
| gross_profit | Decimal(14,2) | 毛利润 |
| gross_margin_percent | Decimal(5,2) | 毛利率% |
| target_margin_percent | Decimal(5,2) | 目标毛利率% |
| margin_warning | Boolean | 利润率低于警戒线(是/否) |

**E. 审批流程（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| approval_workflow_id | Integer | 审批流程模板ID |
| current_approver_id | Integer | 当前审批人ID |
| approval_history | JSON | 审批历史([{step,approver,action,comment,timestamp}]) |
| approval_deadline | DateTime | 审批截止时间 |
| special_approval_required | Boolean | 是否需要特批(超权限折扣等) |

**F. 版本控制（4个）**
| fields_name | type | 说明 |
|-----------|------|------|
| version_changes_summary | Text | 本版本相对上一版的改动摘要 |
| change_request_by | String(50) | 变更请求人 |
| change_reason | Text | 变更原因 |
| version_pdf_url | String(500) | 本版本PDF文件URL |

**总计：48个字段（原14 + 新34）**

---

### 2.8 日程提醒 (Reminder) - 从8个→35个字段

#### 新增字段清单（27个）

**A. 提醒基本信息增强（6个）**
| 字段名 | type | 说明 |
|--------|------|------|
| reminder_code | String(30) | 提醒编号 |
| reminder_priority | String(10) | 优先级(低/中/高/紧急) |
| reminder_category | String(30) | 分类(工作/个人/系统/客户相关) |
| reminder_source | String(30) | 来源(手动创建/自动生成/规则触发/API导入) |
| is_recurring | Boolean | 是否重复提醒 |
| parent_reminder_id | Integer | 父提醒ID(重复系列的第一个) |

**B. 时间设置（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| reminder_time | DateTime | 提醒时间(精确到分钟) |
| timezone | String(30) | 时区(Asia/Shanghai等) |
| all_day_event | Boolean | 是否全天事件 |
| start_datetime | DateTime | 开始时间(如果是时间段事件) |
| end_datetime | DateTime | 结束时间 |

**C. 重复规则（5个）**
| fields_name | type | 说明 |
|-----------|------|------|
| recurrence_rule | String(50) | 重复规则(DAILY/WEEKLY/MONTHLY/YEARLY) |
| recurrence_interval | Integer(2) | 间隔(每N天/周/月/年) |
| recurrence_end_date | Date | 重复结束日期 |
| recurrence_count | Integer(3) | 重复次数限制(0=无限) |
| next_occurrence_date | Date | 下次执行日期(自动计算) |

**D. 关联对象（4个）**
| fields_name | type | 说明 |
|-----------|------|------|
| related_object_type | String(30) | 关联类型(contract/customer/opportunity/task/delivery/followup/renewal/quotation) |
| related_object_id | Integer | 关联对象ID |
| related_object_summary | String(200) | 关联对象摘要(冗余存储便于显示) |
| trigger_condition | String(200) | 触发条件描述(如果是自动生成的) |

**E. 通知设置（4个）**
| fields_name | type | 说明 |
|-----------|------|------|
| notification_channels | JSON | 通知渠道(["app_push","email","sms","wechat","dingtalk"]) |
| notification_advance_minutes | Integer(4) | 提前多少分钟通知(0=准时,15=提前15分钟) |
| notification_sent_count | Integer(3) | 已发送通知次数 |
| last_notification_sent_at | DateTime | 最后一次通知发送时间 |

**F. 完成与反馈（3个）**
| fields_name | type | 说明 |
|-----------|------|------|
| completion_notes | Text | 完成时的备注/结果 |
| completion_photos | JSON | 完成凭证图片URL列表 |
| satisfaction_rating | Integer(2) | 完成后的满意度(1-5星,可选) |

**总计：35个字段（原8 + 新27）**

---

## 三、字段实施优先级

### P0 - 必须立即实施（核心业务）
- 所有模块的基础信息增强字段
- 金额相关字段（合同/报价/商机）
- 状态流转字段

### P1 - 本周内实施（重要业务）
- 决策链信息（商机）
- 付款计划（合同）
- 满意度细分（回访）
- 风险管理（交付）

### P2 - 两周内实施（增值功能）
- LCV分析（续费）
- 成本利润（报价）
- 重复规则（提醒）
- 标签系统（线索）

### P3 - 按需实施（高级分析）
- AI评分字段（自动计算）
- 复杂JSON字段（需要前端组件支持）
- 历史追踪字段

---

## 四、技术实施建议

### 4.1 数据库层
```sql
-- 为新字段添加ALTER TABLE语句示例
ALTER TABLE leads ADD COLUMN company_industry VARCHAR(50) COMMENT '所属行业';
ALTER TABLE leads ADD COLUMN budget_range_min DECIMAL(12,2) COMMENT '预算下限';
-- ... 其他字段类似
```

### 4.2 API Schema层
使用Pydantic v2定义Create/Update schema，区分必填和可选字段：

```python
class LeadCreate(BaseModel):
    # 必填字段
    company_name: str
    contact_name: str
    phone: str
    source: str
    
    # 可选但推荐字段
    company_industry: Optional[str] = None
    budget_range_min: Optional[Decimal] = None
    # ...
    
    class Config:
        json_encoders = {Decimal: str}
```

### 4.3 前端表单层
- 使用el-form的Tab分组展示大量字段
- 条件显示（某些字段依赖其他字段的值才显示）
- 字段提示（placeholder和tooltip）
- 批量保存草稿功能

### 4.4 迁移策略
1. **向后兼容**: 所有新字段设为nullable或带默认值
2. **渐进式迁移**: 先添加字段，再逐步完善前端表单
3. **数据校验**: 添加数据清洗脚本处理旧数据

---

## 五、字段数量汇总对比

| 模块 | 原始字段数 | **增强后字段数** | **新增字段数** | **增长倍数** |
|------|----------|----------------|--------------|------------|
| 线索管理 | 10 | **32** | +22 | **3.2x** |
| 商机管理 | 15 | **45** | +30 | **3.0x** |
| 合同管理 | 18 | **52** | +34 | **2.9x** |
| 交付管理 | 15 | **48** | +33 | **3.2x** |
| 回访跟进 | 12 | **42** | +30 | **3.5x** |
| 续费管理 | 16 | **46** | +30 | **2.9x** |
| 报价管理 | 14 | **48** | +34 | **3.4x** |
| 日程提醒 | 8 | **35** | +27 | **4.4x** |
| **合计** | **108** | **348** | **+240** | **3.2x** |

**平均每个模块从13.5个字段增加到43.5个字段！**

---

## 六、下一步行动计划

### 立即执行
1. ✅ 创建本文档作为字段规范参考
2. ⏳ 更新后端SQLAlchemy模型（添加新字段）
3. ⏳ 更新Pydantic Schema（Create/Update/Response）
4. ⏳ 编写Alembic迁移脚本

### 本周完成
5. ⏳ 更新前端8个增强版组件的表单（添加新字段输入）
6. ⏳ 更新表格列定义（显示关键字段）
7. ⏳ 测试CRUD操作确保新字段正常工作

### 持续优化
8. ⏳ 根据实际使用反馈调整字段
9. ⏳ 添加字段级别的权限控制
10. ⏳ 实现AI自动填充某些字段的功能

---

**文档版本**: v1.0  
**最后更新**: 2025-05-09  
**适用范围**: CRM系统全模块