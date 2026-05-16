"""
合同管理增强Schema
包含34个专业字段，覆盖合同基本信息、金额条款、付款计划、履约交付、电子签章、违约终止六大模块
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Literal

from pydantic import BaseModel, Field, model_validator, ConfigDict

from app.schemas import CleanModel


# ========== 付款计划子项Schema ==========

class PaymentScheduleItem(BaseModel):
    """付款计划单项 - 描述每一期付款的详细信息"""
    installment: int = Field(..., ge=1, description="期次，从1开始")
    due_date: date = Field(..., description="应付款日期")
    amount: Decimal = Field(..., decimal_places=2, description="本期应付金额")
    status: str = Field(default="pending", pattern="^(pending|paid|overdue|cancelled)$",
                        description="状态: pending-待付/paid-已付/overdue-逾期/cancelled-已取消")
    paid_date: Optional[date] = Field(default=None, description="实际支付日期")


# ========== 合同增强基础Schema ==========

class ContractEnhancedBase(CleanModel):
    """合同增强基础字段 - 包含全部34个专业字段"""

    # ---------- 合同基本信息增强(6个) ----------
    contract_code: str = Field(
        default="",
        max_length=50,
        description="合同编号，自动生成格式: CT-YYYYMMDD-NNN"
    )
    contract_type: Optional[Literal["new", "renewal", "supplement", "framework"]] = Field(
        default=None,
        description="合同类型: new-新签/renewal-续约/supplement-补充协议/framework-框架协议"
    )
    contract_template_id: Optional[int] = Field(
        default=None,
        description="关联合同模板ID"
    )
    contract_version: str = Field(
        default="V1.0",
        max_length=20,
        description="合同版本号"
    )
    signed_date: Optional[date] = Field(
        default=None,
        description="合同签署日期"
    )
    effective_date: Optional[date] = Field(
        default=None,
        description="合同生效日期"
    )

    # ---------- 金额与条款(8个) ----------
    contract_amount: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=14,
        description="合同总金额（不含税）"
    )
    tax_rate: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=5,
        ge=Decimal("0"),
        le=Decimal("100"),
        description="税率百分比，如13表示13%"
    )
    tax_amount: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=12,
        description="税额（可由contract_amount × tax_rate自动计算）"
    )
    total_amount_with_tax: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=14,
        description="含税总价（可由contract_amount + tax_amount自动计算）"
    )
    currency: str = Field(
        default="CNY",
        max_length=10,
        description="币种代码，默认CNY人民币"
    )
    payment_terms: Optional[str] = Field(
        default=None,
        max_length=500,
        description="付款条款说明文字"
    )
    deposit_amount: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=12,
        description="首付款金额"
    )
    deposit_percent: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=5,
        ge=Decimal("0"),
        le=Decimal("100"),
        description="首付款占合同总金额比例百分比"
    )

    # ---------- 付款计划(6个) ----------
    payment_schedule: Optional[List[PaymentScheduleItem]] = Field(
        default=None,
        description="分期付款计划列表，每项包含期次/日期/金额/状态等"
    )
    total_installments: int = Field(
        default=1,
        ge=1,
        description="总期数"
    )
    paid_installments: int = Field(
        default=0,
        ge=0,
        description="已付期数"
    )
    next_payment_date: Optional[date] = Field(
        default=None,
        description="下一笔应付款日期"
    )
    next_payment_amount: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=12,
        description="下一笔应付金额"
    )
    overdue_amount: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=12,
        description="逾期未付金额（可根据payment_schedule自动汇总）"
    )

    # ---------- 履约交付(5个) ----------
    delivery_address: Optional[str] = Field(
        default=None,
        max_length=500,
        description="交付地点/地址"
    )
    service_start_date: Optional[date] = Field(
        default=None,
        description="服务开始日期"
    )
    service_end_date: Optional[date] = Field(
        default=None,
        description="服务结束日期"
    )
    contract_duration_months: Optional[int] = Field(
        default=None,
        ge=0,
        description="合同期限（月数）"
    )
    auto_renewal: bool = Field(
        default=False,
        description="是否自动续约"
    )

    # ---------- 电子签章(4个) ----------
    esign_platform: Optional[Literal["fadada", "shangshangqian", "docusign", "offline"]] = Field(
        default=None,
        description="电子签章平台: fadada-法大大/shangshangqian-上上签/docusign/offline-线下签署"
    )
    esign_status: Optional[str] = Field(
        default=None,
        max_length=30,
        description="电子签章状态: pending/signing/completed/rejected/expired"
    )
    esign_document_url: Optional[str] = Field(
        default=None,
        max_length=500,
        description="电子签章文件下载URL"
    )
    signed_at: Optional[datetime] = Field(
        default=None,
        description="电子签章完成时间戳"
    )

    # ---------- 违约终止(5个) ----------
    penalty_clause: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="违约条款摘要"
    )
    termination_notice_days: int = Field(
        default=30,
        ge=0,
        description="提前终止所需通知天数"
    )
    early_termination_fee: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=12,
        description="提前终止违约金"
    )
    contract_status_detail: str = Field(
        default="normal",
        max_length=30,
        pattern="^(normal|pending_approval|in_review|signed|effective|executing|suspended|terminated|expired|disputed)$",
        description="详细状态: normal-正常/pending_approval-审批中/in_review-审核中/signed-已签署/effective-已生效/executing-执行中/suspended-暂停/terminated-已终止/expired-已过期/disputed-争议中"
    )
    renewal_reminder_sent: bool = Field(
        default=False,
        description="是否已发送续费提醒"
    )


# ========== 创建Schema ==========

class ContractCreate(ContractEnhancedBase):
    """创建合同时使用的Schema - 继承全部34个增强字段"""

    @model_validator(mode='after')
    def compute_derived_fields(self):
        """模型验证器 - 自动计算衍生字段"""
        if self.contract_amount is not None and self.tax_rate is not None:
            amount = Decimal(str(self.contract_amount))
            rate = Decimal(str(self.tax_rate))
            if self.tax_amount is None:
                self.tax_amount = (amount * rate / Decimal("100")).quantize(Decimal("0.01"))
            if self.total_amount_with_tax is None:
                computed_tax = (amount * rate / Decimal("100")).quantize(Decimal("0.01"))
                self.total_amount_with_tax = (amount + computed_tax).quantize(Decimal("0.01"))

        if self.payment_schedule:
            overdue = Decimal("0.00")
            paid_count = 0
            today = date.today()
            for item in self.payment_schedule:
                if item.status == "paid":
                    paid_count += 1
                elif item.status == "overdue" or (item.status == "pending" and item.due_date < today):
                    overdue += item.amount
            self.paid_installments = paid_count
            self.overdue_amount = overdue.quantize(Decimal("0.01"))
            self.total_installments = len(self.payment_schedule)

            next_pending = None
            for item in sorted(self.payment_schedule, key=lambda x: x.due_date):
                if item.status in ("pending", "overdue"):
                    next_pending = item
                    break
            if next_pending:
                self.next_payment_date = next_pending.due_date
                self.next_payment_amount = next_pending.amount

        return self


# ========== 更新Schema ==========

class ContractUpdate(CleanModel):
    """更新合同时使用的Schema - 所有字段可选"""

    # 合同基本信息增强(6个)
    contract_code: Optional[str] = Field(default=None, max_length=50)
    contract_type: Optional[Literal["new", "renewal", "supplement", "framework"]] = None
    contract_template_id: Optional[int] = None
    contract_version: Optional[str] = Field(default=None, max_length=20)
    signed_date: Optional[date] = None
    effective_date: Optional[date] = None

    # 金额与条款(8个)
    contract_amount: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    tax_rate: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=5, ge=Decimal("0"), le=Decimal("100"))
    tax_amount: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    total_amount_with_tax: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    currency: Optional[str] = Field(default=None, max_length=10)
    payment_terms: Optional[str] = Field(default=None, max_length=500)
    deposit_amount: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    deposit_percent: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=5)

    # 付款计划(6个)
    payment_schedule: Optional[List[PaymentScheduleItem]] = None
    total_installments: Optional[int] = Field(default=None, ge=1)
    paid_installments: Optional[int] = Field(default=None, ge=0)
    next_payment_date: Optional[date] = None
    next_payment_amount: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    overdue_amount: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)

    # 履约交付(5个)
    delivery_address: Optional[str] = Field(default=None, max_length=500)
    service_start_date: Optional[date] = None
    service_end_date: Optional[date] = None
    contract_duration_months: Optional[int] = Field(default=None, ge=0)
    auto_renewal: Optional[bool] = None

    # 电子签章(4个)
    esign_platform: Optional[Literal["fadada", "shangshangqian", "docusign", "offline"]] = None
    esign_status: Optional[str] = Field(default=None, max_length=30)
    esign_document_url: Optional[str] = Field(default=None, max_length=500)
    signed_at: Optional[datetime] = None

    # 违约终止(5个)
    penalty_clause: Optional[str] = Field(default=None, max_length=2000)
    termination_notice_days: Optional[int] = Field(default=None, ge=0)
    early_termination_fee: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    contract_status_detail: Optional[str] = Field(default=None, max_length=30)
    renewal_reminder_sent: Optional[bool] = None

    @model_validator(mode='after')
    def recompute_on_update(self):
        """更新时重新计算衍生字段"""
        if self.contract_amount is not None and self.tax_rate is not None:
            amount = Decimal(str(self.contract_amount))
            rate = Decimal(str(self.tax_rate))
            self.tax_amount = (amount * rate / Decimal("100")).quantize(Decimal("0.01"))
            self.total_amount_with_tax = (amount + self.tax_amount).quantize(Decimal("0.01"))

        if self.payment_schedule is not None:
            overdue = Decimal("0.00")
            paid_count = 0
            today = date.today()
            for item in self.payment_schedule:
                if item.status == "paid":
                    paid_count += 1
                elif item.status == "overdue" or (item.status == "pending" and item.due_date < today):
                    overdue += item.amount
            self.paid_installments = paid_count
            self.overdue_amount = overdue.quantize(Decimal("0.01"))
            self.total_installments = len(self.payment_schedule)

            next_pending = None
            for item in sorted(self.payment_schedule, key=lambda x: x.due_date):
                if item.status in ("pending", "overdue"):
                    next_pending = item
                    break
            if next_pending:
                self.next_payment_date = next_pending.due_date
                self.next_payment_amount = next_pending.amount
            else:
                self.next_payment_date = None
                self.next_payment_amount = None

        return self


# ========== 响应Schema ==========

class ContractResponse(ContractEnhancedBase):
    """合同响应Schema - 包含系统生成字段和全部业务字段"""
    id: int = Field(description="合同主键ID")
    customer_id: int = Field(description="关联客户ID")
    opportunity_id: Optional[int] = Field(default=None, description="关联商机ID")
    owner_id: Optional[int] = Field(default=None, description="负责人ID")
    status: Optional[int] = Field(default=None, description="合同状态 0-草稿 1-审批中 2-已签署 3-执行中 4-已完成 5-已终止")
    create_time: Optional[datetime] = Field(default=None, description="创建时间")
    update_time: Optional[datetime] = Field(default=None, description="更新时间")

    model_config = ConfigDict(from_attributes=True, extra='ignore')


# ========== 示例数据 ==========

def example_contract_create() -> dict:
    """示例：创建一份完整的企业软件服务合同"""
    return {
        "contract_code": "CT-20260509-001",
        "contract_type": "new",
        "contract_template_id": 1,
        "contract_version": "V1.0",
        "signed_date": "2026-05-15",
        "effective_date": "2026-06-01",
        "contract_amount": "100000.00",
        "tax_rate": "13.00",
        "currency": "CNY",
        "payment_terms": "签约后付30%首付款，验收合格后付尾款70%",
        "deposit_amount": "30000.00",
        "deposit_percent": "30.00",
        "payment_schedule": [
            {
                "installment": 1,
                "due_date": "2026-06-15",
                "amount": "30000.00",
                "status": "pending",
                "paid_date": None
            },
            {
                "installment": 2,
                "due_date": "2026-09-15",
                "amount": "70000.00",
                "status": "pending",
                "paid_date": None
            }
        ],
        "total_installments": 2,
        "paid_installments": 0,
        "delivery_address": "北京市海淀区中关村大街1号",
        "service_start_date": "2026-06-01",
        "service_end_date": "2029-05-31",
        "contract_duration_months": 36,
        "auto_renewal": True,
        "esign_platform": "fadada",
        "esign_status": "pending",
        "esign_document_url": None,
        "penalty_clause": "逾期付款按日万分之五计收违约金；提前终止需提前30天书面通知并支付合同总额10%作为违约金。",
        "termination_notice_days": 30,
        "early_termination_fee": "10000.00",
        "contract_status_detail": "pending_approval",
        "renewal_reminder_sent": False
    }


def example_contract_response() -> dict:
    """示例：经过model_validator自动计算后的响应数据"""
    return {
        "id": 1,
        "customer_id": 101,
        "opportunity_id": 55,
        "owner_id": 3,
        "status": 1,
        "contract_code": "CT-20260509-001",
        "contract_type": "new",
        "contract_template_id": 1,
        "contract_version": "V1.0",
        "signed_date": "2026-05-15",
        "effective_date": "2026-06-01",
        "contract_amount": "100000.00",
        "tax_rate": "13.00",
        "tax_amount": "13000.00",
        "total_amount_with_tax": "113000.00",
        "currency": "CNY",
        "payment_terms": "签约后付30%首付款，验收合格后付尾款70%",
        "deposit_amount": "30000.00",
        "deposit_percent": "30.00",
        "payment_schedule": [
            {
                "installment": 1,
                "due_date": "2026-06-15",
                "amount": "30000.00",
                "status": "pending",
                "paid_date": None
            },
            {
                "installment": 2,
                "due_date": "2026-09-15",
                "amount": "70000.00",
                "status": "pending",
                "paid_date": None
            }
        ],
        "total_installments": 2,
        "paid_installments": 0,
        "next_payment_date": "2026-06-15",
        "next_payment_amount": "30000.00",
        "overdue_amount": "0.00",
        "delivery_address": "北京市海淀区中关村大街1号",
        "service_start_date": "2026-06-01",
        "service_end_date": "2029-05-31",
        "contract_duration_months": 36,
        "auto_renewal": True,
        "esign_platform": "fadada",
        "esign_status": "pending",
        "esign_document_url": None,
        "signed_at": None,
        "penalty_clause": "逾期付款按日万分之五计收违约金；提前终止需提前30天书面通知并支付合同总额10%作为违约金。",
        "termination_notice_days": 30,
        "early_termination_fee": "10000.00",
        "contract_status_detail": "pending_approval",
        "renewal_reminder_sent": False,
        "create_time": "2026-05-09T10:30:00",
        "update_time": "2026-05-09T10:30:00"
    }


if __name__ == "__main__":
    from json import dumps

    print("=" * 60)
    print("合同管理增强Schema - 字段统计")
    print("=" * 60)
    print(f"  合同基本信息增强: 6个字段")
    print(f"  金额与条款:       8个字段")
    print(f"  付款计划:         6个字段")
    print(f"  履约交付:         5个字段")
    print(f"  电子签章:         4个字段")
    print(f"  违约终止:         5个字段")
    print(f"  {'─' * 40}")
    print(f"  总计:             34个业务字段")
    print()

    print("=" * 60)
    print("示例1: ContractCreate 输入数据")
    print("=" * 60)
    create_data = example_contract_create()
    print(dumps(create_data, indent=2, ensure_ascii=False))

    print("\n" + "=" * 60)
    print("示例2: model_validator 自动计算衍生字段演示")
    print("=" * 60)
    instance = ContractCreate(**create_data)
    result = instance.model_dump(mode='json')
    print(dumps(result, indent=2, ensure_ascii=False))

    print("\n" + "-" * 40)
    print("自动计算结果验证:")
    print(f"  税额(tax_amount):              {result['tax_amount']}")
    print(f"  含税总价(total_amount_with_tax): {result['total_amount_with_tax']}")
    print(f"  已付期数(paid_installments):     {result['paid_installments']}")
    print(f"  下期付款日(next_payment_date):   {result['next_payment_date']}")
    print(f"  下期金额(next_payment_amount):   {result['next_payment_amount']}")

    print("\n" + "=" * 60)
    print("示例3: ContractResponse 完整输出")
    print("=" * 60)
    response_data = example_contract_response()
    print(dumps(response_data, indent=2, ensure_ascii=False))
