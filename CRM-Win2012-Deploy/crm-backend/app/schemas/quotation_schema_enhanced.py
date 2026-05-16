"""
报价管理增强Schema
包含34个专业字段，覆盖基本信息、客户背景、报价明细、成本利润、审批流程、版本控制六大模块
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Literal

from pydantic import BaseModel, Field, model_validator, ConfigDict

from app.schemas import CleanModel


# ========== 税务明细子项Schema ==========

class TaxDetailItem(BaseModel):
    """税务明细单项 - 描述各项税费的具体信息"""
    tax_name: str = Field(..., max_length=50, description="税种名称")
    tax_rate: Decimal = Field(..., decimal_places=2, max_digits=5, description="税率百分比")
    taxable_amount: Decimal = Field(..., decimal_places=2, max_digits=14, description="计税金额")
    tax_amount: Decimal = Field(..., decimal_places=2, max_digits=12, description="税额")
    is_exempt: bool = Field(default=False, description="是否免税")


# ========== 成本分解子项Schema ==========

class CostBreakdownItem(BaseModel):
    """成本分解单项 - 描述各项成本的详细信息"""
    cost_category: str = Field(..., max_length=50, description="成本类别")
    cost_item: str = Field(..., max_length=100, description="成本项目名称")
    cost_amount: Decimal = Field(..., decimal_places=2, max_digits=12, description="成本金额")
    cost_type: Literal["direct", "indirect", "overhead"] = Field(..., description="成本类型: direct-直接成本/indirect-间接成本/overhead-管理费用")
    supplier: Optional[str] = Field(default=None, max_length=100, description="供应商/来源")
    notes: Optional[str] = Field(default=None, max_length=500, description="备注说明")


# ========== 审批历史子项Schema ==========

class ApprovalHistoryItem(BaseModel):
    """审批历史单项 - 记录每一次审批操作"""
    approver_id: int = Field(..., description="审批人ID")
    approver_name: Optional[str] = Field(default=None, max_length=50, description="审批人姓名")
    action: Literal["submitted", "approved", "rejected", "returned", "forwarded"] = Field(
        ..., description="操作类型: submitted-提交/approved-通过/rejected-拒绝/returned-退回/forwarded-转审"
    )
    comment: Optional[str] = Field(default=None, max_length=500, description="审批意见")
    approved_at: datetime = Field(..., description="审批时间")
    next_approver_id: Optional[int] = Field(default=None, description="下一级审批人ID")


# ========== 报价增强基础Schema ==========

class QuotationEnhancedBase(CleanModel):
    """报价增强基础字段 - 包含全部34个专业字段"""

    # ---------- A. 基本信息(6个) ----------
    quotation_code: str = Field(
        default="",
        max_length=50,
        description="报价编号，自动生成格式: QT-YYYYMMDD-NNN"
    )
    quotation_version: str = Field(
        default="V1",
        max_length=20,
        description="报价版本号"
    )
    parent_quotation_id: Optional[int] = Field(
        default=None,
        description="父报价ID（用于版本追溯）"
    )
    quotation_status: Optional[Literal["draft", "reviewing", "sent", "viewed", "negotiating",
                                      "accepted", "rejected", "expired", "cancelled"]] = Field(
        default=None,
        description="报价状态: draft-草稿/reviewing-审核中/sent-已发送/viewed-已查看/negotiating-谈判中/accepted-已接受/rejected-已拒绝/expired-已过期/cancelled-已取消"
    )
    valid_until: Optional[date] = Field(
        default=None,
        description="报价有效期至"
    )
    sent_at: Optional[datetime] = Field(
        default=None,
        description="发送给客户的时间"
    )

    # ---------- B. 客户背景(5个) ----------
    opportunity_id: Optional[int] = Field(
        default=None,
        description="关联商机ID"
    )
    project_background: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="项目背景介绍"
    )
    customer_specific_requirements: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="客户特殊需求说明"
    )
    existing_budget_approval: Optional[bool] = Field(
        default=None,
        description="客户是否已有预算批准"
    )
    procurement_process: Optional[str] = Field(
        default=None,
        max_length=50,
        description="采购流程类型（如：公开招标/邀请招标/竞争性谈判/单一来源/直接采购）"
    )

    # ---------- C. 报价明细(8个) ----------
    subtotal_products: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=14,
        description="产品小计金额"
    )
    subtotal_services: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=14,
        description="服务小计金额"
    )
    discount_type: Optional[Literal["percent", "fixed", "tiered"]] = Field(
        default=None,
        description="折扣方式: percent-按比例/fixed-固定金额/tiered-阶梯折扣"
    )
    discount_value: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=12,
        description="折扣值（根据discount_type可能是百分比或固定金额）"
    )
    discount_amount: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=12,
        description="实际折扣金额（可由subtotal × discount_value自动计算）"
    )
    tax_exempt: bool = Field(
        default=False,
        description="是否免税"
    )
    tax_details: Optional[List[TaxDetailItem]] = Field(
        default=None,
        description="税务明细列表"
    )
    grand_total: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=14,
        description="报价总金额（可由subtotal - discount_amount + tax自动计算）"
    )

    # ---------- D. 成本利润(6个) ----------
    total_cost: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=14,
        description="总成本"
    )
    cost_breakdown: Optional[Dict] = Field(
        default=None,
        description="成本分解详情（包含各分类成本明细）"
    )
    gross_profit: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=14,
        description="毛利润（可由grand_total - total_cost自动计算）"
    )
    gross_margin_percent: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=5,
        description="毛利率百分比（可由gross_profit / grand_total × 100自动计算）"
    )
    target_margin_percent: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=5,
        ge=Decimal("0"),
        le=Decimal("100"),
        description="目标毛利率百分比"
    )
    margin_warning: bool = Field(
        default=False,
        description="是否触发毛利预警（当gross_margin_percent < target_margin_percent时为True）"
    )

    # ---------- E. 审批流程(5个) ----------
    approval_workflow_id: Optional[int] = Field(
        default=None,
        description="关联审批流程ID"
    )
    current_approver_id: Optional[int] = Field(
        default=None,
        description="当前待审批人ID"
    )
    approval_history: Optional[List[ApprovalHistoryItem]] = Field(
        default=None,
        description="审批历史记录列表"
    )
    approval_deadline: Optional[datetime] = Field(
        default=None,
        description="审批截止时间"
    )
    special_approval_required: bool = Field(
        default=False,
        description="是否需要特殊审批（如超低价/超长账期等）"
    )

    # ---------- F. 版本控制(4个) ----------
    version_changes_summary: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="版本变更摘要说明"
    )
    change_request_by: Optional[str] = Field(
        default=None,
        max_length=50,
        description="变更请求发起人"
    )
    change_reason: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="变更原因详细说明"
    )
    version_pdf_url: Optional[str] = Field(
        default=None,
        max_length=500,
        description="版本PDF文件URL"
    )


# ========== 创建Schema ==========

class QuotationCreate(QuotationEnhancedBase):
    """创建报价时使用的Schema - 继承全部34个增强字段"""

    @model_validator(mode='after')
    def compute_derived_fields(self):
        """模型验证器 - 自动计算衍生字段：折扣额、税费、总价、利润等"""
        subtotal = self.subtotal_products + self.subtotal_services

        if self.discount_type and self.discount_value is not None:
            value = Decimal(str(self.discount_value))
            if self.discount_type == "percent":
                self.discount_amount = (subtotal * value / Decimal("100")).quantize(Decimal("0.01"))
            elif self.discount_type == "fixed":
                self.discount_amount = value.quantize(Decimal("0.01"))
            elif self.discount_type == "tiered":
                self.discount_amount = value.quantize(Decimal("0.01"))

        after_discount = subtotal - self.discount_amount

        if not self.tax_exempt:
            if self.tax_details:
                total_tax = Decimal("0.00")
                for item in self.tax_details:
                    total_tax += item.tax_amount
                taxed_total = (after_discount + total_tax).quantize(Decimal("0.01"))
                self.grand_total = taxed_total
            else:
                self.grand_total = after_discount.quantize(Decimal("0.01"))
        else:
            self.grand_total = after_discount.quantize(Decimal("0.01"))

        if self.total_cost > 0:
            self.gross_profit = (self.grand_total - self.total_cost).quantize(Decimal("0.01"))
            if self.grand_total > 0:
                margin = (self.gross_profit / self.grand_total * Decimal("100")).quantize(Decimal("0.01"))
                self.gross_margin_percent = margin

        if self.target_margin_percent is not None and self.gross_margin_percent < self.target_margin_percent:
            self.margin_warning = True
        else:
            self.margin_warning = False

        return self


# ========== 更新Schema ==========

class QuotationUpdate(CleanModel):
    """更新报价时使用的Schema - 所有字段可选"""

    # A. 基本信息(6个)
    quotation_code: Optional[str] = Field(default=None, max_length=50)
    quotation_version: Optional[str] = Field(default=None, max_length=20)
    parent_quotation_id: Optional[int] = None
    quotation_status: Optional[Literal["draft", "reviewing", "sent", "viewed", "negotiating",
                                      "accepted", "rejected", "expired", "cancelled"]] = None
    valid_until: Optional[date] = None
    sent_at: Optional[datetime] = None

    # B. 客户背景(5个)
    opportunity_id: Optional[int] = None
    project_background: Optional[str] = Field(default=None, max_length=2000)
    customer_specific_requirements: Optional[str] = Field(default=None, max_length=2000)
    existing_budget_approval: Optional[bool] = None
    procurement_process: Optional[str] = Field(default=None, max_length=50)

    # C. 报价明细(8个)
    subtotal_products: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    subtotal_services: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    discount_type: Optional[Literal["percent", "fixed", "tiered"]] = None
    discount_value: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    discount_amount: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    tax_exempt: Optional[bool] = None
    tax_details: Optional[List[TaxDetailItem]] = None
    grand_total: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)

    # D. 成本利润(6个)
    total_cost: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    cost_breakdown: Optional[Dict] = None
    gross_profit: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    gross_margin_percent: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=5)
    target_margin_percent: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=5, ge=Decimal("0"), le=Decimal("100"))
    margin_warning: Optional[bool] = None

    # E. 审批流程(5个)
    approval_workflow_id: Optional[int] = None
    current_approver_id: Optional[int] = None
    approval_history: Optional[List[ApprovalHistoryItem]] = None
    approval_deadline: Optional[datetime] = None
    special_approval_required: Optional[bool] = None

    # F. 版本控制(4个)
    version_changes_summary: Optional[str] = Field(default=None, max_length=2000)
    change_request_by: Optional[str] = Field(default=None, max_length=50)
    change_reason: Optional[str] = Field(default=None, max_length=2000)
    version_pdf_url: Optional[str] = Field(default=None, max_length=500)

    @model_validator(mode='after')
    def recompute_on_update(self):
        """更新时重新计算衍生字段"""
        products = self.subtotal_products if self.subtotal_products is not None else Decimal("0.00")
        services = self.subtotal_services if self.subtotal_services is not None else Decimal("0.00")
        subtotal = products + services

        if self.discount_type is not None and self.discount_value is not None:
            value = Decimal(str(self.discount_value))
            if self.discount_type == "percent":
                self.discount_amount = (subtotal * value / Decimal("100")).quantize(Decimal("0.01"))
            elif self.discount_type == "fixed":
                self.discount_amount = value.quantize(Decimal("0.01"))
            elif self.discount_type == "tiered":
                self.discount_amount = value.quantize(Decimal("0.01"))

        current_discount = self.discount_amount if self.discount_amount is not None else Decimal("0.00")
        after_discount = subtotal - current_discount

        current_tax_exempt = self.tax_exempt if self.tax_exempt is not None else False
        if not current_tax_exempt:
            if self.tax_details is not None:
                total_tax = Decimal("0.00")
                for item in self.tax_details:
                    total_tax += item.tax_amount
                self.grand_total = (after_discount + total_tax).quantize(Decimal("0.01"))
            elif self.grand_total is None or (self.subtotal_products is not None or self.subtotal_services is not None):
                self.grand_total = after_discount.quantize(Decimal("0.01"))
        elif self.grand_total is None or (self.subtotal_products is not None or self.subtotal_services is not None):
            self.grand_total = after_discount.quantize(Decimal("0.01"))

        if self.total_cost is not None and self.grand_total is not None:
            self.gross_profit = (self.grand_total - self.total_cost).quantize(Decimal("0.01"))
            if self.grand_total > 0:
                margin = (self.gross_profit / self.grand_total * Decimal("100")).quantize(Decimal("0.01"))
                self.gross_margin_percent = margin

        if self.target_margin_percent is not None and self.gross_margin_percent is not None:
            if self.gross_margin_percent < self.target_margin_percent:
                self.margin_warning = True
            else:
                self.margin_warning = False

        return self


# ========== 响应Schema ==========

class QuotationResponse(QuotationEnhancedBase):
    """报价响应Schema - 包含系统生成字段和全部业务字段"""
    id: int = Field(description="报价主键ID")
    customer_id: int = Field(description="关联客户ID")
    opportunity_id_response: Optional[int] = Field(default=None, alias='opportunity_id', description="关联商机ID")
    owner_id: Optional[int] = Field(default=None, description="负责人ID")
    status: Optional[int] = Field(default=None, description="报价状态 0-草稿 1-审核中 2-已发送 3-谈判中 4-已接受 5-已拒绝 6-已过期")
    create_time: Optional[datetime] = Field(default=None, description="创建时间")
    update_time: Optional[datetime] = Field(default=None, description="更新时间")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True, extra='ignore')


# ========== 示例数据 ==========

def example_quotation_create() -> dict:
    """示例：创建一份完整的企业软件报价单"""
    return {
        "quotation_code": "QT-20260509-001",
        "quotation_version": "V1",
        "parent_quotation_id": None,
        "quotation_status": "reviewing",
        "valid_until": "2026-06-09",
        "sent_at": None,

        "opportunity_id": 88,
        "project_background": "某大型制造企业计划升级现有ERP系统，需要引入智能化生产管理和供应链协同模块，预计覆盖5个工厂、3000名用户。",
        "customer_specific_requirements": "1. 系统需支持多工厂集中管控；2. 需要与现有MES系统对接；3. 要求提供移动端APP；4. 数据安全需符合ISO27001标准；5. 需提供为期6个月的现场实施服务。",
        "existing_budget_approval": True,
        "procurement_process": "竞争性谈判",

        "subtotal_products": "180000.00",
        "subtotal_services": "85000.00",
        "discount_type": "percent",
        "discount_value": "8.00",
        "tax_exempt": False,
        "tax_details": [
            {
                "tax_name": "增值税",
                "tax_rate": "13.00",
                "taxable_amount": "240800.00",
                "tax_amount": "31304.00",
                "is_exempt": False
            }
        ],

        "total_cost": "150000.00",
        "cost_breakdown": {
            "software_license": {"amount": "60000.00", "description": "软件授权成本"},
            "implementation": {"amount": "55000.00", "description": "实施服务成本"},
            "hardware": {"amount": "25000.00", "description": "服务器及网络设备"},
            "third_party": {"amount": "10000.00", "description": "第三方接口开发"}
        },
        "target_margin_percent": "25.00",

        "approval_workflow_id": 5,
        "current_approver_id": 10,
        "approval_history": [
            {
                "approver_id": 3,
                "approver_name": "张三",
                "action": "submitted",
                "comment": "报价单已完成，请审批",
                "approved_at": "2026-05-09T09:15:00",
                "next_approver_id": 10
            }
        ],
        "approval_deadline": "2026-05-11T18:00:00",
        "special_approval_required": False,

        "version_changes_summary": None,
        "change_request_by": None,
        "change_reason": None,
        "version_pdf_url": None
    }


def example_quotation_response() -> dict:
    """示例：经过model_validator自动计算后的响应数据"""
    return {
        "id": 1,
        "customer_id": 205,
        "opportunity_id": 88,
        "owner_id": 3,
        "status": 1,
        "quotation_code": "QT-20260509-001",
        "quotation_version": "V1",
        "parent_quotation_id": None,
        "quotation_status": "reviewing",
        "valid_until": "2026-06-09",
        "sent_at": None,

        "opportunity_id_response": 88,
        "project_background": "某大型制造企业计划升级现有ERP系统，需要引入智能化生产管理和供应链协同模块，预计覆盖5个工厂、3000名用户。",
        "customer_specific_requirements": "1. 系统需支持多工厂集中管控；2. 需要与现有MES系统对接；3. 要求提供移动端APP；4. 数据安全需符合ISO27001标准；5. 需提供为期6个月的现场实施服务。",
        "existing_budget_approval": True,
        "procurement_process": "竞争性谈判",

        "subtotal_products": "180000.00",
        "subtotal_services": "85000.00",
        "discount_type": "percent",
        "discount_value": "8.00",
        "discount_amount": "21200.00",
        "tax_exempt": False,
        "tax_details": [
            {
                "tax_name": "增值税",
                "tax_rate": "13.00",
                "taxable_amount": "240800.00",
                "tax_amount": "31304.00",
                "is_exempt": False
            }
        ],
        "grand_total": "272104.00",

        "total_cost": "150000.00",
        "cost_breakdown": {
            "software_license": {"amount": "60000.00", "description": "软件授权成本"},
            "implementation": {"amount": "55000.00", "description": "实施服务成本"},
            "hardware": {"amount": "25000.00", "description": "服务器及网络设备"},
            "third_party": {"amount": "10000.00", "description": "第三方接口开发"}
        },
        "gross_profit": "122104.00",
        "gross_margin_percent": "44.88",
        "target_margin_percent": "25.00",
        "margin_warning": False,

        "approval_workflow_id": 5,
        "current_approver_id": 10,
        "approval_history": [
            {
                "approver_id": 3,
                "approver_name": "张三",
                "action": "submitted",
                "comment": "报价单已完成，请审批",
                "approved_at": "2026-05-09T09:15:00",
                "next_approver_id": 10
            }
        ],
        "approval_deadline": "2026-05-11T18:00:00",
        "special_approval_required": False,

        "version_changes_summary": None,
        "change_request_by": None,
        "change_reason": None,
        "version_pdf_url": None,

        "create_time": "2026-05-09T09:15:00",
        "update_time": "2026-05-09T10:30:00"
    }


if __name__ == "__main__":
    from json import dumps

    print("=" * 60)
    print("报价管理增强Schema - 字段统计")
    print("=" * 60)
    print(f"  A. 基本信息:       6个字段")
    print(f"  B. 客户背景:       5个字段")
    print(f"  C. 报价明细:       8个字段")
    print(f"  D. 成本利润:       6个字段")
    print(f"  E. 审批流程:       5个字段")
    print(f"  F. 版本控制:       4个字段")
    print(f"  {'─' * 40}")
    print(f"  总计:             34个业务字段")
    print()

    print("=" * 60)
    print("示例1: QuotationCreate 输入数据")
    print("=" * 60)
    create_data = example_quotation_create()
    print(dumps(create_data, indent=2, ensure_ascii=False))

    print("\n" + "=" * 60)
    print("示例2: model_validator 自动计算衍生字段演示")
    print("=" * 60)
    instance = QuotationCreate(**create_data)
    result = instance.model_dump(mode='json')
    print(dumps(result, indent=2, ensure_ascii=False))

    print("\n" + "-" * 40)
    print("自动计算结果验证:")
    print(f"  小计(subtotal):                    {result['subtotal_products'] + result['subtotal_services']}")
    print(f"  折扣额(discount_amount):           {result['discount_amount']}")
    print(f"  总价(grand_total):                 {result['grand_total']}")
    print(f"  毛利润(gross_profit):              {result['gross_profit']}")
    print(f"  毛利率(gross_margin_percent):      {result['gross_margin_percent']}%")
    print(f"  毛利预警(margin_warning):          {result['margin_warning']}")

    print("\n" + "=" * 60)
    print("示例3: QuotationResponse 完整输出")
    print("=" * 60)
    response_data = example_quotation_response()
    print(dumps(response_data, indent=2, ensure_ascii=False))

    print("\n" + "-" * 40)
    print("报价状态枚举值（共9种）:")
    statuses = ["draft", "reviewing", "sent", "viewed", "negotiating", "accepted", "rejected", "expired", "cancelled"]
    for i, s in enumerate(statuses, 1):
        print(f"  {i}. {s}")
