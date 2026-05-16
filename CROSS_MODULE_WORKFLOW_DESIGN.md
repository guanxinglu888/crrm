# CRM系统跨模块工作流设计方案

## 文档信息
- **文档版本**: V1.0
- **创建日期**: 2026-05-09
- **作者**: 系统架构师
- **状态**: 设计阶段
- **适用范围**: CRM系统8大模块（线索、商机、报价、合同、交付、回访、续费、日程）

---

## 一、现状分析

### 1.1 当前痛点描述
```
场景：销售小李的一天
09:00 展会拿到名片 → 打开【线索管理】录入信息 → 填写20个字段 → 保存
09:30 判断是高意向客户 → 手动复制公司名/电话/联系人 → 切换到【商机管理】→ 新建商机 → 再次填写类似信息 → 保存
10:00 跟进客户 → 回到【商机管理】→ 编辑 → 更新阶段
10:30 客户要报价 → 记下商机ID → 切换到【报价管理】→ 新建报价 → 手动输入客户名称/金额 → 重复输入...
...（每次切换都要手动复制粘贴）

时间浪费统计：
- 每次跨模块数据搬运：约2-3分钟
- 每天跨模块操作次数：约20-50次
- 每天浪费时间：约40-150分钟（占工作时间的8-30%）
```

### 1.2 数据孤岛问题图示
```
┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐
│  线索   │   │  商机   │   │  报价   │   │  合同   │
│ Management│   │Management│  │Management│  │Management│
└────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘
     │              │              │              │
     ✗              ✗              ✗              ✗
     └──────────────┴──────────────┴──────────────┘
                    ❌ 无法自动流转
```

### 1.3 业务影响分析

| 影响维度 | 当前问题 | 严重程度 |
|---------|---------|---------|
| **效率** | 重复数据录入占用大量时间 | 🔴 高 |
| **准确性** | 手动复制容易出错（电话号码、金额等） | 🔴 高 |
| **追踪性** | 无法追溯线索→商机的转化路径 | 🟡 中 |
| **协同** | 团队成员无法看到完整客户旅程 | 🟡 中 |
| **决策** | 缺乏全流程数据分析能力 | 🟠 中高 |

---

## 二、目标流程设计

### 2.1 核心销售链路（主流程）
```
线索(Lead) 
  ↓ [一键转化]
商机(Opportunity) 
  ↓ [从商机创建]
报价(Quotation) 
  ↓ [报价接受后]
合同(Contract) 
  ↓ [合同签订后]
交付(Delivery) 
  ↓ [交付过程中]
回访(FollowUp) 
  ↓ [合同到期前]
续费(Renewal) ← 循环回到商机/合同
```

### 2.2 辅助流程（支线）
```
日程(Reminder) ← 贯穿全流程（任何环节都可以创建提醒）
```

### 2.3 流程状态定义

#### 线索状态流转
```
新线索(new) → 已联系(contacted) → 已转化(converted) / 已流失(lost)
                                    ↓
                              商机模块
```

#### 商机阶段流转
```
资格确认(qualification) → 需求发现(discovery) → 方案提案(solution) → 谈判协商(negotiation) → 成交/关闭(won/closed_lost)
                                                                 ↓
                                                           报价模块
```

#### 报价状态流转
```
草稿(draft) → 已发送(sent) → 已查看(viewed) → 协商中(negotiating) → 已接受(accepted) / 已拒绝(rejected)
                                                                              ↓
                                                                        合同模块
```

#### 合同状态流转
```
草稿(draft) → 审批中(pending_approval) → 待签署(pending_sign) → 已签署(signed) → 执行中(active) → 已完成(completed) / 已取消(cancelled)
                                                                                                   ↓
                                                                                                 交付模块
```

#### 交付状态流转
```
初始化(initialized) → 进行中(in_progress) → 已完成(completed) / 已暂停(paused) / 已取消(cancelled)
                          ↓
                      回访模块
```

---

## 三、详细流转设计方案

### 3.1 线索 → 商机转化

#### 3.1.1 UI设计
在线索详情页或列表页添加按钮：
```vue
<!-- 线索列表页 - 操作列 -->
<el-table-column label="操作" width="200">
  <template #default="{row}">
    <el-button size="small" @click="convertToOpportunity(row)">
      🔄 转为商机
    </el-button>
    <el-button size="small" type="success" @click="quickConvert(row)">
      ⚡ 快速转化
    </el-button>
  </template>
</el-table-column>
```

#### 3.1.2 转化对话框
```vue
<el-dialog v-model="showConvertDialog" title="🔄 线索转化为商机" width="700px">
  <div class="convert-preview">
    <el-card shadow="never" class="source-data">
      <template #header><strong>📋 来源线索信息</strong></template>
      <el-descriptions :column="2" border size="small">
        <el-descriptions-item label="公司名称">{{ sourceLead.company_name }}</el-descriptions-item>
        <el-descriptions-item label="联系人">{{ sourceLead.contact_person }}</el-descriptions-item>
        <el-descriptions-item label="联系电话">{{ sourceLead.phone }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ sourceLead.email }}</el-descriptions-item>
        <el-descriptions-item label="行业">{{ sourceLead.industry }}</el-descriptions-item>
        <el-descriptions-item label="来源">{{ sourceLead.source }}</el-descriptions-item>
        <el-descriptions-item label="预算范围">
          ¥{{ sourceLead.budget_range_min }} - ¥{{ sourceLead.budget_range_max }}
        </el-descriptions-item>
        <el-descriptions-item label="质量等级">
          <el-tag :type="getGradeType(sourceLead.quality_grade)">
            {{ sourceLead.quality_grade }}
          </el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
  
  <el-divider>📝 商机信息补充（必填项已自动填充）</el-divider>
  
  <el-form :model="opportunityForm" label-width="110px">
    <!-- 自动填充的字段（灰色背景标识） -->
    <el-form-item label="商机名称">
      <el-input v-model="opportunityForm.opportunity_name" 
        :placeholder="`${sourceLead.company_name} - 合作项目`" />
    </el-form-item>
    
    <el-row :gutter="16">
      <el-col :span="12">
        <el-form-item label="关联客户">
          <el-select v-model="opportunityForm.customer_id" filterable>
            <!-- 如果线索已有customer_id则自动选中 -->
            <el-option :label="sourceLead.company_name" :value="sourceLead.customer_id" />
            <!-- 或搜索其他客户 -->
          </el-select>
        </el-form-item>
      </el-col>
      <el-col :span="12">
        <el-form-item label="预估金额">
          <el-input-number v-model="opportunityForm.estimated_amount" 
            :placeholder="sourceLead.budget_range_max || '请输入'" />
        </el-form-item>
      </el-col>
    </el-row>
    
    <el-form-item label="商机阶段">
      <el-select v-model="opportunityForm.stage">
        <el-option label="资格确认" value="qualification" />
        <el-option label="需求发现" value="discovery" />
        <el-option label="方案提案" value="solution" />
      </el-select>
    </el-form-item>
    
    <el-form-item label="备注">
      <el-input v-model="opportunityForm.remark" type="textarea" 
        :placeholder="`从线索转化 | 原线索ID: ${sourceLead.id}`" />
    </el-form-item>
  </el-form>
  
  <template #footer>
    <el-button @click="showConvertDialog = false">取消</el-button>
    <el-button type="primary" @click="confirmConvert" :loading="converting">
      ✅ 确认转化（将同步更新线索状态为"已转化"）
    </el-button>
  </template>
</el-dialog>
```

#### 3.1.3 API设计
```python
@router.post("/lead/{lead_id}/convert-to-opportunity")
async def convert_lead_to_opportunity(
    lead_id: int,
    opportunity_data: OpportunityCreateBase,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    线索转商机API
    
    流程：
    1. 读取线索完整数据
    2. 创建商机记录（自动携带线索的核心字段）
    3. 更新线索状态为"已转化"(status=2)
    4. 设置线索的converted_opportunity_id外键
    5. 创建系统提醒通知相关负责人
    6. 返回商机ID以便前端跳转
    
    自动携带字段映射：
    lead.company_name → opportunity.related_company
    lead.contact_person → opportunity.primary_contact
    lead.phone/email → opportunity.contact_phone/email
    lead.customer_id → opportunity.customer_id
    lead.budget_range_max → opportunity.estimated_amount
    lead.source → opportunity.source
    lead.owner_id → opportunity.owner_id
    lead.tags → opportunity.tags
    """
```

#### 3.1.4 字段映射规则表

| 来源字段（线索） | 目标字段（商机） | 映射规则 | 是否必填 |
|----------------|----------------|----------|---------|
| company_name | related_company | 直接映射 | 是 |
| contact_person | primary_contact | 直接映射 | 是 |
| phone | contact_phone | 直接映射 | 是 |
| email | contact_email | 直接映射 | 否 |
| customer_id | customer_id | 直接映射 | 是 |
| budget_range_max | estimated_amount | 取最大值 | 否 |
| source | source | 直接映射 | 否 |
| owner_id | owner_id | 直接映射 | 是 |
| industry | industry | 直接映射 | 否 |
| tags | tags | JSON数组拷贝 | 否 |

#### 3.1.5 数据校验规则

```javascript
// 前端校验
const convertValidationRules = {
  // 必须满足的条件才能转化
  requiredFields: ['company_name', 'contact_person', 'phone'],
  
  // 线索状态检查
  allowedStatuses: ['new', 'contacted'], // 只有新线索或已联系的可转化
  
  // 质量等级建议
  recommendedGrades: ['A', 'B', 'C'], // A/B/C级推荐转化，D级需确认
  
  // 商机必填字段验证
  opportunityRequired: ['opportunity_name', 'customer_id', 'estimated_amount']
}

// 后端校验
def validate_lead_conversion(lead_id, db):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="线索不存在")
    if lead.status == 'converted':
        raise HTTPException(status_code=400, detail="该线索已转化为商机")
    if lead.status == 'lost':
        raise HTTPException(status_code=400, detail="已流失的线索无法转化")
    return True
```

---

### 3.2 商机 → 报价创建

#### 3.2.1 UI设计
在商机详情页添加"创建报价"按钮：
```vue
<el-button type="warning" icon="Document" @click="createQuotationFromOpportunity(currentOpportunity)">
  📄 创建报价（自动带入商机的客户和金额）
</el-button>
```

#### 3.2.2 报价预填充逻辑
```javascript
function createQuotationFromOpportunity(opportunity) {
  quotationFormData.value = {
    // 自动带入
    customer_id: opportunity.customer_id,
    customer_name: opportunity.customer?.company_name,
    opportunity_id: opportunity.id,
    opportunity_name: opportunity.opportunity_name,
    final_amount: opportunity.estimated_amount, // 预估金额作为初始报价
    contact_person: opportunity.primary_contact,
    contact_phone: opportunity.contact_phone,
    
    // 用户需填写
    quotation_title: `${opportunity.customer?.company_name || ''} - ${opportunity.opportunity_name || '项目'} 报价方案`,
    discount_rate: 0,
    valid_until: getDateAfterDays(30),
    
    // 元数据
    source_type: 'opportunity',
    source_id: opportunity.id
  }
  
  showCreateDialog.value = true
}
```

#### 3.2.3 API端点
```python
@router.post("/opportunity/{opp_id}/create-quotation")
async def create_quotation_from_opportunity(
    opp_id: int,
    quotation_data: QuotationCreateBase,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    从商机创建报价
    
    自动携带：
    - 客户信息（customer_id, company_name）
    - 联系人信息
    - 预估金额作为基准价格
    - 关联商机ID
    """
    # 1. 验证商机存在且状态有效
    opportunity = get_opportunity_by_id(opp_id, db)
    if not opportunity:
        raise HTTPException(404, "商机不存在")
    
    # 2. 创建报价记录
    quotation = create_quotation(
        db=db,
        data={
            **quotation_data.dict(),
            "opportunity_id": opp_id,
            "created_from": "opportunity",
            "owner_id": current_user["id"]
        }
    )
    
    # 3. 更新商机的关联报价列表
    update_opportunity_quotations(db, opp_id, quotation.id)
    
    # 4. 记录操作日志
    log_operation(
        db=db,
        user_id=current_user["id"],
        action="create_quotation_from_opportunity",
        target_type="quotation",
        target_id=quotation.id,
        details=f"从商机[{opp_id}]创建报价"
    )
    
    return {"success": True, "quotation_id": quotation.id}
```

#### 3.2.4 多报价场景处理

一个商机可能对应多个报价版本：

```javascript
// 报价版本管理
const quotationVersions = ref([])

// 当从同一商机再次创建报价时
function createNewQuotationVersion(opportunity) {
  const existingCount = quotationVersions.value.filter(
    q => q.opportunity_id === opportunity.id
  ).length
  
  quotationFormData.value = {
    ...baseQuotationData(opportunity),
    version: existingCount + 1,
    parent_quotation_id: quotationVersions.value[existingCount - 1]?.id || null,
    quotation_title: `${opportunity.customer?.company_name} - ${opportunity.opportunity_name} 报价V${existingCount + 1}`
  }
}
```

---

### 3.3 报价接受 → 合同草稿

#### 3.3.1 触发条件
当报价状态变为"accepted"时，弹出提示：
```vue
<ElNotification({
  title: '🎉 报价已被接受！',
  message: '是否基于此报价生成合同草稿？',
  type: 'success',
  duration: 0, // 不自动关闭
  position: 'top-right',
  onClick: () => generateContractFromQuotation(currentQuotation)
})
```

#### 3.3.2 合同自动生成逻辑
```javascript
async function generateContractFromQuotation(quotation) {
  contractFormData.value = {
    // 从报价带入
    customer_id: quotation.customer_id,
    amount: quotation.grand_total || quotation.final_amount,
    currency: quotation.currency,
    payment_terms: quotation.payment_terms,
    delivery_terms: quotation.delivery_terms,
    
    // 合同特有字段
    contract_name: `${quotation.quotation_title.replace('报价', '合同')}`,
    contract_type: 'sales',
    sign_date: new Date(),
    start_date: new Date(),
    end_date: getDateAfterMonths(quotation.contract_length_months || 12),
    
    // 关联
    source_quotation_id: quotation.id,
    source_opportunity_id: quotation.opportunity_id
  }
  
  // 切换到合同管理的创建页面（或打开合同创建对话框）
  router.push({ 
    name: 'ContractCreate', 
    query: { from: 'quotation', id: quotation.id } 
  })
}
```

#### 3.3.3 合同生成API
```python
@router.post("/quotation/{quote_id}/generate-contract")
async def generate_contract_from_quotation(
    quote_id: int,
    contract_data: ContractCreateBase,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    从报价生成合同草稿
    
    业务规则：
    1. 只有"已接受"状态的报价才能生成合同
    2. 一个报价只能生成一份合同
    3. 合同初始状态为"草稿"
    4. 自动携带报价的金额、条款等信息
    """
    quotation = get_quotation_by_id(quote_id, db)
    
    # 状态校验
    if quotation.status != 'accepted':
        raise HTTPException(400, "只有已接受的报价才能生成合同")
    
    # 检查是否已有合同
    existing_contract = db.query(Contract).filter(
        Contract.source_quotation_id == quote_id
    ).first()
    if existing_contract:
        raise HTTPException(400, "该报价已生成过合同")
    
    # 创建合同
    contract = Contract(
        **contract_data.dict(),
        source_quotation_id=quote_id,
        status='draft',
        created_by=current_user['id']
    )
    db.add(contract)
    db.commit()
    
    # 更新报价状态
    quotation.contract_generated = True
    db.commit()
    
    return {"success": True, "contract_id": contract.id}
```

---

### 3.4 合同签订 → 交付项目创建

#### 3.4.1 触发时机
合同状态变为"signed"（已签署）后：
```vue
<ElNotification({
  title: '📝 合同已签署！',
  message: '是否立即创建交付项目？',
  type: 'success',
  actions: [
    { text: '创建交付', onClick: createDeliveryFromContract },
    { text: '稍后', type: 'default' }
  ]
})
```

#### 3.4.2 交付项目初始化
```javascript
function createDeliveryFromContract(contract) {
  deliveryFormData.value = {
    contract_id: contract.id,
    customer_id: contract.customer_id,
    project_name: `[${contract.contract_name}] 项目交付`,
    
    // 时间计划基于合同期限
    planned_start_date: new Date(),
    planned_end_date: getDateAfterDays(contract.delivery_days || 90),
    
    // 团队预设
    project_manager_id: contract.owner_id,
    
    // 里程碑模板（根据合同类型）
    milestones: getDefaultMilestones(contract.contract_type),
    
    // 来源追踪
    source_contract_id: contract.id
  }
}
```

#### 3.4.3 里程碑模板配置

```javascript
// 根据合同类型返回默认里程碑
function getDefaultMilestones(contractType) {
  const templates = {
    'sales': [
      { name: '项目启动', duration_days: 3, deliverables: ['启动会议纪要'] },
      { name: '需求调研', duration_days: 7, deliverables: ['需求规格说明书'] },
      { name: '方案设计', duration_days: 10, deliverables: ['技术方案文档'] },
      { name: '开发实施', duration_days: 30, deliverables: ['系统部署'] },
      { name: '测试验收', duration_days: 7, deliverables: ['验收报告'] },
      { name: '培训移交', duration_days: 5, deliverables: ['用户手册', '培训记录'] }
    ],
    'service': [
      { name: '服务开通', duration_days: 1, deliverables: ['账号开通确认'] },
      { name: '首次使用指导', duration_days: 3, deliverables: ['使用指南'] },
      { name: '定期巡检', duration_days: 0, deliverables: [], recurring: true }
    ],
    'consulting': [
      { name: '项目入场', duration_days: 2, deliverables: ['入场报告'] },
      { name: '现状诊断', duration_days: 10, deliverables: ['诊断报告'] },
      { name: '方案制定', duration_days: 15, deliverables: ['咨询方案'] },
      { name: '辅导实施', duration_days: 60, deliverables: ['实施总结'] }
    ]
  }
  
  return templates[contractType] || templates['sales']
}
```

#### 3.4.4 交付创建API
```python
@router.post("/contract/{contract_id}/create-delivery")
async def create_delivery_from_contract(
    contract_id: int,
    delivery_data: DeliveryCreateBase,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    从合同创建交付项目
    
    触发条件：
    - 合同状态必须为"signed"
    - 同一合同只能有一个活跃的交付项目
    """
    contract = get_contract_by_id(contract_id, db)
    
    if contract.status != 'signed':
        raise HTTPException(400, "只有已签署的合同才能创建交付项目")
    
    # 检查是否已有活跃交付
    active_delivery = db.query(Delivery).filter(
        Delivery.contract_id == contract_id,
        Delivery.status.in_(['initialized', 'in_progress'])
    ).first()
    
    if active_delivery:
        raise HTTPException(400, "该合同已有进行中的交付项目")
    
    delivery = Delivery(
        **delivery_data.dict(),
        contract_id=contract_id,
        status='initialized',
        created_by=current_user['id']
    )
    db.add(delivery)
    
    # 更新合同关联
    contract.delivery_id = delivery.id
    db.commit()
    
    # 创建默认里程碑任务
    create_milestone_tasks(delivery.id, delivery_data.milestones, db)
    
    return {"success": True, "delivery_id": delivery.id}
```

---

### 3.5 交付过程 → 回访跟进

#### 3.5.1 集成方式
在交付详情页嵌入回访入口：
```vue
<div class="delivery-followup-section">
  <el-divider>📞 本次交付回访</el-divider>
  
  <el-button type="primary" plain icon="Phone" @click="createFollowUpFromDelivery(delivery)">
    创建回访记录（自动关联本交付项目）
  </el-button>
  
  <!-- 最近3次回访记录 -->
  <div class="recent-followups">
    <FollowUpCard v-for="fp in recentFollowups" :key="fp.id" :data="fp" />
  </div>
</div>
```

#### 3.5.2 回访数据预填充
```javascript
function createFollowUpFromDelivery(delivery) {
  followUpFormData.value = {
    // 自动关联
    delivery_id: delivery.id,
    contract_id: delivery.contract_id,
    customer_id: delivery.customer_id,
    customer_name: delivery.customer?.company_name,
    contact_person: delivery.project_manager?.name || delivery.customer?.primary_contact,
    
    // 回访类型预设
    follow_up_type: 'delivery_check', // 交付检查类回访
    priority: 'normal',
    
    // 计划时间
    planned_date: getNextWorkDay(3), // 3个工作日后
    
    // 回访内容模板
    content_template: `关于【${delivery.project_name}】的交付进度确认与满意度调查`
  }
  
  showFollowUpDialog.value = true
}
```

#### 3.5.3 回访触发策略

```javascript
// 交付过程中的关键节点自动创建回访计划
const deliveryFollowUpTriggers = [
  {
    trigger: 'milestone_complete', // 里程碑完成时
    delay_days: 1, // 延迟1天
    type: 'milestone_review',
    template: '{milestone_name}完成确认'
  },
  {
    trigger: 'delivery_complete', // 交付完成时
    delay_days: 7, // 7天后
    type: 'satisfaction_survey',
    template: '项目交付满意度调查'
  },
  {
    trigger: 'delivery_complete', // 交付完成时
    delay_days: 30, // 30天后
    type: 'usage_followup',
    template: '系统使用情况回访'
  },
  {
    trigger: 'issue_reported', // 问题上报时
    delay_days: 0, // 立即
    type: 'issue_tracking',
    template: '问题处理进度跟踪'
  }
]
```

---

### 3.6 合同到期 → 续费提醒

#### 3.6.1 定时检查机制
```javascript
// 续费预警系统
function checkRenewalAlerts() {
  const contracts = getContractsExpiringIn(90) // 90天内到期
  
  contracts.forEach(contract => {
    if (!hasRenewalRecord(contract.id)) {
      ElNotification({
        title: '⏰ 续费提醒',
        message: `《${contract.contract_name}》将在${getDaysUntilExpiry(contract.end_date)}天后到期`,
        type: 'warning',
        onClick: () => createRenewalFromContract(contract)
      })
    }
  })
}
```

#### 3.6.2 续费预警时间线

```javascript
const renewalAlertTimeline = [
  { days_before: 90, level: 'info', message: '合同即将到期，请评估续费意向' },
  { days_before: 60, level: 'warning', message: '合同60天后到期，建议开始续费沟通' },
  { days_before: 30, level: 'error', message: '合同30天后到期，请尽快确认续费事宜' },
  { days_before: 14, level: 'error', message: '紧急：合同即将到期！' },
  { days_before: 7, level: 'critical', message: '⚠️ 合同7天内到期，必须立即处理' }
]
```

#### 3.6.3 续费发起流程
```javascript
async function createRenewalFromContract(contract) {
  renewalFormData.value = {
    // 来源合同信息
    original_contract_id: contract.id,
    original_contract_name: contract.contract_name,
    customer_id: contract.customer_id,
    customer_name: contract.customer?.company_name,
    
    // 续费基础信息
    renewal_type: 'renewal', // 续费类型
    original_amount: contract.amount,
    suggested_amount: calculateRenewalAmount(contract), // 根据涨幅计算
    
    // 时间规划
    original_end_date: contract.end_date,
    suggested_start_date: getDayAfter(contract.end_date),
    suggested_end_date: getDateAfterMonths(12, contract.end_date),
    
    // 继承的服务内容
    inherited_services: contract.services,
    
    // 备注
    remark: `基于原合同《${contract.contract_name}》续费`
  }
  
  showRenewalDialog.value = true
}

// 续费金额计算（考虑涨价因素）
function calculateRenewalAmount(contract) {
  const baseAmount = contract.amount
  const yearsSinceStart = getYearsBetween(contract.start_date, new Date())
  
  // 第一年不涨价，之后每年涨3-5%
  let increaseRate = 0
  if (yearsSinceStart >= 1) {
    increaseRate = Math.min(yearsSince * 0.03, 0.15) // 最高15%
  }
  
  return Math.round(baseAmount * (1 + increaseRate))
}
```

#### 3.6.4 续费→新商机/合同闭环

```javascript
// 续费确认后，可以创建新的商机或直接生成新合同
function confirmRenewal(renewalData) {
  if (renewalData.needs_negotiation) {
    // 需要谈判 → 创建新商机
    createOpportunityFromRenewal(renewalData)
  } else {
    // 直接续费 → 生成新合同
    createContractFromRenewal(renewalData)
  }
}

// 续费转商机
function createOpportunityFromRenewal(renewalData) {
  return {
    opportunity_name: `${renewalData.customer_name} - ${renewalData.original_contract_name} 续费`,
    customer_id: renewalData.customer_id,
    estimated_amount: renewalData.suggested_amount,
    stage: 'negotiation', // 直接进入谈判阶段
    source: 'renewal',
    source_renewal_id: renewalData.id,
    original_contract_id: renewalData.original_contract_id,
    type: 'renewal' // 标记为续费型商机
  }
}
```

---

## 四、技术架构设计

### 4.1 数据关系模型增强

#### 4.1.1 ER关系图
```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│    Lead     │ 1:N   │ Opportunity │ 1:N   │  Quotation  │
│             ├──────►│             ├──────►│             │
│ converted_  │       │ quote_ids   │       │ contract_id│
│ opportunity│       │             │       │      ↓      │
│ _id        │       └─────────────┘       │   Contract  │
└─────────────┘                             │             │
                                           │ delivery_id│ → Delivery
                                           │ renewal_ids │ → Renewal
                                           └─────────────┘
```

#### 4.1.2 新增外键字段清单

| 表名 | 新增字段 | 类型 | 约束 | 说明 |
|------|---------|------|------|------|
| lead | converted_opportunity_id | BigInteger | FK → opportunity.id | 转化的商机ID，NULL表示未转化 |
| opportunity | quotation_ids | JSON | - | 关联的报价ID列表，如[1,2,3] |
| quotation | contract_id | BigInteger | FK → contract.id | 生成的合同ID |
| quotation | opportunity_id | BigInteger | FK → opportunity.id | 来源商机ID |
| contract | delivery_id | BigInteger | FK → delivery.id | 关联的交付项目ID |
| contract | source_quotation_id | BigInteger | FK → quotation.id | 来源报价ID |
| contract | renewal_ids | JSON | - | 关联的续费记录ID列表 |
| delivery | follow_up_ids | JSON | - | 交付过程中的回访ID列表 |
| delivery | contract_id | BigInteger | FK → contract.id | 所属合同ID |
| renewal | original_contract_id | BigInteger | FK → contract.id | 原合同ID |
| renewal | new_contract_id | BigInteger | FK → contract.id | 续费新合同ID |
| renewal | opportunity_id | BigInteger | FK → opportunity.id | 关联商机（如需要谈判） |

#### 4.1.3 数据库迁移脚本

```sql
-- ============================================
-- 跨模块工作流 - 数据库迁移脚本
-- 版本: V1.0
-- 日期: 2026-05-09
-- 说明: 为支持跨模块数据流转，新增关联字段
-- ============================================

-- 1. 线索表增加转化商机ID
ALTER TABLE leads ADD COLUMN converted_opportunity_id BIGINT NULL;
CREATE INDEX idx_leads_converted_opp ON leads(converted_opportunity_id);
ALTER TABLE leads ADD CONSTRAINT fk_leads_converted_opp 
  FOREIGN KEY (converted_opportunity_id) REFERENCES opportunities(id);

-- 2. 商机表增加报价ID列表
ALTER TABLE opportunities ADD COLUMN quotation_ids JSON NULL;
-- JSON格式示例: [1, 2, 3]

-- 3. 报价表增加关联字段
ALTER TABLE quotations ADD COLUMN contract_id BIGINT NULL;
ALTER TABLE quotations ADD COLUMN opportunity_id BIGINT NULL;
CREATE INDEX idx_quotes_contract ON quotations(contract_id);
CREATE INDEX idx_quotes_opportunity ON quotations(opportunity_id);
ALTER TABLE quotations ADD CONSTRAINT fk_quotes_contract 
  FOREIGN KEY (contract_id) REFERENCES contracts(id);
ALTER TABLE quotations ADD CONSTRAINT fk_quotes_opportunity 
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id);

-- 4. 合同表增加关联字段
ALTER TABLE contracts ADD COLUMN delivery_id BIGINT NULL;
ALTER TABLE contracts ADD COLUMN source_quotation_id BIGINT NULL;
ALTER TABLE contracts ADD COLUMN renewal_ids JSON NULL;
CREATE INDEX idx_contracts_delivery ON contracts(delivery_id);
CREATE INDEX idx_contracts_source_quote ON contracts(source_quotation_id);
ALTER TABLE contracts ADD CONSTRAINT fk_contracts_delivery 
  FOREIGN KEY (delivery_id) REFERENCES deliveries(id);
ALTER TABLE contracts ADD CONSTRAINT fk_contracts_source_quote 
  FOREIGN KEY (source_quotation_id) REFERENCES quotations(id);

-- 5. 交付表增加关联字段
ALTER TABLE deliveries ADD COLUMN follow_up_ids JSON NULL;
ALTER TABLE deliveries ADD COLUMN contract_id BIGINT NULL;
CREATE INDEX idx_deliveries_contract ON deliveries(contract_id);
ALTER TABLE deliveries ADD CONSTRAINT fk_deliveries_contract 
  FOREIGN KEY (contract_id) REFERENCES contracts(id);

-- 6. 续费表增加关联字段
ALTER TABLE renewals ADD COLUMN original_contract_id BIGINT NULL;
ALTER TABLE renewals ADD COLUMN new_contract_id BIGINT NULL;
ALTER TABLE renewals ADD COLUMN opportunity_id BIGINT NULL;
CREATE INDEX idx_renewals_original_contract ON renewals(original_contract_id);
CREATE INDEX idx_renewals_new_contract ON renewals(new_contract_id);
CREATE INDEX idx_renewals_opportunity ON renewals(opportunity_id);
ALTER TABLE renewals ADD CONSTRAINT fk_renewals_original_contract 
  FOREIGN KEY (original_contract_id) REFERENCES contracts(id);
ALTER TABLE renewals ADD CONSTRAINT fk_renewals_new_contract 
  FOREIGN KEY (new_contract_id) REFERENCES contracts(id);
ALTER TABLE renewals ADD CONSTRAINT fk_renewals_opportunity 
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id);

-- 7. 创建流程追踪表（可选，用于记录所有流转历史）
CREATE TABLE IF NOT EXISTS workflow_transitions (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    source_module VARCHAR(50) NOT NULL COMMENT '源模块',
    source_id BIGINT NOT NULL COMMENT '源记录ID',
    target_module VARCHAR(50) NOT NULL COMMENT '目标模块',
    target_id BIGINT NOT NULL COMMENT '目标记录ID',
    transition_type VARCHAR(50) NOT NULL COMMENT '转换类型',
    triggered_by BIGINT NOT NULL COMMENT '操作人ID',
    transition_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '转换时间',
    metadata JSON NULL COMMENT '额外元数据',
    remarks TEXT NULL COMMENT '备注',
    INDEX idx_transition_source (source_module, source_id),
    INDEX idx_transition_target (target_module, target_id),
    INDEX idx_transition_time (transition_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci 
COMMENT='工作流流转历史记录表';
```

---

### 4.2 API端点设计

#### 4.2.1 增强版API路由表

| 方法 | 路径 | 功能 | 认证 |
|------|------|------|------|
| POST | `/api/enhanced/lead/{id}/convert-to-opportunity` | 线索转商机 | ✅ |
| GET | `/api/enhanced/lead/{id}/conversion-status` | 查询线索转化状态 | ✅ |
| POST | `/api/enhanced/opportunity/{id}/create-quotation` | 商机创建报价 | ✅ |
| GET | `/api/enhanced/opportunity/{id}/quotations` | 查询商机关联报价列表 | ✅ |
| POST | `/api/enhanced/quotation/{id}/generate-contract` | 报价生成合同 | ✅ |
| PUT | `/api/enhanced/quotation/{id}/accept` | 接受报价（触发合同生成提示） | ✅ |
| POST | `/api/enhanced/contract/{id}/create-delivery` | 合同创建交付 | ✅ |
| GET | `/api/enhanced/contract/{id}/delivery-status` | 查询交付状态 | ✅ |
| POST | `/api/enhanced/delivery/{id}/create-followup` | 交付创建回访 | ✅ |
| GET | `/api/enhanced/delivery/{id}/followups` | 查询交付关联回访 | ✅ |
| GET | `/api/enhanced/contract/{id}/renewal-status` | 查询续费状态 | ✅ |
| POST | `/api/enhanced/contract/{id}/initiate-renewal` | 发起续费流程 | ✅ |
| GET | `/api/enhanced/workflow/transition-history/{module}/{id}` | 查询流转历史 | ✅ |
| GET | `/api/enhanced/workflow/full-chain/{lead_id}` | 查询完整销售链路 | ✅ |

#### 4.2.2 统一响应格式

```python
# 所有增强API统一响应格式
class EnhancedResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None
    transition_id: Optional[int] = None  # 流转记录ID
    next_actions: Optional[List[str]] = None  # 建议的下一步操作
    timestamp: datetime = datetime.now()

# 示例响应
{
    "success": true,
    "message": "线索成功转化为商机",
    "data": {
        "opportunity_id": 12345,
        "opportunity_name": "XX公司ERP采购项目",
        "redirect_url": "/opportunity/detail/12345"
    },
    "transition_id": 67890,
    "next_actions": ["create_quotation", "schedule_followup"],
    "timestamp": "2026-05-09T14:30:00Z"
}
```

#### 4.2.3 服务层设计

```python
# app/services/cross_module_workflow.py

class CrossModuleWorkflowService:
    """跨模块工作流服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def convert_lead_to_opportunity(
        self, 
        lead_id: int, 
        opportunity_data: dict,
        user_id: int
    ) -> dict:
        """
        线索转商机核心服务
        
        Returns:
            {
                "opportunity": Opportunity对象,
                "transition_record": 流转记录,
                "notifications": 需要发送的通知列表
            }
        """
        pass
    
    async def create_quotation_from_opportunity(
        self,
        opportunity_id: int,
        quotation_data: dict,
        user_id: int
    ) -> dict:
        """商机创建报价"""
        pass
    
    async def generate_contract_from_quotation(
        self,
        quotation_id: int,
        contract_data: dict,
        user_id: int
    ) -> dict:
        """报价生成合同"""
        pass
    
    async def create_delivery_from_contract(
        self,
        contract_id: int,
        delivery_data: dict,
        user_id: int
    ) -> dict:
        """合同创建交付"""
        pass
    
    async def get_full_sales_chain(
        self,
        lead_id: int
    ) -> dict:
        """
        获取完整销售链路
        
        Returns:
            {
                "lead": {...},
                "opportunity": {...},
                "quotations": [...],
                "contract": {...},
                "delivery": {...},
                "followups": [...],
                "renewals": [...],
                "chain_status": "complete" | "partial",
                "current_stage": "contract"
            }
        """
        pass
    
    def record_transition(
        self,
        source_module: str,
        source_id: int,
        target_module: str,
        target_id: int,
        transition_type: str,
        user_id: int,
        metadata: dict = None
    ):
        """记录流转历史"""
        transition = WorkflowTransition(
            source_module=source_module,
            source_id=source_id,
            target_module=target_module,
            target_id=target_id,
            transition_type=transition_type,
            triggered_by=user_id,
            metadata=metadata
        )
        self.db.add(transition)
        self.db.commit()
        return transition.id
```

---

### 4.3 前端路由跳转设计

#### 4.3.1 跳转行为选项

```javascript
// 跳转后的行为选项
const jumpBehavior = {
  redirect: '直接跳转到目标模块的新建/详情页',
  dialog: '在当前页面弹出目标模块的创建对话框',
  sidebar: '右侧滑出目标模块的表单面板',
  background: '后台静默创建，完成后通知用户'
}
```

#### 4.3.2 推荐策略矩阵

| 转换场景 | 推荐方式 | 理由 |
|---------|---------|------|
| 线索→商机 | dialog | 轻量快速，字段少 |
| 商机→报价 | redirect | 报价内容多，需要完整表单 |
| 报价→合同 | dialog + notification | 重要节点需确认 |
| 合同→交付 | redirect | 交付是独立大模块 |
| 交付→回访 | sidebar | 回访简单，不需要离开当前页 |
| 合同→续费 | dialog + notification | 重要业务决策点 |
| 任意→日程 | background | 创建简单提醒不需要打断当前工作 |

#### 4.3.3 路由配置扩展

```javascript
// router/index.js 扩展
{
  path: '/opportunity/create-from-lead/:leadId',
  name: 'OpportunityCreateFromLead',
  component: () => import('../views/opportunity/OpportunityForm.vue'),
  props: { mode: 'convert', sourceModule: 'lead' }
},
{
  path: '/quotation/create-from-opportunity/:oppId',
  name: 'QuotationCreateFromOpp',
  component: () => import('../views/quotation/QuotationForm.vue'),
  props: { mode: 'createFromOpp', sourceModule: 'opportunity' }
},
{
  path: '/contract/create-from-quotation/:quoteId',
  name: 'ContractCreateFromQuote',
  component: () => import('../views/contract/ContractForm.vue'),
  props: { mode: 'generate', sourceModule: 'quotation' }
},
{
  path: '/delivery/create-from-contract/:contractId',
  name: 'DeliveryCreateFromContract',
  component: () => import('../views/delivery/DeliveryForm.vue'),
  props: { mode: 'create', sourceModule: 'contract' }
}
```

---

### 4.4 事件驱动架构（可选增强）

```python
# 使用事件总线解耦模块间依赖
from typing import Callable, Dict, List
import asyncio

class WorkflowEventBus:
    """工作流事件总线"""
    
    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
        self._event_history = []
    
    def subscribe(self, event_type: str, handler: Callable):
        """订阅事件"""
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
    
    async def publish(self, event_type: str, data: dict):
        """发布事件"""
        event_record = {
            "type": event_type,
            "data": data,
            "timestamp": datetime.now(),
            "handlers_executed": []
        }
        
        handlers = self._handlers.get(event_type, [])
        for handler in handlers:
            try:
                result = await handler(data)
                event_record["handlers_executed"].append({
                    "handler": handler.__name__,
                    "success": True,
                    "result": result
                })
            except Exception as e:
                event_record["handlers_executed"].append({
                    "handler": handler.__name__,
                    "success": False,
                    "error": str(e)
                })
        
        self._event_history.append(event_record)

# 事件类型定义
EVENT_TYPES = {
    "LEAD_CONVERTED": "线索已转化",
    "QUOTATION_CREATED": "报价已创建",
    "QUOTATION_ACCEPTED": "报价已被接受",
    "CONTRACT_SIGNED": "合同已签署",
    "DELIVERY_CREATED": "交付项目已创建",
    "DELIVERY_COMPLETED": "交付已完成",
    "CONTRACT_EXPIRING_SOON": "合同即将到期",
    "RENEWAL_INITIATED": "续费流程已发起"
}

# 示例：报价接受后的事件链
async def on_quotation_accepted(data):
    """报价被接受时的处理"""
    quotation_id = data["quotation_id"]
    
    # 1. 发送通知给销售
    await notify_sales_team(f"报价{quotation_id}已被客户接受")
    
    # 2. 触发合同草稿生成建议
    await suggest_contract_generation(quotation_id)
    
    # 3. 更新商机阶段
    await update_opportunity_stage(
        quotation_id=data.get("opportunity_id"),
        new_stage="closing"
    )
```

---

## 五、用户体验优化

### 5.1 流转进度指示器

#### 5.1.1 组件设计
在相关记录卡片上显示流转链路：
```vue
<template>
  <div class="flow-chain">
    <div 
      v-for="(node, index) in flowNodes" 
      :key="node.module"
      class="flow-node-wrapper"
    >
      <div 
        class="flow-node" 
        :class="getNodeClass(node)"
        @click="navigateToNode(node)"
      >
        <div class="node-icon">{{ node.icon }}</div>
        <span class="node-label">{{ node.label }}</span>
        <div v-if="node.id" class="node-id">#{{ node.id }}</div>
      </div>
      
      <div 
        v-if="index < flowNodes.length - 1" 
        class="flow-arrow"
        :class="{ pending: !flowNodes[index + 1].id }"
      >
        →
      </div>
    </div>
  </div>
</template>

<script setup>
const flowNodes = ref([
  { module: 'lead', icon: '🎯', label: '线索', id: 1001, status: 'completed' },
  { module: 'opportunity', icon: '💼', label: '商机', id: 2001, status: 'completed' },
  { module: 'quotation', icon: '💰', label: '报价', id: 3001, status: 'current' },
  { module: 'contract', icon: '📄', label: '合同', id: null, status: 'pending' },
  { module: 'delivery', icon: '🚚', label: '交付', id: null, status: 'pending' }
])

function getNodeClass(node) {
  return {
    'active': node.status === 'completed',
    'current': node.status === 'current',
    'pending': node.status === 'pending',
    'clickable': !!node.id
  }
}
</script>

<style scoped>
.flow-chain {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  overflow-x: auto;
}

.flow-node {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px 16px;
  border-radius: 8px;
  background: white;
  border: 2px solid #e4e7ed;
  cursor: default;
  transition: all 0.3s;
  min-width: 80px;
}

.flow-node.active {
  border-color: #67c23a;
  background: #f0f9eb;
}

.flow-node.current {
  border-color: #409eff;
  background: #ecf5ff;
  box-shadow: 0 0 12px rgba(64, 158, 255, 0.3);
  animation: pulse 2s infinite;
}

.flow-node.pending {
  opacity: 0.5;
  border-color: #dcdfe6;
}

.flow-node.clickable {
  cursor: pointer;
}

.flow-node.clickable:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.node-icon {
  font-size: 24px;
  margin-bottom: 4px;
}

.node-label {
  font-size: 13px;
  color: #606266;
  font-weight: 500;
}

.node-id {
  font-size: 11px;
  color: #909399;
  margin-top: 2px;
}

.flow-arrow {
  font-size: 20px;
  color: #409eff;
  font-weight: bold;
}

.flow-arrow.pending {
  color: #dcdfe6;
}

@keyframes pulse {
  0%, 100% { box-shadow: 0 0 12px rgba(64, 158, 255, 0.3); }
  50% { box-shadow: 0 0 20px rgba(64, 158, 255, 0.6); }
}
</style>
```

---

### 5.2 智能建议引擎

#### 5.2.1 基于状态的智能推荐
```javascript
// 基于当前状态智能推荐
function getNextActionSuggestion(record) {
  if (record.module === 'lead' && record.status === 'contacted') {
    return {
      action: 'convert_to_opportunity',
      confidence: 0.85,
      reason: '该线索已联系且质量等级为A，建议尽快转化为商机',
      button: '一键转化',
      urgency: 'high'
    }
  }
  
  if (record.module === 'opportunity' && record.stage === 'negotiation') {
    return {
      action: 'create_quotation',
      confidence: 0.9,
      reason: '商机进入谈判阶段，客户可能需要正式报价',
      button: '创建报价',
      urgency: 'high'
    }
  }
  
  if (record.module === 'quotation' && record.days_since_sent > 7) {
    return {
      action: 'follow_up_quotation',
      confidence: 0.75,
      reason: `报价已发送${record.days_since_sent}天未反馈，建议主动跟进`,
      button: '跟进报价',
      urgency: 'medium'
    }
  }
  
  if (record.module === 'contract' && record.days_until_expiry < 90) {
    return {
      action: 'initiate_renewal',
      confidence: 0.95,
      reason: `合同将在${record.days_until_expiry}天后到期`,
      button: '发起续费',
      urgency: record.days_until_expiry < 30 ? 'critical' : 'high'
    }
  }
  
  return null // 无建议
}
```

#### 5.2.2 智能建议组件
```vue
<template>
  <div v-if="suggestion" class="smart-suggestion" :class="suggestion.urgency">
    <div class="suggestion-icon">
      💡
    </div>
    <div class="suggestion-content">
      <div class="suggestion-title">智能建议</div>
      <div class="suggestion-reason">{{ suggestion.reason }}</div>
      <div class="suggestion-actions">
        <el-button 
          :type="getButtonType(suggestion.urgency)" 
          size="small"
          @click="executeSuggestion(suggestion)"
        >
          {{ suggestion.button }}
        </el-button>
        <el-button size="small" text @click="dismissSuggestion">
          忽略
        </el-button>
      </div>
    </div>
    <div class="confidence-badge">
      置信度: {{ Math.round(suggestion.confidence * 100) }}%
    </div>
  </div>
</template>
```

---

### 5.3 流转历史追溯

#### 5.3.1 时间线组件
每条记录都能查看完整的流转历史：
```vue
<el-timeline>
  <el-timeline-item 
    v-for="item in transitionHistory" 
    :key="item.id"
    :timestamp="formatDate(item.transition_time)" 
    :type="getTimelineType(item.transition_type)" 
    :icon="getTimelineIcon(item.transition_type)"
  >
    <p><strong>{{ getTransitionLabel(item.transition_type) }}</strong></p>
    <p>操作人：{{ item.operator_name }} | {{ item.remarks }}</p>
    <el-link 
      v-if="item.target_id" 
      type="primary" 
      @click="goToTarget(item.target_module, item.target_id)"
    >
      查看{{ getModuleName(item.target_module) }} #{{ item.target_id }}
    </el-link>
  </el-timeline-item>
</el-timeline>

<script setup>
// 示例数据
const transitionHistory = ref([
  {
    id: 1,
    transition_type: 'quotation_accepted',
    transition_time: '2025-05-09 14:30',
    operator_name: '张三',
    remarks: '报价V2审批通过，客户确认接受',
    target_module: 'contract',
    target_id: 4001
  },
  {
    id: 2,
    transition_type: 'quotation_updated',
    transition_time: '2025-05-08 10:15',
    operator_name: '张三',
    remarks: '调整折扣率从5%到8%，原因：客户反馈竞品价格更低',
    target_module: null,
    target_id: null
  },
  {
    id: 3,
    transition_type: 'quotation_rejected',
    transition_time: '2025-05-07 16:45',
    operator_name: '系统',
    remarks: '客户拒绝报价V1，原因：价格超出预算20%',
    target_module: null,
    target_id: null
  },
  {
    id: 4,
    transition_type: 'quotation_created',
    transition_time: '2025-05-06 09:20',
    operator_name: '李四',
    remarks: '从商机创建报价',
    target_module: 'quotation',
    target_id: 3001
  }
])
</script>
```

#### 5.3.2 全链路视图
```vue
<template>
  <div class="full-chain-viewer">
    <el-tabs v-model="activeTab">
      <el-tab-pane label="📊 链路总览" name="overview">
        <ChainOverview :chain-data="fullChainData" />
      </el-tab-pane>
      
      <el-tab-pane label="📜 流转时间线" name="timeline">
        <TransitionTimeline :history="transitionHistory" />
      </el-tab-pane>
      
      <el-tab-pane label="💰 价值追踪" name="value">
        <ValueTracker :chain-data="fullChainData" />
      </el-tab-pane>
      
      <el-tab-pane label="⏱️ 时效分析" name="timing">
        <TimingAnalysis :history="transitionHistory" />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>
```

---

## 六、实施路线图

### Phase 1: 基础流转（第1周）

**目标**: 实现最常用的两个流转场景

#### 任务清单
- [ ] **数据库变更**
  - [ ] 执行迁移脚本，添加所有外键和索引
  - [ ] 创建workflow_transitions表
  - [ ] 测试数据完整性约束

- [ ] **后端开发**
  - [ ] 实现`CrossModuleWorkflowService`服务层
  - [ ] 开发`POST /lead/{id}/convert-to-opportunity`接口
  - [ ] 开发`POST /opportunity/{id}/create-quotation`接口
  - [ ] 实现流转历史记录功能
  - [ ] 编写单元测试

- [ ] **前端开发**
  - [ ] 开发线索转化对话框组件
  - [ ] 开发商机创建报价预填充逻辑
  - [ ] 在线索列表/详情页集成转化按钮
  - [ ] 在商机详情页集成创建报价按钮

- [ ] **测试验收**
  - [ ] 测试线索转商机完整流程
  - [ ] 测试商机转报价完整流程
  - [ ] 验证数据一致性和外键约束
  - [ ] 性能测试（并发场景）

**交付物**:
- 可运行的代码
- API文档
- 测试报告

---

### Phase 2: 合同与交付（第2周）

**目标**: 完成报价→合同→交付的流转闭环

#### 任务清单
- [ ] **后端开发**
  - [ ] 开发`POST /quotation/{id}/generate-contract`接口
  - [ ] 开发`POST /contract/{id}/create-delivery`接口
  - [ ] 开发`POST /delivery/{id}/create-followup`接口
  - [ ] 实现报价状态变更监听
  - [ ] 实现合同状态变更监听

- [ ] **前端开发**
  - [ ] 开发报价接受后的通知提示
  - [ ] 开发合同生成对话框
  - [ ] 开发交付创建页面（含里程碑模板）
  - [ ] 开发交付-回访集成界面
  - [ ] 实现流转进度指示器组件

- [ ] **业务逻辑**
  - [ ] 定义报价接受的业务规则
  - [ ] 定义合同签署后自动触发的动作
  - [ ] 配置不同合同类型的里程碑模板

**交付物**:
- 完整的报价-合同-交付流转功能
- 用户操作手册更新

---

### Phase 3: 续费闭环（第3周）

**目标**: 实现续费预警和续费流程

#### 任务清单
- [ ] **定时任务**
  - [ ] 实现合同到期扫描定时任务（每日执行）
  - [ ] 配置续费预警时间线（90/60/30/14/7天）
  - [ ] 实现多渠道通知（站内信、邮件、微信）

- [ ] **续费流程**
  - [ ] 开发`GET /contract/{id}/renewal-status`接口
  - [ ] 开发`POST /contract/{id}/initiate-renewal`接口
  - [ ] 实现续费→商机/合同的闭环
  - [ ] 开发续费金额自动计算逻辑

- [ ] **前端功能**
  - [ ] 开发续费提醒通知组件
  - [ ] 开发续费发起对话框
  - [ ] 在合同详情页显示续费状态
  - [ ] 在Dashboard显示即将到期的合同列表

**交付物**:
- 续费预警系统
- 续费管理功能

---

### Phase 4: 体验升级（第4周）

**目标**: 提升用户体验和工作效率

#### 任务清单
- [ ] **可视化增强**
  - [ ] 完善流转进度指示器（支持所有模块）
  - [ ] 开发智能建议引擎
  - [ ] 开发流转历史时间线组件
  - [ ] 开发全链路查看器

- [ ] **全局工作台**
  - [ ] 开发销售工作台Dashboard
  - [ ] 显示待处理的流转任务
  - [ ] 显示即将到期的合同/续费提醒
  - [ ] 显示智能建议列表

- [ ] **性能优化**
  - [ ] 优化跨模块查询性能
  - [ ] 添加缓存层（Redis）
  - [ ] 实现预加载和懒加载

- [ ] **移动端适配**
  - [ ] 适配核心流转功能的移动端UI
  - [ ] 确保移动端也能完成基本流转操作

**交付物**:
- 完整的用户体验升级
- 全局工作台
- 移动端适配

---

## 七、预期收益量化

### 7.1 效率提升指标

| 指标 | 当前值 | 目标值 | 提升 |
|------|-------|-------|------|
| 跨模块操作时间 | 2-3分钟/次 | **10-20秒/次** | **⬆️ 90%↓** |
| 数据重复录入率 | 60% | **<5%** | **⬆️ 大幅降低** |
| 流程断点遗漏 | 15%/月 | **<1%/月** | **⬆️ 显著改善** |
| 销售人均日处理线索数 | 15条 | **25条** | **⬆️ 67%↑** |
| 客户响应速度 | 4小时 | **30分钟** | **⬆️ 87%↑** |

### 7.2 业务价值

| 价值维度 | 描述 | 量化预期 |
|---------|------|---------|
| **销售收入** | 更快的转化周期带来更多成交 | 季度营收提升15-20% |
| **客户满意度** | 更专业的服务体验 | NPS提升10分 |
| **团队协作** | 信息透明减少沟通成本 | 内部沟通时间减少40% |
| **数据质量** | 减少人为错误 | 数据准确率提升至99%+ |
| **决策支持** | 全流程数据分析 | 销售预测准确率提升25% |

### 7.3 ROI计算

```
假设条件：
- 销售团队规模：20人
- 人均年薪：15万元
- 年工作时间：250天×8小时=2000小时
- 当前每天跨模块浪费时间：平均90分钟（1.5小时）

成本节约计算：
- 每人每年节省时间：1.5小时 × 250天 = 375小时
- 团队每年节省时间：375 × 20 = 7,500小时
- 节省人力成本：7,500 ÷ 2000 × 15万 = 56.25万元/年

开发投入估算：
- 后端开发：2人×4周 = 8人周
- 前端开发：2人×4周 = 8人周
- 测试验收：1人×2周 = 2人周
- 总计：18人周 ≈ 27万元（按人均1.5万/月）

ROI = (56.25 - 27) / 27 × 100% = 108%

投资回收期：约5.8个月
```

---

## 八、风险与应对

### 8.1 技术风险

| 风险 | 可能性 | 影响 | 应对措施 |
|------|--------|------|---------|
| 数据迁移导致数据不一致 | 中 | 高 | 先在测试环境充分验证，制定回滚方案 |
| 外键约束影响性能 | 低 | 中 | 合理设计索引，避免过度规范化 |
| 并发冲突（同时转化） | 中 | 中 | 使用乐观锁或分布式锁 |
| API兼容性问题 | 中 | 中 | 保持原有API不变，新增enhanced前缀 |

### 8.2 业务风险

| 风险 | 可能性 | 影响 | 应对措施 |
|------|--------|------|---------|
| 用户习惯改变阻力 | 高 | 中 | 分阶段上线，提供培训和帮助文档 |
| 特殊业务场景覆盖不全 | 中 | 中 | 保留手动创建入口作为备选 |
| 权限控制复杂 | 中 | 高 | 复用现有权限体系，细化粒度 |

### 8.3 应急预案

```python
# 功能开关配置
WORKFLOW_FEATURE_FLAGS = {
    "enable_lead_conversion": True,  # 线索转化
    "enable_quotation_creation": True,  # 报价创建
    "enable_contract_generation": True,  # 合同生成
    "enable_delivery_creation": False,  # 交付创建（Phase 2开启）
    "enable_renewal_system": False,  # 续费系统（Phase 3开启）
    "enable_smart_suggestions": False,  # 智能建议（Phase 4开启）
}

# 快速回滚方案
def emergency_rollback(feature_name):
    """紧急关闭某项功能"""
    WORKFLOW_FEATURE_FLAGS[feature_name] = False
    log_emergency_action(f"Emergency rollback: {feature_name} disabled")
    # 发送告警通知管理员
```

---

## 九、附录

### 9.1 术语表

| 术语 | 英文 | 定义 |
|------|------|------|
| 线索 | Lead | 潜在客户的初步信息 |
| 商机 | Opportunity | 有明确购买意向的销售机会 |
| 报价 | Quotation | 向客户提供的价格方案 |
| 合同 | Contract | 具有法律效力的协议文件 |
| 交付 | Delivery | 产品或服务的实施过程 |
| 回访 | Follow Up | 主动联系客户了解情况 |
| 续费 | Renewal | 合同到期后续签新合同 |
| 日程 | Reminder/Schedule | 工作计划和提醒事项 |
| 流转 | Transition | 数据从一个模块转移到另一个模块 |
| 链路 | Chain | 从线索到续费的完整路径 |

### 9.2 参考资源

- [Element Plus 组件库](https://element-plus.org/)
- [Vue 3 文档](https://cn.vuejs.org/)
- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [SQLAlchemy ORM](https://www.sqlalchemy.org/)

### 9.3 变更日志

| 版本 | 日期 | 作者 | 变更内容 |
|------|------|------|---------|
| V1.0 | 2026-05-09 | 架构师 | 初始版本创建 |

---

**文档结束**

*本文档为CRM系统跨模块工作流的完整设计方案，包含现状分析、目标设计、详细实施方案、技术架构、用户体验优化、实施路线图、收益量化和风险管理等全部内容。开发团队可依据此文档进行分阶段实施。*
