"""
增强版商机管理 Schema 定义模块

本模块为商机管理(Opportunity)提供企业级专业字段体系，
覆盖商机全生命周期管理所需的30个专业字段。

模块功能:
    - OpportunityCreate: 创建商机请求Schema（必填 + 推荐字段）
    - OpportunityUpdate: 更新商机请求Schema（所有字段可选）
    - OpportunityResponse: 商机响应Schema（含计算字段）
    - DecisionMaker: 决策人嵌套模型

新增字段统计（30个）:
    A. 商机基本信息增强(5个): opportunity_code, opportunity_stage, win_probability,
       expected_close_date, actual_close_date
    B. 客户需求分析(6个): primary_pain_point, secondary_pain_points, current_solution,
       decision_criteria, implementation_timeline, urgency_level
    C. 竞争对手信息(5个): main_competitor, competitor_advantage, competitor_weakness,
       our_advantage, competitive_strategy
    D. 决策链信息(6个): decision_process_type, key_decision_makers, economic_buyer,
       technical_buyer, coach, user_buyer
    E. 商机价值分析(5个): total_deal_value, one_time_value, recurring_annual_value,
       deal_margin_percent, customer_ltv_estimate
    F. 跟进记录(3个): last_activity_date, last_activity_type, days_since_last_contact

使用示例:
    >>> from app.schemas.opportunity_schema_enhanced import OpportunityCreate
    >>> data = {
    ...     "opportunity_name": "企业CRM系统采购项目",
    ...     "customer_id": 101,
    ...     "total_deal_value": "500000.00",
    ...     "opportunity_stage": "proposal",
    ... }
    >>> opp = OpportunityCreate(**data)

版本信息:
    - 创建日期: 2026-05-09
    - 字段总数: 30个专业字段 + 嵌套决策人模型
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Literal

from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict

from app.schemas import CleanModel


# ========== 常量定义 ==========

VALID_OPPORTUNITY_STAGES = ("initial", "needs_confirmed", "proposal", "negotiation", "contract", "closed_lost")
VALID_URGENCY_LEVELS = ("low", "medium", "high", "critical")
VALID_DECISION_TYPES = ("single", "committee", "tender")
VALID_ACTIVITY_TYPES = ("call", "meeting", "email", "demo", "other")

STAGE_PROBABILITY_RANGE = {
    "initial": (0, 20),
    "needs_confirmed": (10, 40),
    "proposal": (25, 60),
    "negotiation": (45, 80),
    "contract": (70, 95),
    "closed_lost": (0, 5),
}


# ========== 验证工具函数 ==========

def validate_opportunity_stage(v: str) -> str:
    """验证商机阶段枚举值"""
    if v not in VALID_OPPORTUNITY_STAGES:
        raise ValueError(f"商机阶段必须是以下值之一: {', '.join(VALID_OPPORTUNITY_STAGES)}")
    return v


def validate_urgency_level(v: Optional[str]) -> Optional[str]:
    """验证紧急程度枚举值"""
    if v is not None and v not in VALID_URGENCY_LEVELS:
        raise ValueError(f"紧急程度必须是以下值之一: {', '.join(VALID_URGENCY_LEVELS)}")
    return v


def validate_decision_type(v: Optional[str]) -> Optional[str]:
    """验证决策类型枚举值"""
    if v is not None and v not in VALID_DECISION_TYPES:
        raise ValueError(f"决策类型必须是以下值之一: {', '.join(VALID_DECISION_TYPES)}")
    return v


def validate_activity_type(v: Optional[str]) -> Optional[str]:
    """验证活动类型枚举值"""
    if v is not None and v not in VALID_ACTIVITY_TYPES:
        raise ValueError(f"活动类型必须是以下值之一: {', '.join(VALID_ACTIVITY_TYPES)}")
    return v


def validate_total_deal_value(v: Decimal) -> Decimal:
    """验证商机总金额必须大于等于0"""
    if v < 0:
        raise ValueError("商机总金额不能为负数")
    return v


# ========== 决策人嵌套模型 ==========

class DecisionMaker(BaseModel):
    """
    关键决策人模型

    用于描述商机中的关键决策人信息，
    包含姓名、角色、权力级别和影响力等维度。
    """

    name: str = Field(
        ...,
        max_length=50,
        description="决策人姓名"
    )
    role: Optional[str] = Field(
        default=None,
        max_length=100,
        description="职位/角色，如：CTO、采购总监、财务经理"
    )
    power_level: Optional[Literal["high", "medium", "low"]] = Field(
        default=None,
        description="权力级别: high-高(最终决策权)/medium-中(重要影响)/low-低(执行层)"
    )
    influence: Optional[Literal["supporter", "neutral", "detractor"]] = Field(
        default=None,
        description="态度倾向: supporter-支持者/neutral-中立/detractor-反对者"
    )

    model_config = ConfigDict(extra='ignore')


# ========== 商机增强基础Schema ==========

class OpportunityEnhancedBase(CleanModel):
    """
    商机增强基础字段 - 包含全部30个专业字段

    字段分类说明:

    A. 商机基本信息增强(5个):
        用于跟踪商机的生命周期状态和预期时间节点

    B. 客户需求分析(6个):
        深入了解客户痛点、需求和决策标准

    C. 竞争对手信息(5个):
        竞争情报收集与应对策略制定

    D. 决策链信息(6个):
        识别关键决策人和决策流程

    E. 商机价值分析(5个):
        商机金额、利润率和客户终身价值评估

    F. 跟进记录(3个):
        跟踪最新互动状态和时间间隔
    """

    # ---------- A. 商机基本信息增强(5个) ----------
    opportunity_code: str = Field(
        default="",
        max_length=50,
        description="商机编号，自动生成格式: OPP-YYYYMMDD-NNN"
    )
    opportunity_stage: Literal["initial", "needs_confirmed", "proposal", "negotiation", "contract", "closed_lost"] = Field(
        default="initial",
        description="商机阶段: initial-初始/needs_confirmed-需求确认/proposal-方案报价/negotiation-商务谈判/contract-合同签订/closed_lost-已关闭"
    )
    win_probability: int = Field(
        default=0,
        ge=0,
        le=100,
        description="赢单概率百分比(0-100)，需与opportunity_stage联动"
    )
    expected_close_date: Optional[date] = Field(
        default=None,
        description="预计成交日期"
    )
    actual_close_date: Optional[date] = Field(
        default=None,
        description="实际成交/关闭日期"
    )

    # ---------- B. 客户需求分析(6个) ----------
    primary_pain_point: Optional[str] = Field(
        default=None,
        description="主要痛点描述，客户最核心的业务挑战或问题"
    )
    secondary_pain_points: Optional[str] = Field(
        default=None,
        description="次要痛点，其他需要解决的问题"
    )
    current_solution: Optional[str] = Field(
        default=None,
        max_length=200,
        description="客户当前使用的解决方案或产品"
    )
    decision_criteria: Optional[str] = Field(
        default=None,
        description="决策标准，客户选择供应商的关键考量因素"
    )
    implementation_timeline: Optional[str] = Field(
        default=None,
        max_length=100,
        description="实施时间期望，如：Q3上线、3个月内完成部署"
    )
    urgency_level: Optional[Literal["low", "medium", "high", "critical"]] = Field(
        default=None,
        description="紧急程度: low-低/medium-中/high-高/critical-紧急"
    )

    # ---------- C. 竞争对手信息(5个) ----------
    main_competitor: Optional[str] = Field(
        default=None,
        max_length=100,
        description="主要竞争对手名称或产品"
    )
    competitor_advantage: Optional[str] = Field(
        default=None,
        description="竞争对手的优势分析，如价格低、品牌知名度高"
    )
    competitor_weakness: Optional[str] = Field(
        default=None,
        description="竞争对手的劣势分析，如功能不完善、服务差"
    )
    our_advantage: Optional[str] = Field(
        default=None,
        description="我方相对于竞争对手的核心优势"
    )
    competitive_strategy: Optional[str] = Field(
        default=None,
        description="针对该竞争对手的应对策略"
    )

    # ---------- D. 决策链信息(6个) ----------
    decision_process_type: Optional[Literal["single", "committee", "tender"]] = Field(
        default=None,
        description="决策类型: single-单人决策/committee-集体决策/tender-招投标"
    )
    key_decision_makers: Optional[List[DecisionMaker]] = Field(
        default=None,
        description="关键决策人列表，每项包含姓名、角色、权力级别和影响力"
    )
    economic_buyer: Optional[str] = Field(
        default=None,
        max_length=50,
        description="经济决策者姓名，拥有预算审批权的决策人"
    )
    technical_buyer: Optional[str] = Field(
        default=None,
        max_length=50,
        description="技术决策者姓名，负责技术评估和选型"
    )
    coach: Optional[str] = Field(
        default=None,
        max_length=50,
        description="内部教练姓名，可提供内部信息和帮助的人"
    )
    user_buyer: Optional[str] = Field(
        default=None,
        max_length=50,
        description="最终用户代表姓名，产品实际使用者"
    )

    # ---------- E. 商机价值分析(5个) ----------
    total_deal_value: Decimal = Field(
        default=Decimal("0.00"),
        decimal_places=2,
        max_digits=14,
        ge=Decimal("0"),
        description="商机总金额（必须>=0）"
    )
    one_time_value: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=12,
        ge=Decimal("0"),
        description="一次性收入金额，如实施费、定制开发费"
    )
    recurring_annual_value: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=12,
        ge=Decimal("0"),
        description="年度经常性收入(ARR)，如订阅费、维保费"
    )
    deal_margin_percent: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=5,
        ge=Decimal("0"),
        le=Decimal("100"),
        description="预计毛利率百分比"
    )
    customer_ltv_estimate: Optional[Decimal] = Field(
        default=None,
        decimal_places=2,
        max_digits=14,
        ge=Decimal("0"),
        description="客户终身价值(LTV)预估"
    )

    # ---------- F. 跟进记录(3个) ----------
    last_activity_date: Optional[datetime] = Field(
        default=None,
        description="最后一次跟进日期时间"
    )
    last_activity_type: Optional[Literal["call", "meeting", "email", "demo", "other"]] = Field(
        default=None,
        description="最后一次跟进类型: call-电话/meeting-会议/email-邮件/demo-演示/other-其他"
    )
    days_since_last_contact: int = Field(
        default=0,
        ge=0,
        description="距上次联系天数（自动计算或手动设置）"
    )


# ========== 创建Schema ==========

class OpportunityCreate(OpportunityEnhancedBase):
    """
    创建增强版商机的请求Schema

    必填字段:
        - opportunity_name: 商机名称（由上层传入）

    推荐填写字段（提升商机质量）:
        - total_deal_value: 商机总金额
        - opportunity_stage: 商机阶段
        - expected_close_date: 预计成交日期

    可选扩展字段（30个新字段）:

        A. 商机基本信息增强(5个):
            opportunity_code: 商机编号（可自动生成）
            opportunity_stage: 当前阶段
            win_probability: 赢单概率%
            expected_close_date: 预计成交日期
            actual_close_date: 实际成交日期

        B. 客户需求分析(6个):
            primary_pain_point: 主要痛点
            secondary_pain_points: 次要痛点
            current_solution: 当前方案
            decision_criteria: 决策标准
            implementation_timeline: 实施时间期望
            urgency_level: 紧急程度

        C. 竞争对手信息(5个):
            main_competitor: 主要竞品
            competitor_advantage: 竞品优势分析
            competitor_weakness: 竞品劣势
            our_advantage: 我方优势
            competitive_strategy: 应对策略

        D. 决策链信息(6个):
            decision_process_type: 决策类型
            key_decision_makers: 关键决策人列表
            economic_buyer: 经济决策者
            technical_buyer: 技术决策者
            coach: 内部教练
            user_buyer: 最终用户

        E. 商机价值分析(5个):
            total_deal_value: 总金额
            one_time_value: 一次性收入
            recurring_annual_value: ARR年度经常性收入
            deal_margin_percent: 毛利率%
            customer_ltv_estimate: LTV预估

        F. 跟进记录(3个):
            last_activity_date: 最后跟进时间
            last_activity_type: 最后跟进类型
            days_since_last_contact: 距上次联系天数

    自动校验功能:
        - win_probability 与 opportunity_stage 联动验证
        - total_deal_value >= 0 验证

    示例数据:
    ```json
    {
        "opportunity_name": "某集团数字化转型项目",
        "customer_id": 201,
        "opportunity_code": "OPP-20260509-001",
        "opportunity_stage": "proposal",
        "win_probability": 45,
        "expected_close_date": "2026-08-31",
        "total_deal_value": "800000.00",
        "one_time_value": "200000.00",
        "recurring_annual_value": "150000.00",
        "primary_pain_point": "现有系统数据孤岛严重，跨部门协作效率低下",
        "urgency_level": "high",
        "main_competitor": "竞品A公司",
        "decision_process_type": "committee",
        "key_decision_makers": [
            {
                "name": "张总",
                "role": "CIO",
                "power_level": "high",
                "influence": "supporter"
            },
            {
                "name": "李经理",
                "role": "采购总监",
                "power_level": "high",
                "influence": "neutral"
            }
        ],
        "economic_buyer": "张总",
        "technical_buyer": "王工",
        "last_activity_date": "2026-05-08T14:30:00",
        "last_activity_type": "meeting"
    }
    ```
    """

    @field_validator("opportunity_stage")
    @classmethod
    def check_opportunity_stage(cls, v: str) -> str:
        """验证商机阶段枚举值"""
        return validate_opportunity_stage(v)

    @field_validator("urgency_level")
    @classmethod
    def check_urgency_level(cls, v: Optional[str]) -> Optional[str]:
        """验证紧急程度枚举值"""
        return validate_urgency_level(v)

    @field_validator("decision_process_type")
    @classmethod
    def check_decision_type(cls, v: Optional[str]) -> Optional[str]:
        """验证决策类型枚举值"""
        return validate_decision_type(v)

    @field_validator("last_activity_type")
    @classmethod
    def check_activity_type(cls, v: Optional[str]) -> Optional[str]:
        """验证活动类型枚举值"""
        return validate_activity_type(v)

    @field_validator("total_deal_value")
    @classmethod
    def check_total_deal_value(cls, v: Decimal) -> Decimal:
        """验证商机总金额必须大于等于0"""
        return validate_total_deal_value(v)

    @model_validator(mode="after")
    def validate_stage_probability_consistency(self) -> "OpportunityCreate":
        """
        验证赢单概率与商机阶段的合理性

        不同阶段对应的合理概率范围:
        - initial(初始阶段):          0% - 20%
        - needs_confirmed(需求确认):   10% - 40%
        - proposal(方案报价):          25% - 60%
        - negotiation(商务谈判):      45% - 80%
        - contract(合同签订):         70% - 95%
        - closed_lost(已关闭):         0% - 5%

        如果超出范围会发出警告但不会阻止创建（允许特殊情况）
        """
        stage = self.opportunity_stage
        probability = self.win_probability

        min_prob, max_prob = STAGE_PROBABILITY_RANGE.get(stage, (0, 100))

        if probability < min_prob or probability > max_prob:
            import warnings
            warnings.warn(
                f"赢单概率({probability}%)与当前阶段({stage})不匹配，"
                f"建议范围: {min_prob}-{max_prob}%。当前值已接受但请确认。",
                UserWarning
            )

        return self

    @model_validator(mode="after")
    def validate_value_breakdown(self) -> "OpportunityCreate":
        """
        验证金额分解一致性

        一次性收入 + 年度经常性收入 应接近 总金额
        （允许一定误差，因为可能存在其他费用类型）
        """
        total = self.total_deal_value
        one_time = self.one_time_value or Decimal("0")
        recurring = self.recurring_annual_value or Decimal("0")

        if total > Decimal("0") and (one_time > Decimal("0") or recurring > Decimal("0")):
            breakdown_sum = one_time + recurring
            if breakdown_sum > total * Decimal("1.5"):
                raise ValueError(
                    f"金额分解({one_time}+{recurring}={breakdown_sum})超过总金额({total})的150%，请检查数据准确性"
                )

        return self


# ========== 更新Schema ==========

class OpportunityUpdate(CleanModel):
    """
    更新增强版商机的请求Schema

    所有字段均为可选(Optional)，支持部分更新。
    使用 exclude_unset=True 仅更新传入的字段。

    支持更新的字段:

    A. 商机基本信息增强(5个):
        opportunity_code, opportunity_stage, win_probability,
        expected_close_date, actual_close_date

    B. 客户需求分析(6个):
        primary_pain_point, secondary_pain_points, current_solution,
        decision_criteria, implementation_timeline, urgency_level

    C. 竞争对手信息(5个):
        main_competitor, competitor_advantage, competitor_weakness,
        our_advantage, competitive_strategy

    D. 决策链信息(6个):
        decision_process_type, key_decision_makers, economic_buyer,
        technical_buyer, coach, user_buyer

    E. 商机价值分析(5个):
        total_deal_value, one_time_value, recurring_annual_value,
        deal_margin_percent, customer_ltv_estimate

    F. 跟进记录(3个):
        last_activity_date, last_activity_type, days_since_last_contact

    使用示例:
    ```python
    update_data = OpportunityUpdate(
        opportunity_stage="negotiation",
        win_probability=65,
        last_activity_date=datetime.now(),
        last_activity_type="call"
    )
    ```
    """

    # A. 商机基本信息增强(5个)
    opportunity_code: Optional[str] = Field(default=None, max_length=50, description="商机编号")
    opportunity_stage: Optional[Literal["initial", "needs_confirmed", "proposal", "negotiation", "contract", "closed_lost"]] = Field(
        default=None, description="商机阶段"
    )
    win_probability: Optional[int] = Field(default=None, ge=0, le=100, description="赢单概率%")
    expected_close_date: Optional[date] = Field(default=None, description="预计成交日期")
    actual_close_date: Optional[date] = Field(default=None, description="实际成交日期")

    # B. 客户需求分析(6个)
    primary_pain_point: Optional[str] = Field(default=None, description="主要痛点")
    secondary_pain_points: Optional[str] = Field(default=None, description="次要痛点")
    current_solution: Optional[str] = Field(default=None, max_length=200, description="当前方案")
    decision_criteria: Optional[str] = Field(default=None, description="决策标准")
    implementation_timeline: Optional[str] = Field(default=None, max_length=100, description="实施时间期望")
    urgency_level: Optional[Literal["low", "medium", "high", "critical"]] = Field(
        default=None, description="紧急程度"
    )

    # C. 竞争对手信息(5个)
    main_competitor: Optional[str] = Field(default=None, max_length=100, description="主要竞品")
    competitor_advantage: Optional[str] = Field(default=None, description="竞品优势")
    competitor_weakness: Optional[str] = Field(default=None, description="竞品劣势")
    our_advantage: Optional[str] = Field(default=None, description="我方优势")
    competitive_strategy: Optional[str] = Field(default=None, description="应对策略")

    # D. 决策链信息(6个)
    decision_process_type: Optional[Literal["single", "committee", "tender"]] = Field(
        default=None, description="决策类型"
    )
    key_decision_makers: Optional[List[DecisionMaker]] = Field(
        default=None, description="关键决策人列表"
    )
    economic_buyer: Optional[str] = Field(default=None, max_length=50, description="经济决策者")
    technical_buyer: Optional[str] = Field(default=None, max_length=50, description="技术决策者")
    coach: Optional[str] = Field(default=None, max_length=50, description="内部教练")
    user_buyer: Optional[str] = Field(default=None, max_length=50, description="最终用户")

    # E. 商机价值分析(5个)
    total_deal_value: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=14, ge=Decimal("0"), description="总金额"
    )
    one_time_value: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=12, ge=Decimal("0"), description="一次性收入"
    )
    recurring_annual_value: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=12, ge=Decimal("0"), description="ARR"
    )
    deal_margin_percent: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=5, ge=Decimal("0"), le=Decimal("100"), description="毛利率%"
    )
    customer_ltv_estimate: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=14, ge=Decimal("0"), description="LTV预估"
    )

    # F. 跟进记录(3个)
    last_activity_date: Optional[datetime] = Field(default=None, description="最后跟进时间")
    last_activity_type: Optional[Literal["call", "meeting", "email", "demo", "other"]] = Field(
        default=None, description="最后跟进类型"
    )
    days_since_last_contact: Optional[int] = Field(default=None, ge=0, description="距上次联系天数")

    @field_validator("opportunity_stage")
    @classmethod
    def check_opportunity_stage(cls, v: Optional[str]) -> Optional[str]:
        """验证商机阶段枚举值"""
        if v is not None:
            return validate_opportunity_stage(v)
        return v

    @field_validator("urgency_level")
    @classmethod
    def check_urgency_level(cls, v: Optional[str]) -> Optional[str]:
        """验证紧急程度枚举值"""
        return validate_urgency_level(v)

    @field_validator("decision_process_type")
    @classmethod
    def check_decision_type(cls, v: Optional[str]) -> Optional[str]:
        """验证决策类型枚举值"""
        return validate_decision_type(v)

    @field_validator("last_activity_type")
    @classmethod
    def check_activity_type(cls, v: Optional[str]) -> Optional[str]:
        """验证活动类型枚举值"""
        return validate_activity_type(v)

    @field_validator("total_deal_value")
    @classmethod
    def check_total_deal_value(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """验证商机总金额必须大于等于0"""
        if v is not None:
            return validate_total_deal_value(v)
        return v

    @model_validator(mode="after")
    def validate_stage_probability_consistency(self) -> "OpportunityUpdate":
        """
        验证赢单概率与商机阶段的合理性（仅当两个字段都提供时验证）
        """
        if self.opportunity_stage is not None and self.win_probability is not None:
            stage = self.opportunity_stage
            probability = self.win_probability

            min_prob, max_prob = STAGE_PROBABILITY_RANGE.get(stage, (0, 100))

            if probability < min_prob or probability > max_prob:
                import warnings
                warnings.warn(
                    f"赢单概率({probability}%)与当前阶段({stage})不匹配，"
                    f"建议范围: {min_prob}-{max_prob}%。",
                    UserWarning
                )

        return self


# ========== 响应Schema ==========

class OpportunityResponse(OpportunityEnhancedBase):
    """
    增强版商机响应Schema

    用于API返回数据，包含所有字段及系统生成字段。

    字段组成:

    系统基础字段:
        id: 商机主键ID
        opportunity_name: 商机名称
        customer_id: 关联客户ID
        owner_id: 负责人ID
        status: 商机状态
        create_time: 创建时间
        update_time: 更新时间

    业务扩展字段（30个）:
        A. 商机基本信息增强(5个): opportunity_code, opportunity_stage, win_probability,
           expected_close_date, actual_close_date
        B. 客户需求分析(6个): primary_pain_point, secondary_pain_points, current_solution,
           decision_criteria, implementation_timeline, urgency_level
        C. 竞争对手信息(5个): main_competitor, competitor_advantage, competitor_weakness,
           our_advantage, competitive_strategy
        D. 决策链信息(6个): decision_process_type, key_decision_makers, economic_buyer,
           technical_buyer, coach, user_buyer
        E. 商机价值分析(5个): total_deal_value, one_time_value, recurring_annual_value,
           deal_margin_percent, customer_ltv_estimate
        F. 跟进记录(3个): last_activity_date, last_activity_type, days_since_last_contact
    """

    id: int = Field(..., description="商机主键ID")
    opportunity_name: str = Field(..., description="商机名称")
    customer_id: int = Field(..., description="关联客户ID")
    owner_id: Optional[int] = Field(default=None, description="负责人ID")
    status: Optional[int] = Field(default=None, description="商机状态 0-新建 1-跟进中 2-已成交 3-已关闭")
    create_time: Optional[datetime] = Field(default=None, description="创建时间")
    update_time: Optional[datetime] = Field(default=None, description="更新时间")

    model_config = ConfigDict(from_attributes=True, extra='ignore')


# ========== 辅助函数 ==========

def build_opportunity_response(opportunity_db_obj, calculate_derived: bool = True) -> dict:
    """
    从数据库对象构建增强版响应字典

    参数:
        opportunity_db_obj: SQLAlchemy Opportunity模型实例
        calculate_derived: 是否计算衍生字段

    返回:
        包含所有字段的字典，可用于API响应
    """
    data = opportunity_db_obj.to_dict()

    if calculate_derived:
        from datetime import date as date_type
        now = date_type.today()

        if data.get("last_activity_date"):
            last_act = data["last_activity_date"]
            if isinstance(last_act, str):
                from datetime import datetime as dt
                last_act_dt = dt.fromisoformat(last_act)
                data["days_since_last_contact"] = (now - last_act_dt.date()).days
            elif hasattr(last_act, "date"):
                data["days_since_last_contact"] = (now - last_act.date()).days

        if data.get("actual_close_date") and data.get("create_time"):
            create_dt = data["create_time"]
            actual_close = data["actual_close_date"]

            if isinstance(create_dt, str):
                from datetime import datetime as dt
                create_dt = dt.fromisoformat(create_dt).date()
            elif hasattr(create_dt, "date"):
                create_dt = create_dt.date()

            if isinstance(actual_close, str):
                from datetime import datetime as dt
                actual_close = dt.fromisoformat(actual_close).date()
            elif hasattr(actual_close, "date"):
                actual_close = actual_close.date()

            data["deal_cycle_days"] = (actual_close - create_dt).days

    return data


# ========== 示例数据 ==========

def example_opportunity_create() -> dict:
    """示例：创建一份完整的商机数据"""
    return {
        "opportunity_code": "OPP-20260509-001",
        "opportunity_stage": "proposal",
        "win_probability": 45,
        "expected_close_date": "2026-08-31",
        "primary_pain_point": "现有系统数据孤岛严重，跨部门协作效率低下，导致决策周期延长30%",
        "secondary_pain_points": "报表生成依赖人工汇总，每月耗费约80工时；移动端办公支持不足",
        "current_solution": "使用Excel+本地文件服务器进行数据管理",
        "decision_criteria": "系统稳定性 > 功能完整性 > 价格 > 售后服务 > 品牌知名度",
        "implementation_timeline": "Q3完成部署，9月底正式上线",
        "urgency_level": "high",
        "main_competitor": "竞品A公司CRM系统",
        "competitor_advantage": "价格较低，市场占有率较高，品牌知名度好",
        "competitor_weakness": "定制化能力弱，大客户支持不足，二次开发成本高",
        "our_advantage": "深度行业经验，灵活的定制化能力，7x24小时专属客服",
        "competitive_strategy": "强调行业解决方案差异化，提供POC测试证明可行性",
        "decision_process_type": "committee",
        "key_decision_makers": [
            {
                "name": "张明远",
                "role": "CIO/信息总监",
                "power_level": "high",
                "influence": "supporter"
            },
            {
                "name": "李晓华",
                "role": "采购总监",
                "power_level": "high",
                "influence": "neutral"
            },
            {
                "name": "王建国",
                "role": "IT经理",
                "power_level": "medium",
                "influence": "supporter"
            }
        ],
        "economic_buyer": "张明远",
        "technical_buyer": "王建国",
        "coach": "陈思雨",
        "user_buyer": "刘芳",
        "total_deal_value": "850000.00",
        "one_time_value": "250000.00",
        "recurring_annual_value": "120000.00",
        "deal_margin_percent": "35.00",
        "customer_ltv_estimate": "1800000.00",
        "last_activity_date": "2026-05-08T14:30:00",
        "last_activity_type": "meeting",
        "days_since_last_contact": 1
    }


def example_opportunity_response() -> dict:
    """示例：经过完整处理后的响应数据"""
    return {
        "id": 1,
        "opportunity_name": "某集团数字化转型项目",
        "customer_id": 201,
        "owner_id": 3,
        "status": 1,
        "opportunity_code": "OPP-20260509-001",
        "opportunity_stage": "proposal",
        "win_probability": 45,
        "expected_close_date": "2026-08-31",
        "actual_close_date": None,
        "primary_pain_point": "现有系统数据孤岛严重，跨部门协作效率低下，导致决策周期延长30%",
        "secondary_pain_points": "报表生成依赖人工汇总，每月耗费约80工时；移动端办公支持不足",
        "current_solution": "使用Excel+本地文件服务器进行数据管理",
        "decision_criteria": "系统稳定性 > 功能完整性 > 价格 > 售后服务 > 品牌知名度",
        "implementation_timeline": "Q3完成部署，9月底正式上线",
        "urgency_level": "high",
        "main_competitor": "竞品A公司CRM系统",
        "competitor_advantage": "价格较低，市场占有率较高，品牌知名度好",
        "competitor_weakness": "定制化能力弱，大客户支持不足，二次开发成本高",
        "our_advantage": "深度行业经验，灵活的定制化能力，7x24小时专属客服",
        "competitive_strategy": "强调行业解决方案差异化，提供POC测试证明可行性",
        "decision_process_type": "committee",
        "key_decision_makers": [
            {
                "name": "张明远",
                "role": "CIO/信息总监",
                "power_level": "high",
                "influence": "supporter"
            },
            {
                "name": "李晓华",
                "role": "采购总监",
                "power_level": "high",
                "influence": "neutral"
            },
            {
                "name": "王建国",
                "role": "IT经理",
                "power_level": "medium",
                "influence": "supporter"
            }
        ],
        "economic_buyer": "张明远",
        "technical_buyer": "王建国",
        "coach": "陈思雨",
        "user_buyer": "刘芳",
        "total_deal_value": "850000.00",
        "one_time_value": "250000.00",
        "recurring_annual_value": "120000.00",
        "deal_margin_percent": "35.00",
        "customer_ltv_estimate": "1800000.00",
        "last_activity_date": "2026-05-08T14:30:00",
        "last_activity_type": "meeting",
        "days_since_last_contact": 1,
        "create_time": "2026-05-01T09:00:00",
        "update_time": "2026-05-08T14:30:00"
    }


if __name__ == "__main__":
    from json import dumps

    print("=" * 70)
    print("商机管理增强Schema - 字段统计")
    print("=" * 70)
    print(f"  A. 商机基本信息增强: 5个字段")
    print(f"  B. 客户需求分析:     6个字段")
    print(f"  C. 竞争对手信息:     5个字段")
    print(f"  D. 决策链信息:       6个字段")
    print(f"  E. 商机价值分析:     5个字段")
    print(f"  F. 跟进记录:         3个字段")
    print(f"  {'─' * 50}")
    print(f"  总计:               30个业务字段")
    print(f"  嵌套模型:           DecisionMaker(4个字段)")
    print()

    print("=" * 70)
    print("示例1: OpportunityCreate 输入数据")
    print("=" * 70)
    create_data = example_opportunity_create()
    print(dumps(create_data, indent=2, ensure_ascii=False))

    print("\n" + "=" * 70)
    print("示例2: Schema验证与联动校验演示")
    print("=" * 70)
    try:
        instance = OpportunityCreate(**create_data)
        result = instance.model_dump(mode='json')
        print("✓ 数据验证通过！")
        print(f"\n关键字段值:")
        print(f"  商机编号:      {result['opportunity_code']}")
        print(f"  商机阶段:      {result['opportunity_stage']}")
        print(f"  赢单概率:      {result['win_probability']}%")
        print(f"  总金额:        ¥{result['total_deal_value']}")
        print(f"  紧急程度:      {result['urgency_level']}")
        print(f"  决策人数:      {len(result['key_decision_makers'])}人")
        print(f"  最后跟进:      {result['last_activity_type']} @ {result['last_activity_date']}")
    except Exception as e:
        print(f"✗ 验证失败: {e}")

    print("\n" + "-" * 50)
    print("阶段-概率联动规则:")
    for stage, (min_p, max_p) in STAGE_PROBABILITY_RANGE.items():
        print(f"  {stage:20s}: {min_p:3d}% - {max_p:3d}%")

    print("\n" + "=" * 70)
    print("示例3: OpportunityResponse 完整输出")
    print("=" * 70)
    response_data = example_opportunity_response()
    print(dumps(response_data, indent=2, ensure_ascii=False))
