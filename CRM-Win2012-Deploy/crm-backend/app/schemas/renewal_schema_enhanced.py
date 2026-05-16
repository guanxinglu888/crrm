"""
续费管理增强Schema
包含30个专业字段，覆盖续费基本信息、客户价值分析、续费方案、流失分析、价格敏感度、续费历史六大模块
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Literal

from pydantic import BaseModel, Field, model_validator, ConfigDict

from app.schemas import CleanModel


# ========== 增值服务子项Schema ==========

class ValueAddedServiceItem(BaseModel):
    """增值服务单项 - 描述续费时提供的增值服务"""
    service_name: str = Field(..., max_length=100, description="服务名称")
    service_type: str = Field(..., max_length=50, description="服务类型")
    is_included: bool = Field(default=True, description="是否包含在当前方案中")
    original_price: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12, description="原价")
    discounted_price: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12, description="优惠价")
    description: Optional[str] = Field(default=None, max_length=500, description="服务描述")


# ========== 特殊条款子项Schema ==========

class SpecialTermItem(BaseModel):
    """特殊条款单项 - 记录客户获批的特殊商务条款"""
    term_type: str = Field(..., max_length=50, description="条款类型")
    term_content: str = Field(..., max_length=1000, description="条款内容")
    approved_by: Optional[int] = Field(default=None, description="审批人ID")
    approved_at: Optional[datetime] = Field(default=None, description="审批时间")
    valid_until: Optional[date] = Field(default=None, description="有效期至")


# ========== 续费历史子项Schema ==========

class PreviousRenewalItem(BaseModel):
    """历史续费记录单项 - 记录客户过往的续费情况"""
    renewal_date: date = Field(..., description="续费日期")
    renewal_amount: Decimal = Field(..., decimal_places=2, max_digits=14, description="续费金额")
    renewal_term_months: int = Field(..., ge=1, description="续费期限（月数）")
    discount_percent: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=5, description="折扣率")
    renewal_manager_id: Optional[int] = Field(default=None, description="当时负责人ID")
    notes: Optional[str] = Field(default=None, max_length=500, description="备注")


# ========== 续费增强基础Schema ==========

class RenewalEnhancedBase(CleanModel):
    """续费增强基础字段 - 包含全部30个专业字段"""

    # ---------- A. 续费基本信息(5个) ----------
    renewal_code: str = Field(
        default="",
        max_length=50,
        description="续费编号，自动生成格式: RN-YYYYMMDD-NNN"
    )
    original_contract_id: Optional[int] = Field(
        default=None,
        description="原合同ID"
    )
    renewal_type: Optional[Literal["normal", "upgrade", "downgrade", "terms_change", "retention"]] = Field(
        default=None,
        description="续费类型: normal-正常续费/upgrade-升级/downgrade-降级/terms_change-条款变更/retention-挽留"
    )
    renewal_stage: Optional[Literal["contacted", "quoted", "negotiating", "confirmed", "signed", "lost"]] = Field(
        default=None,
        description="续费阶段: contacted-已联系/quoted-已报价/negotiating-谈判中/confirmed-已确认/signed-已签约/lost-流失"
    )
    assigned_renewal_manager: Optional[int] = Field(
        default=None,
        description="指定续费负责人ID"
    )

    # ---------- B. 客户价值分析(6个) ----------
    customer_lifetime_value: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=14,
        description="客户生命周期总价值"
    )
    historical_total_paid: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=14,
        description="历史累计付款金额"
    )
    average_contract_value: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=12,
        description="平均合同金额"
    )
    renewal_count_history: int = Field(
        default=0,
        ge=0,
        description="历史续费次数"
    )
    customer_tier: Optional[Literal["S", "A", "B", "C"]] = Field(
        default=None,
        description="客户等级: S-战略客户/A-核心客户/B-重要客户/C-普通客户"
    )
    churn_risk_score: int = Field(
        default=0,
        ge=0,
        le=100,
        description="流失风险评分(0-100)，分数越高风险越大"
    )

    # ---------- C. 续费方案(6个) ----------
    proposed_renewal_amount: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=14,
        description="建议续费金额"
    )
    proposed_discount_percent: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=5,
        ge=Decimal("0"),
        le=Decimal("100"),
        description="建议折扣率百分比"
    )
    proposed_discount_amount: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=12,
        description="建议折扣金额（可由proposed_renewal_amount × proposed_discount_percent自动计算）"
    )
    proposed_term_months: Optional[int] = Field(
        default=None,
        ge=1,
        description="建议续费期限（月数）"
    )
    value_added_services: Optional[List[ValueAddedServiceItem]] = Field(
        default=None,
        description="增值服务列表"
    )
    pricing_model: Optional[Literal["fixed", "per_user", "usage_based", "tiered"]] = Field(
        default=None,
        description="定价模式: fixed-固定价格/per_user-按用户/usage_based-按用量/tiered-阶梯定价"
    )

    # ---------- D. 流失分析(5个) ----------
    churn_reason_primary: Optional[str] = Field(
        default=None,
        max_length=50,
        description="主要流失原因"
    )
    churn_reason_secondary: Optional[str] = Field(
        default=None,
        max_length=50,
        description="次要流失原因"
    )
    churn_reason_detail: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="流失原因详细说明"
    )
    competitor_switched_to: Optional[str] = Field(
        default=None,
        max_length=100,
        description="转向的竞争对手名称"
    )
    win_back_strategy_applied: Optional[str] = Field(
        default=None,
        max_length=50,
        description="已应用的挽回策略"
    )

    # ---------- E. 价格敏感度(5个) ----------
    price_sensitivity_level: Optional[Literal["high", "medium", "low"]] = Field(
        default=None,
        description="价格敏感度: high-高敏感/medium-中敏感/low-低敏感"
    )
    budget_constraint: Optional[str] = Field(
        default=None,
        max_length=100,
        description="预算限制说明"
    )
    negotiation_leverage: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="我方谈判筹码分析"
    )
    customer_negotiation_position: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="客户谈判立场分析"
    )
    approved_special_terms: Optional[List[SpecialTermItem]] = Field(
        default=None,
        description="已批准的特殊条款列表"
    )

    # ---------- F. 续费历史(3个) ----------
    previous_renewals: Optional[List[PreviousRenewalItem]] = Field(
        default=None,
        description="历史续费记录列表"
    )
    predicted_renewal_date: Optional[date] = Field(
        default=None,
        description="预测续费日期"
    )
    revenue_impact_if_lost: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=14,
        description="若流失造成的年度收入影响"
    )


# ========== 创建Schema ==========

class RenewalCreate(RenewalEnhancedBase):
    """创建续费时使用的Schema - 继承全部30个增强字段"""

    @model_validator(mode='after')
    def compute_derived_fields(self):
        """模型验证器 - 自动计算衍生字段：折扣额、收入影响等"""
        if self.proposed_renewal_amount is not None and self.proposed_discount_percent is not None:
            amount = Decimal(str(self.proposed_renewal_amount))
            rate = Decimal(str(self.proposed_discount_percent))
            if self.proposed_discount_amount is None:
                self.proposed_discount_amount = (amount * rate / Decimal("100")).quantize(Decimal("0.01"))

        if self.revenue_impact_if_lost is None and self.proposed_renewal_amount is not None and self.proposed_term_months is not None:
            amount = Decimal(str(self.proposed_renewal_amount))
            months = self.proposed_term_months
            annual_impact = (amount * Decimal("12") / Decimal(str(months))).quantize(Decimal("0.01"))
            self.revenue_impact_if_lost = annual_impact

        if self.previous_renewals:
            self.renewal_count_history = len(self.previous_renewals)
            total = Decimal("0.00")
            for item in self.previous_renewals:
                total += item.renewal_amount
            if self.historical_total_paid is None:
                self.historical_total_paid = total.quantize(Decimal("0.01"))
            if self.average_contract_value is None and len(self.previous_renewals) > 0:
                avg = total / Decimal(str(len(self.previous_renewals)))
                self.average_contract_value = avg.quantize(Decimal("0.01"))

        return self


# ========== 更新Schema ==========

class RenewalUpdate(CleanModel):
    """更新续费时使用的Schema - 所有字段可选"""

    # A. 续费基本信息(5个)
    renewal_code: Optional[str] = Field(default=None, max_length=50)
    original_contract_id: Optional[int] = None
    renewal_type: Optional[Literal["normal", "upgrade", "downgrade", "terms_change", "retention"]] = None
    renewal_stage: Optional[Literal["contacted", "quoted", "negotiating", "confirmed", "signed", "lost"]] = None
    assigned_renewal_manager: Optional[int] = None

    # B. 客户价值分析(6个)
    customer_lifetime_value: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    historical_total_paid: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    average_contract_value: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    renewal_count_history: Optional[int] = Field(default=None, ge=0)
    customer_tier: Optional[Literal["S", "A", "B", "C"]] = None
    churn_risk_score: Optional[int] = Field(default=None, ge=0, le=100)

    # C. 续费方案(6个)
    proposed_renewal_amount: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)
    proposed_discount_percent: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=5, ge=Decimal("0"), le=Decimal("100"))
    proposed_discount_amount: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    proposed_term_months: Optional[int] = Field(default=None, ge=1)
    value_added_services: Optional[List[ValueAddedServiceItem]] = None
    pricing_model: Optional[Literal["fixed", "per_user", "usage_based", "tiered"]] = None

    # D. 流失分析(5个)
    churn_reason_primary: Optional[str] = Field(default=None, max_length=50)
    churn_reason_secondary: Optional[str] = Field(default=None, max_length=50)
    churn_reason_detail: Optional[str] = Field(default=None, max_length=2000)
    competitor_switched_to: Optional[str] = Field(default=None, max_length=100)
    win_back_strategy_applied: Optional[str] = Field(default=None, max_length=50)

    # E. 价格敏感度(5个)
    price_sensitivity_level: Optional[Literal["high", "medium", "low"]] = None
    budget_constraint: Optional[str] = Field(default=None, max_length=100)
    negotiation_leverage: Optional[str] = Field(default=None, max_length=2000)
    customer_negotiation_position: Optional[str] = Field(default=None, max_length=2000)
    approved_special_terms: Optional[List[SpecialTermItem]] = None

    # F. 续费历史(3个)
    previous_renewals: Optional[List[PreviousRenewalItem]] = None
    predicted_renewal_date: Optional[date] = None
    revenue_impact_if_lost: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=14)

    @model_validator(mode='after')
    def recompute_on_update(self):
        """更新时重新计算衍生字段"""
        if self.proposed_renewal_amount is not None and self.proposed_discount_percent is not None:
            amount = Decimal(str(self.proposed_renewal_amount))
            rate = Decimal(str(self.proposed_discount_percent))
            self.proposed_discount_amount = (amount * rate / Decimal("100")).quantize(Decimal("0.01"))

        if self.revenue_impact_if_lost is None and self.proposed_renewal_amount is not None and self.proposed_term_months is not None:
            amount = Decimal(str(self.proposed_renewal_amount))
            months = self.proposed_term_months
            annual_impact = (amount * Decimal("12") / Decimal(str(months))).quantize(Decimal("0.01"))
            self.revenue_impact_if_lost = annual_impact

        if self.previous_renewals is not None:
            self.renewal_count_history = len(self.previous_renewals)
            total = Decimal("0.00")
            for item in self.previous_renewals:
                total += item.renewal_amount
            if self.historical_total_paid is None:
                self.historical_total_paid = total.quantize(Decimal("0.01"))
            if self.average_contract_value is None and len(self.previous_renewals) > 0:
                avg = total / Decimal(str(len(self.previous_renewals)))
                self.average_contract_value = avg.quantize(Decimal("0.01"))

        return self


# ========== 响应Schema ==========

class RenewalResponse(RenewalEnhancedBase):
    """续费响应Schema - 包含系统生成字段和全部业务字段"""
    id: int = Field(description="续费主键ID")
    contract_id: Optional[int] = Field(default=None, description="关联合同ID")
    customer_id: int = Field(description="关联客户ID")
    owner_id: Optional[int] = Field(default=None, description="负责人ID")
    status: Optional[int] = Field(default=None, description="续费状态 0-待处理 1-跟进中 2-已报价 3-谈判中 4-已完成 5-已流失")
    create_time: Optional[datetime] = Field(default=None, description="创建时间")
    update_time: Optional[datetime] = Field(default=None, description="更新时间")

    model_config = ConfigDict(from_attributes=True, extra='ignore')


# ========== 示例数据 ==========

def example_renewal_create() -> dict:
    """示例：创建一份完整的续费管理记录"""
    return {
        "renewal_code": "RN-20260509-001",
        "original_contract_id": 15,
        "renewal_type": "upgrade",
        "renewal_stage": "negotiating",
        "assigned_renewal_manager": 3,

        "customer_lifetime_value": "500000.00",
        "historical_total_paid": "320000.00",
        "average_contract_value": "80000.00",
        "renewal_count_history": 3,
        "customer_tier": "A",
        "churn_risk_score": 35,

        "proposed_renewal_amount": "120000.00",
        "proposed_discount_percent": "10.00",
        "proposed_term_months": 24,
        "value_added_services": [
            {
                "service_name": "高级数据分析模块",
                "service_type": "功能扩展",
                "is_included": True,
                "original_price": "20000.00",
                "discounted_price": "15000.00",
                "description": "提供更深入的业务数据分析和可视化报表功能"
            },
            {
                "service_name": "专属客户成功经理",
                "service_type": "服务升级",
                "is_included": True,
                "original_price": "30000.00",
                "discounted_price": "25000.00",
                "description": "一对一客户服务，定期业务回顾和优化建议"
            }
        ],
        "pricing_model": "tiered",

        "churn_reason_primary": "",
        "churn_reason_secondary": "",
        "churn_reason_detail": "",
        "competitor_switched_to": "",
        "win_back_strategy_applied": "",

        "price_sensitivity_level": "medium",
        "budget_constraint": "年度IT预算控制在15万元以内",
        "negotiation_leverage": "客户使用我们产品已有3年，数据迁移成本较高；同时客户对现有功能满意度较高。",
        "customer_negotiation_position": "客户表示正在评估竞品方案，但主要关注点在价格而非功能。希望获得更有竞争力的报价。",
        "approved_special_terms": [
            {
                "term_type": "账期延长",
                "term_content": "允许账期从30天延长至45天",
                "approved_by": 10,
                "approved_at": "2026-04-15T14:30:00",
                "valid_until": "2027-12-31"
            }
        ],

        "previous_renewals": [
            {
                "renewal_date": "2024-05-20",
                "renewal_amount": "80000.00",
                "renewal_term_months": 12,
                "discount_percent": "5.00",
                "renewal_manager_id": 2,
                "notes": "正常续费，客户反馈良好"
            },
            {
                "renewal_date": "2023-05-18",
                "renewal_amount": "75000.00",
                "renewal_term_months": 12,
                "discount_percent": "0.00",
                "renewal_manager_id": 2,
                "notes": "首次续费"
            },
            {
                "renewal_date": "2022-06-01",
                "renewal_amount": "70000.00",
                "renewal_term_months": 12,
                "discount_percent": "0.00",
                "renewal_manager_id": 1,
                "notes": "初始合同转续费"
            }
        ],
        "predicted_renewal_date": "2026-06-15",
        "revenue_impact_if_lost": None
    }


def example_renewal_response() -> dict:
    """示例：经过model_validator自动计算后的响应数据"""
    return {
        "id": 1,
        "contract_id": 15,
        "customer_id": 101,
        "owner_id": 3,
        "status": 3,
        "renewal_code": "RN-20260509-001",
        "original_contract_id": 15,
        "renewal_type": "upgrade",
        "renewal_stage": "negotiating",
        "assigned_renewal_manager": 3,
        "customer_lifetime_value": "500000.00",
        "historical_total_paid": "225000.00",
        "average_contract_value": "75000.00",
        "renewal_count_history": 3,
        "customer_tier": "A",
        "churn_risk_score": 35,
        "proposed_renewal_amount": "120000.00",
        "proposed_discount_percent": "10.00",
        "proposed_discount_amount": "12000.00",
        "proposed_term_months": 24,
        "value_added_services": [
            {
                "service_name": "高级数据分析模块",
                "service_type": "功能扩展",
                "is_included": True,
                "original_price": "20000.00",
                "discounted_price": "15000.00",
                "description": "提供更深入的业务数据分析和可视化报表功能"
            },
            {
                "service_name": "专属客户成功经理",
                "service_type": "服务升级",
                "is_included": True,
                "original_price": "30000.00",
                "discounted_price": "25000.00",
                "description": "一对一客户服务，定期业务回顾和优化建议"
            }
        ],
        "pricing_model": "tiered",
        "churn_reason_primary": None,
        "churn_reason_secondary": None,
        "churn_reason_detail": None,
        "competitor_switched_to": None,
        "win_back_strategy_applied": None,
        "price_sensitivity_level": "medium",
        "budget_constraint": "年度IT预算控制在15万元以内",
        "negotiation_leverage": "客户使用我们产品已有3年，数据迁移成本较高；同时客户对现有功能满意度较高。",
        "customer_negotiation_position": "客户表示正在评估竞品方案，但主要关注点在价格而非功能。希望获得更有竞争力的报价。",
        "approved_special_terms": [
            {
                "term_type": "账期延长",
                "term_content": "允许账期从30天延长至45天",
                "approved_by": 10,
                "approved_at": "2026-04-15T14:30:00",
                "valid_until": "2027-12-31"
            }
        ],
        "previous_renewals": [
            {
                "renewal_date": "2024-05-20",
                "renewal_amount": "80000.00",
                "renewal_term_months": 12,
                "discount_percent": "5.00",
                "renewal_manager_id": 2,
                "notes": "正常续费，客户反馈良好"
            },
            {
                "renewal_date": "2023-05-18",
                "renewal_amount": "75000.00",
                "renewal_term_months": 12,
                "discount_percent": "0.00",
                "renewal_manager_id": 2,
                "notes": "首次续费"
            },
            {
                "renewal_date": "2022-06-01",
                "renewal_amount": "70000.00",
                "renewal_term_months": 12,
                "discount_percent": "0.00",
                "renewal_manager_id": 1,
                "notes": "初始合同转续费"
            }
        ],
        "predicted_renewal_date": "2026-06-15",
        "revenue_impact_if_lost": "60000.00",
        "create_time": "2026-05-09T10:30:00",
        "update_time": "2026-05-09T14:20:00"
    }


if __name__ == "__main__":
    from json import dumps

    print("=" * 60)
    print("续费管理增强Schema - 字段统计")
    print("=" * 60)
    print(f"  A. 续费基本信息:   5个字段")
    print(f"  B. 客户价值分析:   6个字段")
    print(f"  C. 续费方案:       6个字段")
    print(f"  D. 流失分析:       5个字段")
    print(f"  E. 价格敏感度:     5个字段")
    print(f"  F. 续费历史:       3个字段")
    print(f"  {'─' * 40}")
    print(f"  总计:             30个业务字段")
    print()

    print("=" * 60)
    print("示例1: RenewalCreate 输入数据")
    print("=" * 60)
    create_data = example_renewal_create()
    print(dumps(create_data, indent=2, ensure_ascii=False))

    print("\n" + "=" * 60)
    print("示例2: model_validator 自动计算衍生字段演示")
    print("=" * 60)
    instance = RenewalCreate(**create_data)
    result = instance.model_dump(mode='json')
    print(dumps(result, indent=2, ensure_ascii=False))

    print("\n" + "-" * 40)
    print("自动计算结果验证:")
    print(f"  折扣额(proposed_discount_amount):     {result['proposed_discount_amount']}")
    print(f"  历史累计(historical_total_paid):      {result['historical_total_paid']}")
    print(f"  平均合同值(average_contract_value):   {result['average_contract_value']}")
    print(f"  续费次数(renewal_count_history):      {result['renewal_count_history']}")
    print(f"  年收入影响(revenue_impact_if_lost):   {result['revenue_impact_if_lost']}")

    print("\n" + "=" * 60)
    print("示例3: RenewalResponse 完整输出")
    print("=" * 60)
    response_data = example_renewal_response()
    print(dumps(response_data, indent=2, ensure_ascii=False))
