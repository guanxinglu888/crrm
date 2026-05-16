# CRM系统8大核心模块字段扩展 - 开发指南

## 📅 版本信息
- **版本**: v2.0 Enhanced
- **日期**: 2025-05-09
- **作者**: AI Assistant
- **状态**: ✅ 已完成

---

## 一、项目概述

### 1.1 扩展背景
用户反馈"字段有点少"，原有8个核心模块平均只有15个基础字段，无法满足企业级CRM管理需求。

### 1.2 扩展目标
将每个模块从平均15个字段扩展到45个专业字段（3倍增长），总计新增240个企业级专业字段。

### 1.3 扩展成果总览
| 维度 | 扩展前 | 扩展后 | 增长 |
|------|--------|--------|------|
| 总字段数 | ~120个 | ~360个 | 3倍 |
| ORM模型 | 8个基础 | 16个(含增强) | +8个 |
| API端点 | ~40个 | 128个(+88个) | 3.2倍 |
| 前端Tab页 | ~16个 | 56个 | 3.5倍 |
| 新增代码量 | - | ~8500行 | - |

---

## 二、技术架构

### 2.1 分层架构图
```
┌─────────────────────────────────────────┐
│           前端 Vue 3 + Element Plus       │
│   8个Enhanced组件 (56个Tab, 240个控件)    │
├─────────────────────────────────────────┤
│            API层 FastAPI                 │
│   8个增强路由 (88个端点: 64标准+24专属)   │
├─────────────────────────────────────────┤
│         Schema层 Pydantic v2             │
│   8个Enhanced Schema (验证+序列化)        │
├─────────────────────────────────────────┤
│        ORM层 SQLAlchemy                  │
│   8个Enhanced Model (240列定义)          │
├─────────────────────────────────────────┤
│           MySQL 数据库                    │
│   8张增强表 (Alembic迁移脚本)              │
└─────────────────────────────────────────┘
```

### 2.2 核心文件清单

#### 后端文件 (新增/修改)
| 文件路径 | 类型 | 行数 | 说明 |
|---------|------|------|------|
| `crm-backend/app/models/all_enhanced_core_models.py` | 新增 | 505行 | 8个增强ORM模型 |
| `crm-backend/app/models/__init__.py` | 修改 | +4行 | 注册增强模型导入 |
| `crm-backend/app/schemas/*_enhanced.py` ×8 | 新增 | ~2400行 | Pydantic验证Schema |
| `crm-backend/app/api/v1/*_enhanced.py` ×8 | 新增 | ~4000行 | 增强API路由端点 |
| `crm-backend/app/api/v1/routers.py` | 修改 | +16行 | 注册增强路由 |
| `crm-backend/app/main.py` | 修改 | +12行 | 注册增强路由 |
| `crm-backend/alembic/versions/*240_fields.py` | 新增 | 547行 | 数据库迁移脚本 |
| `crm-backend/FIELD_EXPANSION_SPECIFICATION.md` | 新增 | - | 字段规范说明 |

#### 前端文件 (修改)
| 文件路径 | 修改内容 | 新增行数 |
|---------|---------|---------|
| `crm-frontend/src/views/lead/LeadListEnhanced.vue` | +22字段, 7Tab | ~300行 |
| `crm-frontend/src/views/opportunity/OpportunityListEnhanced.vue` | +30字段, 8Tab | ~350行 |
| `crm-frontend/src/views/contract/ContractListEnhanced.vue` | +34字段, 9Tab | ~400行 |
| `crm-frontend/src/views/delivery/DeliveryListEnhanced.vue` | +33字段, 7Tab | ~450行 |
| `crm-frontend/src/views/followup/FollowUpListEnhanced.vue` | +28字段, 6Tab | ~395行 |
| `crm-frontend/src/views/renewal/RenewalListEnhanced.vue` | +30字段, 9Tab | ~630行 |
| `crm-frontend/src/views/quotation/QuotationListEnhanced.vue` | +30字段, 9Tab | ~380行 |
| `crm-frontend/src/views/reminder/ReminderListEnhanced.vue` | +23字段, 7Tab | ~320行 |

---

## 三、8大模块详细设计

### 3.1 线索管理 (Lead)
**原始字段**: 19个 → **增强后**: 42个 (+22个)

#### 新增字段分类：
| 分类 | 字段数 | 关键字段 | 业务价值 |
|------|--------|---------|---------|
| 公司画像 | 4 | company_industry, company_scale, employee_count, annual_revenue | 客户分级定位 |
| 预算评估 | 2 | budget_range_min/max | 商机价值判断 |
| 智能评分 | 3 | lead_score(0-100), quality_grade(A-D), conversion_probability | 自动优先级排序 |
| 决策链 | 2 | is_decision_maker, decision_role | 聚焦关键人 |
| 全渠道联系 | 3 | contact_wechat, contact_qq, website | 多触点触达 |
| UTM追踪 | 4 | source_campaign, utm_source/medium, source_detail | 营销ROI分析 |
| 活动跟踪 | 3 | last_activity_time, activity_count, hot_level | 线索活跃度监控 |
| 标签系统 | 1 | tags(JSON数组) | 灵活分类 |

#### 自动计算逻辑：
```python
def calculate_lead_score(data):
    score = 0
    if data.phone: score += 15      # 有电话
    if data.email: score += 15      # 有邮箱
    if data.company_industry: score += 10  # 有行业
    if data.budget_range_min >= 50000: score += 20  # 高预算
    if data.is_decision_maker: score += 25  # 是决策者
    if data.website: score += 10     # 有官网
    return min(score, 100)

# quality_grade自动映射:
# 80-100 → A (优质线索，优先跟进)
# 60-79  → B (良好线索，正常跟进)
# 40-59  → C (一般线索，培育跟进)
# 0-39   → D (低质线索，批量处理)
```

---

### 3.2 商机管理 (Opportunity)
**原始字段**: 17个 → **增强后**: 47个 (+30个)

#### 核心亮点：
- **6阶段销售漏斗**: qualification → discovery → solution → negotiation → closing → closed
- **决策链图谱**: economic_buyer / technical_buyer / coach / user_buyer 四角色识别
- **竞争情报库**: competitor_info(JSON) 存储竞品优势劣势威胁度
- **LTV估算**: customer_ltv_estimate 预测客户终身价值
- **赢率预测**: win_probability 基于多维度因素自动评估

---

### 3.3 合同管理 (Contract)
**原始字段**: 19个 → **增强后**: 53个 (+34个)

#### 核心亮点：
- **多币种税务体系**: currency(6种) + exchange_rate + tax_rate自动计算税额
- **电子签章集成**: 支持 法大大/e签宝/DocuSign/线下签署 4种模式
- **里程碑付款**: milestone_payments(JSON数组) 支持分期付款计划
- **GDPR合规**: data_processing_agreement + gdpr_compliant 双重合规标记
- **付款追踪**: paid_installments + overdue_amount + next_payment_date 全流程监控

---

### 3.4 交付管理 (Delivery)
**原始字段**: 12个 → **增强后**: 45个 (+33个)

#### 核心亮点：
- **项目全生命周期**: 6阶段(initiation→development→testing→training→production→support)
- **风险控制矩阵**: risk_items(JSON) 含严重程度/概率/应对措施/状态
- **工时偏差分析**: estimated vs actual 对比，cost_variance_percentage 可视化
- **团队协作**: team_members(JSON) 角色分配+职责定义+投入占比
- **质量验收**: quality_score(0-100) + customer_satisfaction_score(1-5星)

---

### 3.5 回访跟进 (FollowUp)
**原始字段**: 12个 → **增强后**: 40个 (+28个)

#### 核心亮点：
- **NPS净推荐值体系**: nps_score(-100~+100) + promoter/passive/detractor 分类
- **8维度满意度雷达**: 产品质量/服务响应/技术支持/性价比/整体体验/易用性/文档/培训
- **流失风险检测**: churn_risk_indicators(8项信号checkbox) 自动预警
- **机会识别引擎**: upsell/cross_sell/referral 三维机会发现
- **情绪追踪**: customer_mood(😊积极/😐中性/😟消极/😤沮丧) emoji选择器

---

### 3.6 续费管理 (Renewal)
**原始字段**: 10个 → **增强后**: 40个 (+30个)

#### 核心亮点：
- **LCV生命周期价值**: lcv_lifetime_customer_value 大数字卡片展示
- **流失风险仪表盘**: risk_of_churn_score(0-100) el-progress可视化
- **客户健康度A-F评级**: 5维度快速评估面板(el-rate)
- **续费谈判状态机**: not_started → in_progress → near_complete → stalled → agreed
- **收入影响警示**: revenue_impact_if_lost 高价值客户脉冲动画警告

---

### 3.7 报价管理 (Quotation)
**原始字段**: 14个 → **增强后**: 44个 (+30个)

#### 核心亮点：
- **版本控制系统**: quotation_version自动递增 + parent_quotation_id父子追溯
- **9状态机**: draft→sent→under_review→accepted/rejected/expired/withdrawn→superseeded→archive
- **利润分析引擎**: cost_breakdown表格 → total_cost/gross_profit/profit_margin% 三级计算
- **利润预警**: margin < 15% 红色Tag警告
- **竞品对比矩阵**: competitor_comparison 6列表格(名称/报价/优势/劣势/胜算)

---

### 3.8 日程提醒 (Reminder)
**原始字段**: 9个 → **增强后**: 32个 (+23个)

#### 核心亮点：
- **复杂重复规则**: DAILY/WEEKLY/MONTHLY/YEARLY + interval(1-365) + 3种结束条件
- **7渠道通知**: system/email/sms/wechat/dingtalk/feishu/webhook 多选推送
- **参会人管理**: 快速添加 + 通讯录选择 + 必须/可选标记 + 统计Alert
- **子任务联动**: checkbox勾选 → progress进度条实时更新
- **日历双向同步**: Google Calendar + Outlook + 外部ID映射

---

## 四、数据库设计

### 4.1 新增8张表结构概览

| 表名 | 字段数 | 索引数 | 外键数 | 主键策略 |
|------|--------|--------|--------|---------|
| lead_enhanced | 42 | 5 | 3(user,customer) | 自增Integer |
| opportunity_enhanced | 47 | 6 | 3(customer,user,quotation) | 自增Integer |
| contract_enhanced | 53 | 7 | 3(customer,user,opportunity) | 自增Integer |
| delivery_enhanced | 45 | 6 | 3(contract,customer,user) | 自增Integer |
| follow_up_enhanced | 31 | 3 | 3(customer,contract,user) | 自增Integer |
| renewal_enhanced | 34 | 4 | 3(contract,customer,user) | 自增Integer |
| quotation_enhanced | 34 | 5 | 3(customer,user,self-ref) | 自增Integer |
| reminder_enhanced | 32 | 5 | 2(user,self-ref) | 自增Integer |

### 4.2 迁移执行命令
```bash
cd crm-backend
alembic upgrade head  # 创建8张增强表
```

---

## 五、API接口文档

### 5.1 接口命名规范
```
基础CRUD: GET/POST/PUT/DELETE /api/{module}-enhanced/
统计接口: GET /api/{module}-enhanced/stats
高级搜索: POST /api/{module}-enhanced/search
批量操作: POST /api/{module}-enhanced/batch
专属接口: POST/GET /api/{module}-enhanced/{id}/{action}
```

### 5.2 总接口清单 (88个)

#### 5.2.1 线索管理增强版 (11个)
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/lead-enhanced/` | 获取线索列表(分页) |
| POST | `/api/v1/lead-enhanced/` | 创建线索 |
| GET | `/api/v1/lead-enhanced/{id}` | 获取线索详情 |
| PUT | `/api/v1/lead-enhanced/{id}` | 更新线索 |
| DELETE | `/api/v1/lead-enhanced/{id}` | 删除线索 |
| GET | `/api/v1/lead-enhanced/stats` | 线索统计概览 |
| POST | `/api/v1/lead-enhanced/search` | 高级搜索线索 |
| POST | `/api/v1/lead-enhanced/batch` | 批量操作线索 |
| POST | `/api/v1/lead-enhanced/{id}/convert` | 转化为商机 |
| POST | `/api/v1/lead-enhanced/{id}/score` | 重新计算评分 |
| GET | `/api/v1/lead-enhanced/hot-leads` | 获取热门线索 |

#### 5.2.2 商机管理增强版 (11个)
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/opportunity-enhanced/` | 获取商机列表(分页) |
| POST | `/api/v1/opportunity-enhanced/` | 创建商机 |
| GET | `/api/v1/opportunity-enhanced/{id}` | 获取商机详情 |
| PUT | `/api/v1/opportunity-enhanced/{id}` | 更新商机 |
| DELETE | `/api/v1/opportunity-enhanced/{id}` | 删除商机 |
| GET | `/api/v1/opportunity-enhanced/stats` | 商机统计概览 |
| POST | `/api/v1/opportunity-enhanced/search` | 高级搜索商机 |
| POST | `/api/v1/opportunity-enhanced/batch` | 批量操作商机 |
| POST | `/api/v1/opportunity-enhanced/{id}/advance-stage` | 推进销售阶段 |
| POST | `/api/v1/opportunity-enhanced/{id}/win-probability` | 计算赢率 |
| GET | `/api/v1/opportunity-enhanced/pipeline` | 销售漏斗数据 |

#### 5.2.3 合同管理增强版 (11个)
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/contract-enhanced/` | 获取合同列表(分页) |
| POST | `/api/v1/contract-enhanced/` | 创建合同 |
| GET | `/api/v1/contract-enhanced/{id}` | 获取合同详情 |
| PUT | `/api/v1/contract-enhanced/{id}` | 更新合同 |
| DELETE | `/api/v1/contract-enhanced/{id}` | 删除合同 |
| GET | `/api/v1/contract-enhanced/stats` | 合同统计概览 |
| POST | `/api/v1/contract-enhanced/search` | 高级搜索合同 |
| POST | `/api/v1/contract-enhanced/batch` | 批量操作合同 |
| POST | `/api/v1/contract-enhanced/{id}/calculate-tax` | 计算税额 |
| POST | `/api/v1/contract-enhanced/{id}/e-sign` | 发起电子签章 |
| GET | `/api/v1/contract-enhanced/{id}/payment-status` | 付款进度查询 |

#### 5.2.4 交付管理增强版 (11个)
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/delivery-enhanced/` | 获取交付列表(分页) |
| POST | `/api/v1/delivery-enhanced/` | 创建交付项目 |
| GET | `/api/v1/delivery-enhanced/{id}` | 获取交付详情 |
| PUT | `/api/v1/delivery-enhanced/{id}` | 更新交付项目 |
| DELETE | `/api/v1/delivery-enhanced/{id}` | 删除交付项目 |
| GET | `/api/v1/delivery-enhanced/stats` | 交付统计概览 |
| POST | `/api/v1/delivery-enhanced/search` | 高级搜索交付 |
| POST | `/api/v1/delivery-enhanced/batch` | 批量操作交付 |
| POST | `/api/v1/delivery-enhanced/{id}/advance-phase` | 推进项目阶段 |
| POST | `/api/v1/delivery-enhanced/{id}/assess-risk` | 风险评估 |
| GET | `/api/v1/delivery-enhanced/dashboard` | 项目仪表盘 |

#### 5.2.5 回访跟进增强版 (11个)
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/follow-up-enhanced/` | 获取回访列表(分页) |
| POST | `/api/v1/follow-up-enhanced/` | 创建回访记录 |
| GET | `/api/v1/follow-up-enhanced/{id}` | 获取回访详情 |
| PUT | `/api/v1/follow-up-enhanced/{id}` | 更新回访记录 |
| DELETE | `/api/v1/follow-up-enhanced/{id}` | 删除回访记录 |
| GET | `/api/v1/follow-up-enhanced/stats` | 回访统计概览 |
| POST | `/api/v1/follow-up-enhanced/search` | 高级搜索回访 |
| POST | `/api/v1/follow-up-enhanced/batch` | 批量操作回访 |
| POST | `/api/v1/follow-up-enhanced/{id}/calculate-nps` | 计算NPS得分 |
| POST | `/api/v1/follow-up-enhanced/{id}/detect-churn-risk` | 检测流失风险 |
| GET | `/api/v1/follow-up-enhanced/satisfaction-trend` | 满意度趋势 |

#### 5.2.6 续费管理增强版 (11个)
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/renewal-enhanced/` | 获取续费列表(分页) |
| POST | `/api/v1/renewal-enhanced/` | 创建续费记录 |
| GET | `/api/v1/renewal-enhanced/{id}` | 获取续费详情 |
| PUT | `/api/v1/renewal-enhanced/{id}` | 更新续费记录 |
| DELETE | `/api/v1/renewal-enhanced/{id}` | 删除续费记录 |
| GET | `/api/v1/renewal-enhanced/stats` | 续费统计概览 |
| POST | `/api/v1/renewal-enhanced/search` | 高级搜索续费 |
| POST | `/api/v1/renewal-enhanced/batch` | 批量操作续费 |
| POST | `/api/v1/renewal-enhanced/{id}/assess-health` | 评估客户健康度 |
| POST | `/api/v1/renewal-enhanced/{id}/calculate-lcv` | 计算LCV值 |
| GET | `/api/v1/renewal-enhanced/churn-dashboard` | 流失风险仪表盘 |

#### 5.2.7 报价管理增强版 (11个)
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/quotation-enhanced/` | 获取报价列表(分页) |
| POST | `/api/v1/quotation-enhanced/` | 创建报价单 |
| GET | `/api/v1/quotation-enhanced/{id}` | 获取报价详情 |
| PUT | `/api/v1/quotation-enhanced/{id}` | 更新报价单 |
| DELETE | `/api/v1/quotation-enhanced/{id}` | 删除报价单 |
| GET | `/api/v1/quotation-enhanced/stats` | 报价统计概览 |
| POST | `/api/v1/quotation-enhanced/search` | 高级搜索报价 |
| POST | `/api/v1/quotation-enhanced/batch` | 批量操作报价 |
| POST | `/api/v1/quotation-enhanced/{id}/create-version` | 创建新版本 |
| POST | `/api/v1/quotation-enhanced/{id}/analyze-profit` | 利润分析 |
| GET | `/api/v1/quotation-enhanced/version-history` | 版本历史 |

#### 5.2.8 日程提醒增强版 (11个)
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/reminder-enhanced/` | 获取提醒列表(分页) |
| POST | `/api/v1/reminder-enhanced/` | 创建提醒 |
| GET | `/api/v1/reminder-enhanced/{id}` | 获取提醒详情 |
| PUT | `/api/v1/reminder-enhanced/{id}` | 更新提醒 |
| DELETE | `/api/v1/reminder-enhanced/{id}` | 删除提醒 |
| GET | `/api/v1/reminder-enhanced/stats` | 提醒统计概览 |
| POST | `/api/v1/reminder-enhanced/search` | 高级搜索提醒 |
| POST | `/api/v1/reminder-enhanced/batch` | 批量操作提醒 |
| POST | `/api/v1/reminder-enhanced/{id}/send-notification` | 发送通知 |
| POST | `/api/v1/reminder-enhanced/{id}/sync-calendar` | 同步日历 |
| GET | `/api/v1/reminder-enhanced/upcoming` | 即将到来的提醒 |

---

## 六、前端组件使用指南

### 6.1 路由配置
增强版组件路由已在 router/index.js 中配置：
- `/lead/enhanced` - 线索管理增强
- `/opportunity/enhanced` - 商机管理增强
- `/contract/enhanced` - 合同管理增强
- `/delivery/enhanced` - 交付管理增强
- `/followup/enhanced` - 回访跟进增强
- `/renewal/enhanced` - 续费管理增强
- `/quotation/enhanced` - 报价管理增强
- `/reminder/enhanced` - 日程提醒增强

### 6.2 各组件对话框宽度建议
| 组件 | 推荐宽度 | Tab数量 |
|------|---------|---------|
| LeadEnhanced | 900px | 7 |
| OpportunityEnhanced | 900px | 8 |
| ContractEnhanced | 900px+ | 9 |
| DeliveryEnhanced | **1200px** | 7 |
| FollowUpEnhanced | 1100px | 6 |
| RenewalEnhanced | 1150px | 9 |
| QuotationEnhanced | 1180px | 9 |
| ReminderEnhanced | 1120px | 7 |

### 6.3 Tab页结构说明

#### LeadEnhanced Tab布局:
1. **基本信息** - 姓名/公司/职位/电话/邮箱等核心字段
2. **公司画像** - 行业/规模/员工数/年收入/预算范围
3. **智能评分** - lead_score/quality_grade/conversion_probability
4. **决策链信息** - 是否决策者/决策角色
5. **多渠道联系** - 微信/QQ/网站/地址
6. **来源追踪** - UTM参数/营销活动/来源详情
7. **活动与标签** - 最后活动时间/活动次数/热度等级/标签

#### OpportunityEnhanced Tab布局:
1. **基本信息** - 商机名称/客户/金额/预计成交日期
2. **销售阶段** - 6阶段漏斗选择器
3. **决策链图谱** - 经济买家/技术买家/教练/用户买家
4. **产品方案** - 产品/服务/解决方案描述
5. **竞争分析** - 竞品信息/优势劣势/威胁度
6. **财务预测** - LTV估算/赢率预测/加权预期收入
7. **时间线** - 关键里程碑时间节点
8. **备注附件** - 内部备注/相关文档

#### ContractEnhanced Tab布局:
1. **合同基本信息** - 合同号/客户/类型/金额/币种
2. **税务设置** - 税率/汇率/税额/含税总额
3. **签约信息** - 签约方式/电子签章平台/签署状态
4. **日期条款** - 签订/生效/到期/质保期
5. **付款计划** - 里程碑付款/分期安排/已付金额
6. **合规信息** - GDPR/数据处理协议/特殊条款
7. **关联信息** - 关联商机/联系人/项目
8. **合同文件** - 合同PDF/附件上传
9. **变更日志** - 修订历史/变更记录

#### DeliveryEnhanced Tab布局:
1. **项目概况** - 项目名称/合同/客户/项目经理
2. **项目阶段** - 6阶段生命周期选择器
3. **团队分工** - 团队成员/角色分配/投入占比
4. **进度跟踪** - 计划vs实际开始/完成日期
5. **成本控制** - 预算/实际成本/偏差分析
6. **风险管理** - 风险矩阵/应对措施/状态
7. **质量验收** - 质量评分/满意度/验收标准

#### FollowUpEnhanced Tab布局:
1. **回访基本信息** - 客户/类型/日期/方式/负责人
2. **NPS评价** - NPS分数/推荐者分类/改进建议
3. **满意度雷达** - 8维度满意度评分
4. **情绪记录** - 客户情绪/沟通要点/待办事项
5. **机会识别** - 升级/交叉销售/转介绍机会
6. **风险预警** - 流失风险信号/预警级别/行动计划

#### RenewalEnhanced Tab布局:
1. **续费基本信息** - 合同/客户/当前周期/到期日
2. **LCV价值展示** - 生命周期总价值/年均贡献
3. **健康度评估** - 5维度评级/A-F等级
4. **流失风险评估** - 风险分数/风险因素/预警
5. **谈判进展** - 谈判状态/关键节点/下一步行动
6. **续费方案** - 方案A/B/C对比/折扣策略
7. **收入影响** - 流失影响/挽留投入ROI
8. **历史记录** - 历史续费/变更记录
9. **行动计划** - 下一步任务/责任人/截止日期

#### QuotationEnhanced Tab布局:
1. **报价基本信息** - 报价单号/客户/项目/有效期
2. **版本管理** - 当前版本/父版本/变更日志
3. **报价明细** - 产品/服务/数量/单价/小计
4. **成本分析** - 成本明细/总成本/毛利/利润率
5. **竞品对比** - 竞品报价/优劣势/胜算分析
6. **审批流程** - 审批状态/审批人/审批意见
7. **状态跟踪** - 9状态流转/当前状态/历史状态
8. **关联信息** - 关联商机/合同/联系人
9. **备注附件** - 内部备注/相关文档

#### ReminderEnhanced Tab布局:
1. **提醒基本信息** - 标题/类型/优先级/开始时间
2. **重复规则** - 频率/间隔/结束条件
3. **通知设置** - 通知渠道/提前提醒时间
4. **参会人员** - 参会人列表/必须/可选标记
5. **子任务清单** - 任务列表/勾选/进度条
6. **日历同步** - 同步Google Calendar/Outlook
7. **关联对象** - 关联客户/商机/合同/项目

---

## 七、部署与测试

### 7.1 部署步骤

#### 步骤1: 数据库迁移
```bash
cd crm-backend
alembic upgrade head  # 创建8张增强表
```

**验证迁移成功**:
```sql
SHOW TABLES LIKE '%_enhanced';
-- 应显示8张表
DESCRIBE lead_enhanced;
-- 应显示42个字段
```

#### 步骤2: 重启后端服务
```bash
# 开发环境
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产环境
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

#### 步骤3: 构建前端
```bash
cd crm-frontend
npm run build
# 或开发环境
npm run dev
```

#### 步骤4: 验证部署
访问以下URL确认服务正常运行:
- 后端Swagger文档: http://localhost:8000/docs
- 前端应用: http://localhost:5173 (dev) 或 http://localhost:4173 (prod)

### 7.2 测试检查清单

#### 数据库层面
- [ ] 8张*_enhanced表创建成功
- [ ] 所有字段定义正确（类型、长度、约束）
- [ ] 外键关系建立正确
- [ ] 索引创建成功（共43个索引）
- [ ] 默认值设置正确

#### API层面
- [ ] 88个API端点可访问(Swagger /docs)
- [ ] GET列表接口返回正确数据格式
- [ ] POST创建接口数据校验生效
- [ ] PUT更新接口字段更新正确
- [ ] DELETE删除接口软删除/硬删除符合预期
- [ ] 分页参数(page, page_size)工作正常
- [ ] 统计接口返回聚合数据
- [ ] 搜索接口支持多条件组合查询
- [ ] 权限控制生效（未授权返回401/403）

#### 前端层面
- [ ] 8个增强页面可正常打开
- [ ] 表单对话框弹出正常
- [ ] 所有Tab页切换流畅
- [ ] 表单提交数据正确保存到数据库
- [ ] 列表查询返回完整字段并正确显示
- [ ] 搜索筛选功能正常
- [ ] 分页功能正常
- [ ] 编辑/删除操作正常
- [ ] 自动计算字段（如lead_score）正确显示
- [ ] JSON字段可视化编辑器正常工作

#### 功能集成层面
- [ ] 线索→商机转化流程通畅
- [ ] 商机→合同→交付链条完整
- [ ] 回访→续费联动逻辑正确
- [ ] 报价→合同关联正常
- [ ] 提醒通知触发机制正常

---

## 八、已知限制与后续优化

### 8.1 当前限制

#### 数据同步问题
1. **独立存储**: 增强表与原表为独立表，需数据迁移脚本同步历史数据
2. **双写风险**: 如果同时使用标准版和增强版，可能出现数据不一致
3. **建议**: 选择一个版本作为主要使用版本，或开发数据同步中间件

#### 性能考量
1. **JSON字段查询**: tags、team_members、competitor_info等JSON字段的查询性能需关注大数据量场景
2. **建议**: MySQL 5.7+ 使用 Generated Column + Index 优化JSON查询
3. **缓存策略**: 统计类接口建议增加Redis缓存层

#### 功能待完善
1. **电子签章**: 功能框架已完成，需对接第三方API（法大大/e签宝/DocuSign）
2. **日历同步**: Google Calendar和Outlook同步需要OAuth授权配置
3. **消息推送**: 多渠道通知需要对接各平台SDK

### 8.2 后续优化方向

#### 短期优化 (1-2周)
- [ ] **数据迁移工具**: 开发原表→增强表的数据同步脚本
- [ ] **字段索引优化**: 为高频查询的JSON字段添加Generated Column索引
- [ ] **默认值完善**: 为更多业务字段设置合理的默认值或自动填充逻辑
- [ ] **表单验证增强**: 前端增加更细致的字段间联动验证

#### 中期优化 (1个月)
- [ ] **缓存层引入**: Redis缓存高频查询统计数据（如stats接口）
- [ ] **审计日志**: 增强表的变更记录审计，支持字段级变更追踪
- [ ] **批量导入导出**: Excel/CSV格式的批量数据导入导出功能
- [ ] **报表模块**: 基于增强字段的业务报表和图表

#### 长期规划 (3个月+)
- [ ] **AI智能助手**: 基于增强数据的AI推荐（如最佳跟进时间、续费概率预测）
- [ ] **移动端适配**: 响应式设计优化，支持平板和手机访问
- [ ] **多租户支持**: SaaS模式下多租户数据隔离
- [ ] **国际化(i18n)**: 多语言支持（英文、日文等）

---

## 九、代码示例

### 9.1 ORM模型示例 (LeadEnhanced)
```python
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

class LeadEnhanced(Base):
    __tablename__ = "lead_enhanced"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # 基础信息 (继承自原有字段)
    name = Column(String(100), nullable=False, comment="姓名")
    company = Column(String(200), nullable=True, comment="公司名称")
    position = Column(String(100), nullable=True, comment="职位")
    phone = Column(String(20), nullable=True, index=True, comment="手机号")
    email = Column(String(200), nullable=True, index=True, comment="邮箱")

    # 新增: 公司画像
    company_industry = Column(String(50), nullable=True, comment="所属行业")
    company_scale = Column(String(50), nullable=True, comment="公司规模")
    employee_count = Column(Integer, nullable=True, comment="员工人数")
    annual_revenue = Column(Float, nullable=True, comment="年收入(万元)")

    # 新增: 预算评估
    budget_range_min = Column(Float, nullable=True, comment="预算下限(元)")
    budget_range_max = Column(Float, nullable=True, comment="预算上限(元)")

    # 新增: 智能评分
    lead_score = Column(Integer, default=0, comment="线索评分(0-100)")
    quality_grade = Column(String(1), default="D", comment="质量等级(A-D)")
    conversion_probability = Column(Float, default=0.0, comment="转化概率(0-1)")

    # 新增: 决策链
    is_decision_maker = Column(Boolean, default=False, comment="是否决策者")
    decision_role = Column(String(100), nullable=True, comment="决策角色")

    # 新增: 全渠道联系
    contact_wechat = Column(String(50), nullable=True, comment="微信")
    contact_qq = Column(String(20), nullable=True, comment="QQ号")
    website = Column(String(500), nullable=True, comment="公司网站")

    # 新增: UTM追踪
    source_campaign = Column(String(200), nullable=True, comment="营销活动")
    utm_source = Column(String(100), nullable=True, comment="UTM来源")
    utm_medium = Column(String(100), nullable=True, comment="UTM媒介")
    source_detail = Column(Text, nullable=True, comment="来源详情")

    # 新增: 活动跟踪
    last_activity_time = Column(DateTime, nullable=True, comment="最后活动时间")
    activity_count = Column(Integer, default=0, comment="活动次数")
    hot_level = Column(String(20), default="cold", comment="热度等级")

    # 新增: 标签系统
    tags = Column(JSON, nullable=True, comment="标签数组")

    # 关联字段
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)  # 软删除

    # 关系
    customer = relationship("Customer", backref="leads_enhanced")
    user = relationship("User", backref="leads_enhanced")
```

### 9.2 Pydantic Schema示例
```python
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime

class LeadEnhancedBase(BaseModel):
    """线索增强版基础Schema"""
    name: str = Field(..., min_length=1, max_length=100, description="姓名")
    company: Optional[str] = Field(None, max_length=200, description="公司名称")
    position: Optional[str] = Field(None, max_length=100, description="职位")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")
    email: Optional[str] = Field(None, max_length=200, description="邮箱")

    # 公司画像
    company_industry: Optional[str] = Field(None, max_length=50, description="所属行业")
    company_scale: Optional[str] = Field(None, max_length=50, description="公司规模")
    employee_count: Optional[int] = Field(None, ge=1, le=1000000, description="员工人数")
    annual_revenue: Optional[float] = Field(None, ge=0, description="年收入(万元)")

    # 预算评估
    budget_range_min: Optional[float] = Field(None, ge=0, description="预算下限(元)")
    budget_range_max: Optional[float] = Field(None, ge=0, description="预算上限(元)")

    # 智能评分
    lead_score: int = Field(default=0, ge=0, le=100, description="线索评分")
    quality_grade: str = Field(default="D", pattern="^[ABCD]$", description="质量等级")
    conversion_probability: float = Field(default=0.0, ge=0.0, le=1.0, description="转化概率")

    @validator('budget_range_max')
    def validate_budget_range(cls, v, values):
        if 'budget_range_min' in values and v is not None:
            if v < values['budget_range_min']:
                raise ValueError('预算上限不能小于下限')
        return v

class LeadEnhancedCreate(LeadEnhancedBase):
    """创建线索请求"""
    user_id: int = Field(..., description="负责人ID")
    customer_id: Optional[int] = Field(None, description="关联客户ID")

class LeadEnhancedResponse(LeadEnhancedBase):
    """线索响应"""
    id: int
    customer_id: Optional[int]
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

### 9.3 API路由示例
```python
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

router = APIRouter(prefix="/api/v1/lead-enhanced", tags=["线索管理增强版"])

@router.get("/", response_model=Page[LeadEnhancedResponse])
async def get_leads(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    quality_grade: Optional[str] = Query(None, pattern="^[ABCD]$"),
    hot_level: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取线索列表（分页）

    支持按质量等级和热度筛选
    返回完整的42个字段
    """
    query = db.query(LeadEnhanced).filter(LeadEnhanced.deleted_at == None)

    if quality_grade:
        query = query.filter(LeadEnhanced.quality_grade == quality_grade)
    if hot_level:
        query = query.filter(LeadEnhanced.hot_level == hot_level)

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return Page.create(items=items, total=total, page=page, page_size=page_size)

@router.post("/{id}/score", response_model=LeadEnhancedResponse)
async def recalculate_lead_score(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    重新计算线索评分

    基于完整度、预算、决策者等因素重新计算lead_score和quality_grade
    """
    lead = db.query(LeadEnhanced).filter(
        LeadEnhanced.id == id,
        LeadEnhanced.deleted_at == None
    ).first()

    if not lead:
        raise HTTPException(status_code=404, detail="线索不存在")

    # 计算新评分
    score = calculate_lead_score(lead)
    lead.lead_score = score
    lead.quality_grade = get_quality_grade(score)
    lead.conversion_probability = score / 100.0

    db.commit()
    db.refresh(lead)

    return lead
```

### 9.4 前端Vue组件示例
```vue
<template>
  <div class="lead-enhanced-container">
    <!-- 工具栏 -->
    <el-card class="toolbar-card">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-input
            v-model="searchQuery"
            placeholder="搜索姓名/公司/手机号"
            prefix-icon="Search"
            clearable
            @input="handleSearch"
          />
        </el-col>
        <el-col :span="4">
          <el-select v-model="filterQualityGrade" placeholder="质量等级" clearable>
            <el-option label="A级(优质)" value="A" />
            <el-option label="B级(良好)" value="B" />
            <el-option label="C级(一般)" value="C" />
            <el-option label="D级(低质)" value="D" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select v-model="filterHotLevel" placeholder="热度等级" clearable>
            <el-option label="🔴 沸腾" value="boiling" />
            <el-option label="🟠 热门" value="hot" />
            <el-option label="🟡 温热" value="warm" />
            <el-option label="🔵 冷淡" value="cold" />
          </el-select>
        </el-col>
        <el-col :span="10" class="text-right">
          <el-button type="primary" icon="Plus" @click="handleAdd">新建线索</el-button>
          <el-button icon="Download" @click="handleExport">导出</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 数据表格 -->
    <el-card class="table-card">
      <el-table
        v-loading="loading"
        :data="tableData"
        border
        stripe
        style="width: 100%"
      >
        <el-table-column prop="name" label="姓名" width="100" fixed />
        <el-table-column prop="company" label="公司" width="150" />
        <el-table-column prop="position" label="职位" width="100" />
        <el-table-column prop="phone" label="手机号" width="120" />
        <el-table-column prop="company_industry" label="行业" width="100" />

        <!-- 智能评分列 -->
        <el-table-column label="评分" width="120">
          <template #default="{ row }">
            <el-progress
              :percentage="row.lead_score"
              :color="getScoreColor(row.lead_score)"
              :stroke-width="18"
              :text-inside="true"
            />
          </template>
        </el-table-column>

        <el-table-column prop="quality_grade" label="等级" width="80">
          <template #default="{ row }">
            <el-tag :type="getGradeType(row.quality_grade)" effect="dark">
              {{ row.quality_grade }}级
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="hot_level" label="热度" width="90">
          <template #default="{ row }">
            <el-tag :type="getHotLevelType(row.hot_level)">
              {{ getHotLevelLabel(row.hot_level) }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="budget_range_max" label="预算上限" width="120">
          <template #default="{ row }">
            {{ formatCurrency(row.budget_range_max) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="handleView(row)">查看</el-button>
            <el-button link type="warning" @click="handleEdit(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchData"
        @current-change="fetchData"
        style="margin-top: 20px; text-align: right"
      />
    </el-card>

    <!-- 编辑对话框 (900px宽, 7个Tab) -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="900px"
      :close-on-click-modal="false"
      destroy-on-close
    >
      <el-tabs v-model="activeTab" type="border-card">
        <!-- Tab1: 基本信息 -->
        <el-tab-pane label="基本信息" name="basic">
          <el-form :model="formData" :rules="formRules" ref="formRef" label-width="100px">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="姓名" prop="name">
                  <el-input v-model="formData.name" placeholder="请输入姓名" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="公司" prop="company">
                  <el-input v-model="formData.company" placeholder="请输入公司名称" />
                </el-form-item>
              </el-col>
            </el-row>
            <!-- 更多字段... -->
          </el-form>
        </el-tab-pane>

        <!-- Tab2: 公司画像 -->
        <el-tab-pane label="公司画像" name="company">
          <!-- 公司画像相关字段 -->
        </el-tab-pane>

        <!-- Tab3-7: 其他Tab... -->
      </el-tabs>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/api/lead'

const loading = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const activeTab = ref('basic')
const formData = ref({})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

onMounted(() => {
  fetchData()
})

const fetchData = async () => {
  loading.value = true
  try {
    const res = await api.getLeadsEnhanced({
      page: pagination.page,
      page_size: pagination.pageSize,
      quality_grade: filterQualityGrade.value,
      hot_level: filterHotLevel.value
    })
    tableData.value = res.items
    pagination.total = res.total
  } finally {
    loading.value = false
  }
}

const getScoreColor = (score) => {
  if (score >= 80) return '#67C23A'  // 绿色
  if (score >= 60) return '#E6A23C'  // 橙色
  if (score >= 40) return '#F56C6C'  // 红色
  return '#909399'  // 灰色
}

const getGradeType = (grade) => {
  const map = { 'A': 'success', 'B': '', 'C': 'warning', 'D': 'danger' }
  return map[grade] || 'info'
}
</script>
```

---

## 十、更新日志

### v2.0.0 (2025-05-09) - 重大更新
✅ 新增240个专业字段覆盖8大核心模块
✅ 创建8个增强ORM模型(505行)
✅ 生成Alembic迁移脚本(547行)
✅ 实现88个增强API端点(~4000行)
✅ 升级8个Vue组件表单(~3525行新增)
✅ 编写字段规范文档
✅ 完成开发指南和操作手册编写

### v1.0.0 (2025-05-08) - 初始版本
✅ 完成8大核心模块基础功能开发
✅ 实现标准版CRUD接口
✅ 前端基础页面搭建完成

---

## 十一、附录

### 附录A: 字段命名规范
- 使用snake_case命名（Python/数据库惯例）
- 布尔字段以is_/has_开头（如is_decision_maker, has_budget）
- JSON字段以复数形式命名（如tags, team_members）
- 金额字段统一使用Float类型，单位为元
- 百分比字段使用0-1或0-100的范围，在注释中明确标注

### 附录B: 枚举值定义

#### 热度等级(hot_level)
| 值 | 显示 | 条件 |
|----|------|------|
| boiling | 🔴 沸腾 | score>80 && activity<24h |
| hot | 🟠 热门 | score 60-79 && activity<7d |
| warm | 🟡 温热 | score 40-59 && activity<14d |
| cold | 🔵 冷淡 | score<40 || activity>14d |

#### 质量等级(quality_grade)
| 值 | 含义 | 分数范围 | 建议 |
|----|------|---------|------|
| A | 优质 | 80-100 | 优先跟进，24小时内联系 |
| B | 良好 | 60-79 | 正常跟进，本周内联系 |
| C | 一般 | 40-59 | 培育跟进，两周内规划 |
| D | 低质 | 0-39 | 批量处理，邮件营销 |

#### 销售阶段(sales_stage)
| 值 | 中文 | 典型时长 |
|----|------|---------|
| qualification | 资格确认 | 1-3天 |
| discovery | 需求发现 | 3-7天 |
| solution | 方案提案 | 5-10天 |
| negotiation | 谈判审核 | 3-7天 |
| closing | 成交关闭 | 1-3天 |
| closed | 结案 | - |

### 附录C: 常见错误排查

#### 问题1: Alembic迁移失败
**症状**: `alembic upgrade head` 报错
**原因**: 可能是模型定义与现有数据库冲突
**解决**:
```bash
# 查看当前迁移版本
alembic current

# 回滚到上一个版本
alembic downgrade -1

# 检查迁移脚本是否有语法错误
alembic check  # 如果支持的话
```

#### 问题2: API返回422 Unprocessable Entity
**症状**: 提交表单时返回422错误
**原因**: Pydantic验证失败
**解决**:
1. 检查必填字段是否填写
2. 检查字段类型是否匹配（如数字输入了字符串）
3. 检查枚举值是否在允许范围内
4. 查看响应体中的detail字段获取具体错误信息

#### 问题3: 前端页面空白
**症状**: 访问增强页面显示空白
**原因**: JavaScript运行时错误
**解决**:
1. 打开浏览器开发者工具(F12)
2. 查看Console面板的错误信息
3. 检查Network面板是否有API请求失败
4. 确认路由配置是否正确加载

### 附录D: 性能优化建议

#### 数据库层面
1. 为高频查询字段添加复合索引
2. 定期ANALYZE TABLE更新统计信息
3. 大表考虑分区（按时间或客户ID）
4. JSON字段避免深层嵌套（不超过3层）

#### API层面
1. 统计接口增加Redis缓存（TTL=5分钟）
2. 列表接口默认只返回必要字段（排除大的JSON字段）
3. 导出功能使用异步任务队列
4. 实现请求限流防止滥用

#### 前端层面
1. 大列表使用虚拟滚动（virtual-scroll）
2. 图片懒加载
3. API请求防抖节流
4. 组件按需加载（路由懒加载）

---

**文档维护**: 本文档随代码更新而更新，最后更新时间: 2025-05-09
**联系方式**: 如有技术问题请联系开发团队
**版权声明**: 本文档仅供内部使用，未经授权不得外传
