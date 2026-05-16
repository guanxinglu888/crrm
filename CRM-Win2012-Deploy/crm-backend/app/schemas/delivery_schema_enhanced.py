"""
交付管理增强Schema
包含33个专业字段，覆盖项目基本信息、时间与进度、需求与范围、里程碑管理、风险管理、成本与资源六大模块
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Literal

from pydantic import BaseModel, Field, model_validator, field_validator, ConfigDict

from app.schemas import CleanModel


# ========== 嵌套模型定义 ==========

class TeamMember(BaseModel):
    """团队成员子项 - 描述项目团队成员信息"""
    id: int = Field(..., description="成员用户ID")
    name: str = Field(..., max_length=50, description="成员姓名")
    role: str = Field(..., max_length=50, description="角色(如:项目经理/开发工程师/测试工程师)")
    workload: Optional[Decimal] = Field(None, decimal_places=2, max_digits=6, description="工作量占比百分比(0-100)")


class DeliverableItem(BaseModel):
    """交付物子项 - 描述每一项交付物的详细信息"""
    name: str = Field(..., max_length=200, description="交付物名称")
    type: str = Field(..., max_length=50, description="交付物类型(如:文档/软件/硬件/服务)")
    quantity: int = Field(default=1, ge=1, description="数量")
    status: str = Field(
        default="pending",
        pattern="^(pending|in_progress|completed|accepted|rejected)$",
        description="状态: pending-待交付/in_progress-进行中/completed-已完成/accepted-已验收/rejected-已拒绝"
    )


class MilestoneItem(BaseModel):
    """里程碑子项 - 描述项目关键里程碑节点"""
    name: str = Field(..., max_length=100, description="里程碑名称")
    planned_date: date = Field(..., description="计划完成日期")
    actual_date: Optional[date] = Field(None, description="实际完成日期")
    status: str = Field(
        default="pending",
        pattern="^(pending|in_progress|completed|delayed|cancelled)$",
        description="状态: pending-待开始/in_progress-进行中/completed-已完成/delayed-延期/cancelled-已取消"
    )
    completion_pct: int = Field(default=0, ge=0, le=100, description="完成百分比(0-100)")


class RiskItem(BaseModel):
    """风险项子项 - 描述识别到的风险详情"""
    id: Optional[int] = Field(None, description="风险ID(可选，系统生成)")
    description: str = Field(..., max_length=500, description="风险描述")
    probability: int = Field(..., ge=1, le=5, description="发生概率等级(1-5)")
    impact: int = Field(..., ge=1, le=5, description="影响程度等级(1-5)")
    mitigation: Optional[str] = Field(None, max_length=500, description="缓解措施")
    status: str = Field(
        default="open",
        pattern="^(open|mitigating|closed|occurred)$",
        description="状态: open-开放/mitigating-缓解中/closed-已关闭/occurred-已发生"
    )


class IssueItem(BaseModel):
    """问题追踪子项 - 描述项目执行过程中的问题"""
    id: Optional[int] = Field(None, description="问题ID(可选，系统生成)")
    title: str = Field(..., max_length=200, description="问题标题")
    description: Optional[str] = Field(None, max_length=1000, description="问题描述")
    severity: str = Field(
        default="medium",
        pattern="^(low|medium|high|critical)$",
        description="严重程度: low-低/medium-中/high-高/critical-严重"
    )
    status: str = Field(
        default="open",
        pattern="^(open|in_progress|resolved|closed)$",
        description="状态: open-开放/in_progress-处理中/resolved-已解决/closed-已关闭"
    )
    assignee_id: Optional[int] = Field(None, description="负责人ID")
    due_date: Optional[date] = Field(None, description="期望解决日期")


# ========== 交付管理增强基础Schema ==========

class DeliveryEnhancedBase(CleanModel):
    """交付管理增强基础字段 - 包含全部33个专业字段"""

    # ---------- A. 项目基本信息(6个) ----------
    project_code: str = Field(
        default="",
        max_length=30,
        description="项目编号，自动生成格式: PJ-YYYYMMDD-NNN"
    )
    project_name: str = Field(
        default="",
        max_length=200,
        description="项目名称"
    )
    delivery_type: Optional[Literal["product", "project", "service", "hybrid"]] = Field(
        default=None,
        description="交付类型: product-产品/project-项目/service-服务/hybrid-混合"
    )
    priority_level: Literal["low", "medium", "high", "urgent"] = Field(
        default="medium",
        description="优先级: low-低/medium-中/high-高/urgent-紧急"
    )
    project_manager_id: Optional[int] = Field(
        default=None,
        description="项目经理ID"
    )
    team_members: Optional[List[TeamMember]] = Field(
        default=None,
        description="团队成员列表，每项包含id/name/role/workload"
    )

    # ---------- B. 时间与进度(7个) ----------
    planned_start_date: Optional[date] = Field(
        default=None,
        description="计划开始日期"
    )
    planned_end_date: Optional[date] = Field(
        default=None,
        description="计划结束日期"
    )
    actual_start_date: Optional[date] = Field(
        default=None,
        description="实际开始日期"
    )
    actual_end_date: Optional[date] = Field(
        default=None,
        description="实际结束日期"
    )
    planned_duration_days: int = Field(
        default=0,
        ge=0,
        description="计划工期天数(自动计算)"
    )
    actual_duration_days: int = Field(
        default=0,
        ge=0,
        description="实际工期天数"
    )
    progress_percent: int = Field(
        default=0,
        ge=0,
        le=100,
        description="整体进度百分比(0-100)"
    )

    # ---------- C. 需求与范围(5个) ----------
    requirement_summary: Optional[str] = Field(
        default=None,
        description="需求摘要"
    )
    deliverables_list: Optional[List[DeliverableItem]] = Field(
        default=None,
        description="交付物列表，每项包含name/type/quantity/status"
    )
    acceptance_criteria: Optional[str] = Field(
        default=None,
        description="验收标准(SLA)"
    )
    scope_change_log: Optional[List[Dict]] = Field(
        default=None,
        description="范围变更记录列表"
    )
    out_of_scope_items: Optional[str] = Field(
        default=None,
        description="不在范围内的事项说明"
    )

    # ---------- D. 里程碑管理(5个) ----------
    milestones: Optional[List[MilestoneItem]] = Field(
        default=None,
        description="里程碑列表，每项包含name/planned_date/actual_date/status/completion_pct"
    )
    current_phase: Optional[str] = Field(
        default=None,
        max_length=30,
        description="当前阶段名称"
    )
    phase_gate_approvals: Optional[List[Dict]] = Field(
        default=None,
        description="阶段门审批记录列表"
    )
    milestone_completion_rate: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=5,
        description="里程碑完成率百分比(0-100)"
    )
    critical_path_items: Optional[List[str]] = Field(
        default=None,
        description="关键路径任务列表"
    )

    # ---------- E. 风险管理(5个) ----------
    risk_assessment_score: int = Field(
        default=0,
        ge=0,
        le=100,
        description="风险评估总分(0-100)，由风险概率x影响程度加权计算"
    )
    risk_level: Optional[Literal["low", "medium", "high", "critical"]] = Field(
        default=None,
        description="风险等级: low-低/medium-中/high-高/critical-严重(与risk_assessment_score联动)"
    )
    identified_risks: Optional[List[RiskItem]] = Field(
        default=None,
        description="已识别风险列表，每项包含id/description/probability/impact/mitigation/status"
    )
    issue_tracker: Optional[List[IssueItem]] = Field(
        default=None,
        description="问题追踪列表"
    )
    contingency_plan: Optional[str] = Field(
        default=None,
        description="应急预案"
    )

    # ---------- F. 成本与资源(5个) ----------
    budget_total: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=14,
        description="项目总预算"
    )
    cost_actual: Decimal = Field(
        default=Decimal("0"),
        decimal_places=2,
        max_digits=14,
        description="实际成本"
    )
    cost_variance: Decimal = Field(
        default=Decimal("0"),
        decimal_places=2,
        max_digits=12,
        description="成本偏差(自动计算: cost_actual - budget_total)"
    )
    resource_utilization_rate: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=5,
        description="资源利用率百分比(0-100)"
    )
    external_vendor_info: Optional[Dict] = Field(
        default=None,
        description="外部供应商信息字典"
    )


# ========== 创建Schema ==========

class DeliveryCreate(DeliveryEnhancedBase):
    """创建交付时使用的Schema - 继承全部33个增强字段"""

    @field_validator("progress_percent")
    @classmethod
    def check_progress_range(cls, v: int) -> int:
        """验证进度百分比在0-100范围内"""
        if v < 0 or v > 100:
            raise ValueError(f"progress_percent必须在0-100之间，当前值: {v}")
        return v

    @model_validator(mode='after')
    def compute_derived_fields(self):
        """模型验证器 - 自动计算衍生字段"""

        if self.planned_start_date and self.planned_end_date:
            delta = (self.planned_end_date - self.planned_start_date).days
            self.planned_duration_days = max(delta, 0)

        if self.actual_start_date and self.actual_end_date:
            delta = (self.actual_end_date - self.actual_start_date).days
            self.actual_duration_days = max(delta, 0)

        if self.budget_total is not None:
            variance = self.cost_actual - self.budget_total
            self.cost_variance = variance.quantize(Decimal("0.01"))

        if self.risk_assessment_score is not None and self.risk_level is None:
            score = self.risk_assessment_score
            if score >= 75:
                self.risk_level = "critical"
            elif score >= 50:
                self.risk_level = "high"
            elif score >= 25:
                self.risk_level = "medium"
            else:
                self.risk_level = "low"

        if self.milestones and len(self.milestones) > 0:
            total = len(self.milestones)
            completed = sum(1 for m in self.milestones if m.status == "completed")
            rate = Decimal(str(round((completed / total) * 100, 2)))
            self.milestone_completion_rate = rate

        return self


# ========== 更新Schema ==========

class DeliveryUpdate(CleanModel):
    """更新交付时使用的Schema - 所有字段可选"""

    # A. 项目基本信息(6个)
    project_code: Optional[str] = Field(default=None, max_length=30)
    project_name: Optional[str] = Field(default=None, max_length=200)
    delivery_type: Optional[Literal["product", "project", "service", "hybrid"]] = None
    priority_level: Optional[Literal["low", "medium", "high", "urgent"]] = None
    project_manager_id: Optional[int] = None
    team_members: Optional[List[TeamMember]] = None

    # B. 时间与进度(7个)
    planned_start_date: Optional[date] = None
    planned_end_date: Optional[date] = None
    actual_start_date: Optional[date] = None
    actual_end_date: Optional[date] = None
    planned_duration_days: Optional[int] = Field(default=None, ge=0)
    actual_duration_days: Optional[int] = Field(default=None, ge=0)
    progress_percent: Optional[int] = Field(default=None, ge=0, le=100)

    # C. 需求与范围(5个)
    requirement_summary: Optional[str] = None
    deliverables_list: Optional[List[DeliverableItem]] = None
    acceptance_criteria: Optional[str] = None
    scope_change_log: Optional[List[Dict]] = None
    out_of_scope_items: Optional[str] = None

    # D. 里程碑管理(5个)
    milestones: Optional[List[MilestoneItem]] = None
    current_phase: Optional[str] = Field(default=None, max_length=30)
    phase_gate_approvals: Optional[List[Dict]] = None
    milestone_completion_rate: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=5)
    critical_path_items: Optional[List[str]] = None

    # E. 风险管理(5个)
    risk_assessment_score: Optional[int] = Field(default=None, ge=0, le=100)
    risk_level: Optional[Literal["low", "medium", "high", "critical"]] = None
    identified_risks: Optional[List[RiskItem]] = None
    issue_tracker: Optional[List[IssueItem]] = None
    contingency_plan: Optional[str] = None

    # F. 成本与资源(5个)
    budget_total: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    cost_actual: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    cost_variance: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    resource_utilization_rate: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=5)
    external_vendor_info: Optional[Dict] = None

    @field_validator("progress_percent")
    @classmethod
    def check_progress_range(cls, v: Optional[int]) -> Optional[int]:
        """验证进度百分比在0-100范围内"""
        if v is not None and (v < 0 or v > 100):
            raise ValueError(f"progress_percent必须在0-100之间，当前值: {v}")
        return v

    @model_validator(mode='after')
    def recompute_on_update(self):
        """更新时重新计算衍生字段"""
        if self.planned_start_date is not None and self.planned_end_date is not None:
            delta = (self.planned_end_date - self.planned_start_date).days
            self.planned_duration_days = max(delta, 0)

        if self.actual_start_date is not None and self.actual_end_date is not None:
            delta = (self.actual_end_date - self.actual_start_date).days
            self.actual_duration_days = max(delta, 0)

        if self.budget_total is not None and self.cost_actual is not None:
            variance = self.cost_actual - self.budget_total
            self.cost_variance = variance.quantize(Decimal("0.01"))

        if self.risk_assessment_score is not None:
            score = self.risk_assessment_score
            if score >= 75:
                self.risk_level = "critical"
            elif score >= 50:
                self.risk_level = "high"
            elif score >= 25:
                self.risk_level = "medium"
            else:
                self.risk_level = "low"

        if self.milestones is not None and len(self.milestones) > 0:
            total = len(self.milestones)
            completed = sum(1 for m in self.milestones if m.status == "completed")
            rate = Decimal(str(round((completed / total) * 100, 2)))
            self.milestone_completion_rate = rate

        return self


# ========== 响应Schema ==========

class DeliveryResponse(DeliveryEnhancedBase):
    """交付响应Schema - 包含系统生成字段和全部业务字段"""
    id: int = Field(description="交付主键ID")
    delivery_no: Optional[str] = Field(default=None, description="交付编号")
    contract_id: int = Field(description="关联合同ID")
    customer_id: Optional[int] = Field(default=None, description="关联客户ID")
    status: Optional[int] = Field(default=None, description="交付状态 0-草稿 1-进行中 2-已完成 3-已验收 4-已终止")
    delivery_date: Optional[date] = Field(default=None, description="交付日期")
    accept_date: Optional[date] = Field(default=None, description="验收日期")
    accept_status: Optional[int] = Field(default=None, description="验收状态 0-未验收 1-已通过 2-已拒绝")
    remark: Optional[str] = Field(default=None, description="备注")
    create_time: Optional[datetime] = Field(default=None, description="创建时间")
    update_time: Optional[datetime] = Field(default=None, description="更新时间")

    model_config = ConfigDict(from_attributes=True, extra='ignore')


# ========== 示例数据 ==========

def example_delivery_create() -> dict:
    """示例：创建一份完整的项目交付记录"""
    return {
        "project_code": "PJ-20260509-001",
        "project_name": "企业CRM系统定制开发项目",
        "delivery_type": "project",
        "priority_level": "high",
        "project_manager_id": 3,
        "team_members": [
            {"id": 3, "name": "张三", "role": "项目经理", "workload": "30.00"},
            {"id": 5, "name": "李四", "role": "技术架构师", "workload": "25.00"},
            {"id": 8, "name": "王五", "role": "开发工程师", "workload": "35.00"},
            {"id": 10, "name": "赵六", "role": "测试工程师", "workload": "10.00"}
        ],
        "planned_start_date": "2026-06-01",
        "planned_end_date": "2026-11-30",
        "actual_start_date": "2026-06-05",
        "requirement_summary": "基于现有业务流程，定制开发客户关系管理系统，包含客户管理、商机跟踪、合同管理、交付管理等核心模块。",
        "deliverables_list": [
            {"name": "需求规格说明书", "type": "文档", "quantity": 1, "status": "completed"},
            {"name": "系统设计文档", "type": "文档", "quantity": 1, "status": "completed"},
            {"name": "CRM系统源代码", "type": "软件", "quantity": 1, "status": "in_progress"},
            {"name": "数据库脚本", "type": "软件", "quantity": 1, "status": "in_progress"},
            {"name": "部署手册", "type": "文档", "quantity": 1, "status": "pending"},
            {"name": "用户操作手册", "type": "文档", "quantity": 1, "status": "pending"}
        ],
        "acceptance_criteria": "1.所有功能模块通过UAT测试\n2.系统性能满足响应时间<2秒\n3.数据迁移准确率>99.9%\n4.提供完整的技术文档和培训",
        "scope_change_log": [
            {"version": "V1.1", "date": "2026-07-15", "description": "新增移动端适配功能", "approved_by": "张三"},
            {"version": "V1.2", "date": "2026-08-20", "description": "增加数据报表导出功能", "approved_by": "李四"}
        ],
        "out_of_scope_items": "第三方系统集成、历史数据清洗、硬件采购",
        "milestones": [
            {"name": "需求确认", "planned_date": "2026-06-30", "actual_date": "2026-06-28", "status": "completed", "completion_pct": 100},
            {"name": "设计评审", "planned_date": "2026-07-31", "actual_date": "2026-08-02", "status": "completed", "completion_pct": 100},
            {"name": "开发完成", "planned_date": "2026-10-15", "status": "in_progress", "completion_pct": 65},
            {"name": "UAT测试", "planned_date": "2026-11-15", "status": "pending", "completion_pct": 0},
            {"name": "正式上线", "planned_date": "2026-11-30", "status": "pending", "completion_pct": 0}
        ],
        "current_phase": "开发阶段",
        "phase_gate_approvals": [
            {"gate": "需求评审门", "date": "2026-06-28", "approver": "张三", "result": "通过", "remark": "需求明确，可进入设计阶段"},
            {"gate": "设计评审门", "date": "2026-08-02", "approver": "李四", "result": "通过", "remark": "架构合理，技术方案可行"}
        ],
        "risk_assessment_score": 45,
        "identified_risks": [
            {"id": 1, "description": "客户需求变更频繁可能导致延期", "probability": 4, "impact": 3, "mitigation": "建立变更控制流程，每周需求冻结", "status": "mitigating"},
            {"id": 2, "description": "关键技术难点可能影响开发进度", "probability": 2, "impact": 4, "mitigation": "提前进行技术预研，准备备选方案", "status": "open"},
            {"id": 3, "description": "第三方API接口不稳定", "probability": 3, "impact": 2, "mitigation": "实现接口降级机制和缓存策略", "status": "open"}
        ],
        "issue_tracker": [
            {"id": 1, "title": "数据库性能优化问题", "description": "大数据量查询响应慢", "severity": "high", "status": "in_progress", "assignee_id": 8, "due_date": "2026-09-30"},
            {"id": 2, "title": "前端兼容性问题", "description": "IE浏览器显示异常", "severity": "low", "status": "open", "assignee_id": 10, "due_date": "2026-10-15"}
        ],
        "contingency_plan": "若项目延期超过2周，启动应急方案：1.增加开发人力 2.削减非核心功能 3.与客户协商调整验收标准",
        "budget_total": "500000.00",
        "cost_actual": "225000.00",
        "resource_utilization_rate": "85.00",
        "external_vendor_info": {
            "vendor_name": "云服务商A",
            "service_type": "云计算资源",
            "contract_amount": "80000.00",
            "contact_person": "陈经理",
            "phone": "13900139000"
        },
        "progress_percent": 45
    }


def example_delivery_response() -> dict:
    """示例：经过model_validator自动计算后的响应数据"""
    return {
        "id": 1,
        "delivery_no": "DEL-20260509-001",
        "contract_id": 55,
        "customer_id": 101,
        "status": 1,
        "delivery_date": None,
        "accept_date": None,
        "accept_status": 0,
        "remark": "企业级CRM系统定制开发项目",
        "project_code": "PJ-20260509-001",
        "project_name": "企业CRM系统定制开发项目",
        "delivery_type": "project",
        "priority_level": "high",
        "project_manager_id": 3,
        "team_members": [
            {"id": 3, "name": "张三", "role": "项目经理", "workload": "30.00"},
            {"id": 5, "name": "李四", "role": "技术架构师", "workload": "25.00"},
            {"id": 8, "name": "王五", "role": "开发工程师", "workload": "35.00"},
            {"id": 10, "name": "赵六", "role": "测试工程师", "workload": "10.00"}
        ],
        "planned_start_date": "2026-06-01",
        "planned_end_date": "2026-11-30",
        "actual_start_date": "2026-06-05",
        "actual_end_date": None,
        "planned_duration_days": 182,
        "actual_duration_days": 0,
        "progress_percent": 45,
        "requirement_summary": "基于现有业务流程，定制开发客户关系管理系统，包含客户管理、商机跟踪、合同管理、交付管理等核心模块。",
        "deliverables_list": [
            {"name": "需求规格说明书", "type": "文档", "quantity": 1, "status": "completed"},
            {"name": "系统设计文档", "type": "文档", "quantity": 1, "status": "completed"},
            {"name": "CRM系统源代码", "type": "软件", "quantity": 1, "status": "in_progress"},
            {"name": "数据库脚本", "type": "软件", "quantity": 1, "status": "in_progress"},
            {"name": "部署手册", "type": "文档", "quantity": 1, "status": "pending"},
            {"name": "用户操作手册", "type": "文档", "quantity": 1, "status": "pending"}
        ],
        "acceptance_criteria": "1.所有功能模块通过UAT测试\n2.系统性能满足响应时间<2秒\n3.数据迁移准确率>99.9%\n4.提供完整的技术文档和培训",
        "scope_change_log": [
            {"version": "V1.1", "date": "2026-07-15", "description": "新增移动端适配功能", "approved_by": "张三"},
            {"version": "V1.2", "date": "2026-08-20", "description": "增加数据报表导出功能", "approved_by": "李四"}
        ],
        "out_of_scope_items": "第三方系统集成、历史数据清洗、硬件采购",
        "milestones": [
            {"name": "需求确认", "planned_date": "2026-06-30", "actual_date": "2026-06-28", "status": "completed", "completion_pct": 100},
            {"name": "设计评审", "planned_date": "2026-07-31", "actual_date": "2026-08-02", "status": "completed", "completion_pct": 100},
            {"name": "开发完成", "planned_date": "2026-10-15", "status": "in_progress", "completion_pct": 65},
            {"name": "UAT测试", "planned_date": "2026-11-15", "status": "pending", "completion_pct": 0},
            {"name": "正式上线", "planned_date": "2026-11-30", "status": "pending", "completion_pct": 0}
        ],
        "current_phase": "开发阶段",
        "phase_gate_approvals": [
            {"gate": "需求评审门", "date": "2026-06-28", "approver": "张三", "result": "通过", "remark": "需求明确，可进入设计阶段"},
            {"gate": "设计评审门", "date": "2026-08-02", "approver": "李四", "result": "通过", "remark": "架构合理，技术方案可行"}
        ],
        "milestone_completion_rate": "40.00",
        "critical_path_items": ["核心模块开发", "数据库设计与优化", "接口联调测试"],
        "risk_assessment_score": 45,
        "risk_level": "medium",
        "identified_risks": [
            {"id": 1, "description": "客户需求变更频繁可能导致延期", "probability": 4, "impact": 3, "mitigation": "建立变更控制流程，每周需求冻结", "status": "mitigating"},
            {"id": 2, "description": "关键技术难点可能影响开发进度", "probability": 2, "impact": 4, "mitigation": "提前进行技术预研，准备备选方案", "status": "open"},
            {"id": 3, "description": "第三方API接口不稳定", "probability": 3, "impact": 2, "mitigation": "实现接口降级机制和缓存策略", "status": "open"}
        ],
        "issue_tracker": [
            {"id": 1, "title": "数据库性能优化问题", "description": "大数据量查询响应慢", "severity": "high", "status": "in_progress", "assignee_id": 8, "due_date": "2026-09-30"},
            {"id": 2, "title": "前端兼容性问题", "description": "IE浏览器显示异常", "severity": "low", "status": "open", "assignee_id": 10, "due_date": "2026-10-15"}
        ],
        "contingency_plan": "若项目延期超过2周，启动应急方案：1.增加开发人力 2.削减非核心功能 3.与客户协商调整验收标准",
        "budget_total": "500000.00",
        "cost_actual": "225000.00",
        "cost_variance": "-275000.00",
        "resource_utilization_rate": "85.00",
        "external_vendor_info": {
            "vendor_name": "云服务商A",
            "service_type": "云计算资源",
            "contract_amount": "80000.00",
            "contact_person": "陈经理",
            "phone": "13900139000"
        },
        "create_time": "2026-05-09T10:30:00",
        "update_time": "2026-05-09T14:20:00"
    }


if __name__ == "__main__":
    from json import dumps

    print("=" * 60)
    print("交付管理增强Schema - 字段统计")
    print("=" * 60)
    print(f"  A. 项目基本信息:   6个字段")
    print(f"  B. 时间与进度:     7个字段")
    print(f"  C. 需求与范围:     5个字段")
    print(f"  D. 里程碑管理:     5个字段")
    print(f"  E. 风险管理:       5个字段")
    print(f"  F. 成本与资源:     5个字段")
    print(f"  {'─' * 40}")
    print(f"  总计:             33个业务字段")
    print()

    print("=" * 60)
    print("嵌套模型统计:")
    print("=" * 60)
    print(f"  TeamMember:      团队成员(id/name/role/workload)")
    print(f"  DeliverableItem:  交付物(name/type/quantity/status)")
    print(f"  MilestoneItem:   里程碑(name/planned_date/actual_date/status/completion_pct)")
    print(f"  RiskItem:         风险项(id/description/probability/impact/mitigation/status)")
    print(f"  IssueItem:        问题追踪(id/title/description/severity/status/assignee_id/due_date)")
    print()

    print("=" * 60)
    print("示例1: DeliveryCreate 输入数据")
    print("=" * 60)
    create_data = example_delivery_create()
    print(dumps(create_data, indent=2, ensure_ascii=False))

    print("\n" + "=" * 60)
    print("示例2: model_validator 自动计算衍生字段演示")
    print("=" * 60)
    instance = DeliveryCreate(**create_data)
    result = instance.model_dump(mode='json')
    print(dumps(result, indent=2, ensure_ascii=False))

    print("\n" + "-" * 40)
    print("自动计算结果验证:")
    print(f"  计划工期(planned_duration_days):       {result['planned_duration_days']}天")
    print(f"  成本偏差(cost_variance):               {result['cost_variance']}")
    print(f"  风险等级(risk_level - 联动):           {result['risk_level']}")
    print(f"  里程碑完成率(milestone_completion_rate): {result['milestone_completion_rate']}%")

    print("\n" + "=" * 60)
    print("示例3: DeliveryResponse 完整输出")
    print("=" * 60)
    response_data = example_delivery_response()
    print(dumps(response_data, indent=2, ensure_ascii=False))
