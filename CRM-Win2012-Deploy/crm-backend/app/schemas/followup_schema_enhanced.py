"""
回访跟进增强版 Schema 定义模块

本模块为回访跟进(FollowUp)提供企业级专业字段体系，
覆盖基本信息、客户反馈、问题需求、客户行为、后续行动和内部分析六大维度。

模块功能:
    - FollowUpCreateEnhanced: 创建回访请求Schema（必填 + 推荐字段）
    - FollowUpUpdateEnhanced: 更新回访请求Schema（所有字段可选）
    - FollowUpResponseEnhanced: 回访响应Schema（含计算字段）

新增字段统计（30个）:
    A. 回访基本信息增强(5个): followup_code, followup_type, followup_method,
       followup_purpose, is_planned
    B. 客户反馈收集(8个): overall_satisfaction, product_quality_score,
       service_attitude_score, response_speed_score, value_for_money_score,
       professionalism_score, nps_score, nps_category
    C. 问题与需求(6个): issues_reported, issue_severity, issue_category,
       issue_resolution_status, feature_requests, new_requirements
    D. 客户行为数据(5个): product_usage_frequency, last_login_date,
       active_features_used, churn_risk_indicators, upsell_crosssell_opportunity
    E. 后续行动(4个): action_items, next_followup_plan, followup_outcome,
       conversion_potential
    F. 内部分析(2个): internal_notes, health_score_impact

使用示例:
    >>> from app.schemas.followup_schema_enhanced import FollowUpCreateEnhanced
    >>> data = {
    ...     "customer_id": 101,
    ...     "followup_type": "after_sales",
    ...     "followup_method": "phone",
    ...     "overall_satisfaction": 8,
    ... }
    >>> followup = FollowUpCreateEnhanced(**data)

版本信息:
    - 创建日期: 2026-05-09
    - 兼容性: 向后兼容原有 FollowUpCreate/FollowUpUpdate Schema
"""

from datetime import date, datetime
from typing import Optional, List, Dict, Literal
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict

from app.schemas import CleanModel


# ========== 嵌套模型定义 ==========

class ActionItem(BaseModel):
    """后续行动项 - 描述待办任务的详细信息"""
    task: str = Field(..., max_length=200, description="任务描述")
    priority: Optional[Literal["high", "medium", "low"]] = Field(
        default="medium",
        description="优先级: high-高/medium-中/low-低"
    )
    due_date: Optional[date] = Field(default=None, description="截止日期")
    assigned_to: Optional[str] = Field(default=None, max_length=100, description="负责人")


class ChurnRiskIndicator(BaseModel):
    """流失风险指标 - 用于标识客户流失风险的具体信号"""
    indicator_type: str = Field(
        ...,
        max_length=50,
        description="指标类型: usage_decline/support_tickets/price_complaint/payment_delay/competitor_mention"
    )
    severity: Literal["low", "medium", "high"] = Field(
        default="medium",
        description="严重程度"
    )
    description: Optional[str] = Field(default=None, max_length=500, description="详细描述")
    detected_date: Optional[date] = Field(default=None, description="检测日期")


# ========== 常量定义 ==========

VALID_FOLLOWUP_TYPES = (
    "routine",
    "after_sales",
    "complaint",
    "satisfaction_survey",
    "tech_support",
    "holiday_greeting"
)
VALID_FOLLOWUP_METHODS = ("phone", "visit", "video", "wechat", "email", "wework")
VALID_ISSUE_SEVERITIES = ("minor", "moderate", "severe", "critical")
VALID_ISSUE_CATEGORIES = ("产品缺陷", "服务问题", "功能请求", "价格投诉", "其他")
VALID_RESOLUTION_STATUSES = ("pending", "in_progress", "resolved", "escalated", "closed")
VALID_USAGE_FREQUENCIES = ("high", "medium", "low", "inactive")
VALID_OUTCOMES = ("success", "follow_up_needed", "no_response", "declined", "escalated")
VALID_CONVERSION_POTENTIALS = ("high", "medium", "low", "none")
VALID_NPS_CATEGORIES = ("promoter", "passive", "detractor")


# ========== 验证工具函数 ==========

def validate_satisfaction_score(v: Optional[int]) -> Optional[int]:
    """验证满意度评分范围：1-10"""
    if v is not None and (v < 1 or v > 10):
        raise ValueError(f"满意度评分必须在1-10范围内，当前值: {v}")
    return v


def validate_nps_score(v: Optional[int]) -> Optional[int]:
    """验证NPS评分范围：-100到+100"""
    if v is not None and (v < -100 or v > 100):
        raise ValueError(f"NPS评分必须在-100到+100范围内，当前值: {v}")
    return v


def validate_followup_type_value(v: Optional[str]) -> Optional[str]:
    """验证回访类型枚举值"""
    if v is not None and v not in VALID_FOLLOWUP_TYPES:
        raise ValueError(
            f"回访类型必须是以下值之一: {', '.join(VALID_FOLLOWUP_TYPES)}"
        )
    return v


def validate_followup_method_value(v: Optional[str]) -> Optional[str]:
    """验证回访方式枚举值"""
    if v is not None and v not in VALID_FOLLOWUP_METHODS:
        raise ValueError(
            f"回访方式必须是以下值之一: {', '.join(VALID_FOLLOWUP_METHODS)}"
        )
    return v


def validate_issue_severity_value(v: Optional[str]) -> Optional[str]:
    """验证问题严重程度枚举值"""
    if v is not None and v not in VALID_ISSUE_SEVERITIES:
        raise ValueError(
            f"问题严重程度必须是以下值之一: {', '.join(VALID_ISSUE_SEVERITIES)}"
        )
    return v


def validate_issue_category_value(v: Optional[str]) -> Optional[str]:
    """验证问题类别枚举值"""
    if v is not None and v not in VALID_ISSUE_CATEGORIES:
        raise ValueError(
            f"问题类别必须是以下值之一: {', '.join(VALID_ISSUE_CATEGORIES)}"
        )
    return v


def validate_resolution_status_value(v: Optional[str]) -> Optional[str]:
    """验证问题解决状态枚举值"""
    if v is not None and v not in VALID_RESOLUTION_STATUSES:
        raise ValueError(
            f"问题解决状态必须是以下值之一: {', '.join(VALID_RESOLUTION_STATUSES)}"
        )
    return v


def validate_usage_frequency_value(v: Optional[str]) -> Optional[str]:
    """验证产品使用频率枚举值"""
    if v is not None and v not in VALID_USAGE_FREQUENCIES:
        raise ValueError(
            f"产品使用频率必须是以下值之一: {', '.join(VALID_USAGE_FREQUENCIES)}"
        )
    return v


def validate_outcome_value(v: Optional[str]) -> Optional[str]:
    """验证回访结果枚举值"""
    if v is not None and v not in VALID_OUTCOMES:
        raise ValueError(
            f"回访结果必须是以下值之一: {', '.join(VALID_OUTCOMES)}"
        )
    return v


def validate_conversion_potential_value(v: Optional[str]) -> Optional[str]:
    """验证转化潜力枚举值"""
    if v is not None and v not in VALID_CONVERSION_POTENTIALS:
        raise ValueError(
            f"转化潜力必须是以下值之一: {', '.join(VALID_CONVERSION_POTENTIALS)}"
        )
    return v


def calculate_nps_category(nps_score: Optional[int]) -> Optional[str]:
    """
    根据NPS评分自动计算NPS分类

    规则:
        - 推荐者(Promoter): 9-10分或NPS >= 70
        - 被动者(Passive): 7-8分或NPS 0-69
        - 贬损者(Detractor): 1-6分或NPS < 0
    """
    if nps_score is None:
        return None
    if nps_score >= 70:
        return "promoter"
    elif nps_score >= 0:
        return "passive"
    else:
        return "detractor"


# ========== 字段定义常量（30个扩展字段）==========

# A. 回访基本信息增强(5个)
BASIC_INFO_FIELDS = {
    "followup_code": (Optional[str], Field(None, max_length=50, description="回访编号，格式: FU-YYYYMMDD-NNN")),
    "followup_type": (Optional[str], Field(None, max_length=30, description="回访类型")),
    "followup_method": (Optional[str], Field(None, max_length=20, description="回访方式")),
    "followup_purpose": (Optional[str], Field(None, max_length=100, description="回访目的")),
    "is_planned": (bool, Field(False, description="是否为计划内回访")),
}

# B. 客户反馈收集(8个)
FEEDBACK_FIELDS = {
    "overall_satisfaction": (Optional[int], Field(None, ge=1, le=10, description="总体满意度评分(1-10)")),
    "product_quality_score": (Optional[int], Field(None, ge=1, le=10, description="产品质量评分(1-10)")),
    "service_attitude_score": (Optional[int], Field(None, ge=1, le=10, description="服务态度评分(1-10)")),
    "response_speed_score": (Optional[int], Field(None, ge=1, le=10, description="响应速度评分(1-10)")),
    "value_for_money_score": (Optional[int], Field(None, ge=1, le=10, description="性价比评分(1-10)")),
    "professionalism_score": (Optional[int], Field(None, ge=1, le=10, description="专业度评分(1-10)")),
    "nps_score": (Optional[int], Field(None, ge=-100, le=100, description="净推荐值NPS(-100到+100)")),
    "nps_category": (Optional[str], Field(None, max_length=20, description="NPS分类: promoter/passive/detractor")),
}

# C. 问题与需求(6个)
ISSUE_REQUIREMENT_FIELDS = {
    "issues_reported": (Optional[str], Field(None, description="报告的问题详情")),
    "issue_severity": (Optional[str], Field(None, max_length=20, description="问题严重程度")),
    "issue_category": (Optional[str], Field(None, max_length=30, description="问题类别")),
    "issue_resolution_status": (Optional[str], Field(None, max_length=20, description="问题解决状态")),
    "feature_requests": (Optional[str], Field(None, description="功能请求列表")),
    "new_requirements": (Optional[str], Field(None, description="新需求记录")),
}

# D. 客户行为数据(5个)
BEHAVIOR_DATA_FIELDS = {
    "product_usage_frequency": (Optional[str], Field(None, max_length=20, description="产品使用频率")),
    "last_login_date": (Optional[date], Field(None, description="最后登录日期")),
    "active_features_used": (Optional[List[str]], Field(None, description="正在使用的功能列表")),
    "churn_risk_indicators": (Optional[List[ChurnRiskIndicator]], Field(None, description="流失风险指标列表")),
    "upsell_crosssell_opportunity": (Optional[str], Field(None, description="增购/交叉销售机会")),
}

# E. 后续行动(4个)
ACTION_FIELDS = {
    "action_items": (Optional[List[ActionItem]], Field(None, description="待办行动项列表")),
    "next_followup_plan": (Optional[str], Field(None, description="下次回访计划")),
    "followup_outcome": (Optional[str], Field(None, max_length=20, description="本次回访结果")),
    "conversion_potential": (Optional[str], Field(None, max_length=20, description="转化潜力评估")),
}

# F. 内部分析(2个)
INTERNAL_ANALYSIS_FIELDS = {
    "internal_notes": (Optional[str], Field(None, description="内部备注/分析笔记")),
    "health_score_impact": (int, Field(0, description="对健康度分数的影响(+/-)")),
}

# 所有扩展字段合并
ALL_ENHANCED_FIELDS = {}
ALL_ENHANCED_FIELDS.update(BASIC_INFO_FIELDS)
ALL_ENHANCED_FIELDS.update(FEEDBACK_FIELDS)
ALL_ENHANCED_FIELDS.update(ISSUE_REQUIREMENT_FIELDS)
ALL_ENHANCED_FIELDS.update(BEHAVIOR_DATA_FIELDS)
ALL_ENHANCED_FIELDS.update(ACTION_FIELDS)
ALL_ENHANCED_FIELDS.update(INTERNAL_ANALYSIS_FIELDS)


# ========== 创建回访 Schema ==========

class FollowUpCreateEnhanced(CleanModel):
    """
    创建增强版回访的请求Schema

    必填字段:
        - customer_id: 关联客户ID（必填）

    可选扩展字段（30个新字段）:

        A. 回访基本信息增强(5个):
            followup_code: 回访编号（格式: FU-YYYYMMDD-NNN）
            followup_type: 回访类型（常规/售后/投诉/满意度调查/技术支持/节日问候）
            followup_method: 回访方式（电话/拜访/视频/微信/邮件/企微）
            followup_purpose: 回访目的
            is_planned: 是否为计划内回访

        B. 客户反馈收集(8个):
            overall_satisfaction: 总体满意度评分（1-10）
            product_quality_score: 产品质量评分（1-10）
            service_attitude_score: 服务态度评分（1-10）
            response_speed_score: 响应速度评分（1-10）
            value_for_money_score: 性价比评分（1-10）
            professionalism_score: 专业度评分（1-10）
            nps_score: 净推荐值NPS（-100到+100）
            nps_category: NPS分类（推荐者/被动者/贬损者，可自动计算）

        C. 问题与需求(6个):
            issues_reported: 报告的问题详情
            issue_severity: 问题严重程度（轻微/中等/严重/紧急）
            issue_category: 问题类别（产品缺陷/服务问题/功能请求/价格投诉/其他）
            issue_resolution_status: 解决状态（待处理/进行中/已解决/已升级/已关闭）
            feature_requests: 功能请求列表
            new_requirements: 新需求记录

        D. 客户行为数据(5个):
            product_usage_frequency: 产品使用频率（高/中/低/不活跃）
            last_login_date: 最后登录日期
            active_features_used: 正在使用的功能列表
            churn_risk_indicators: 流失风险指标列表
            upsell_crosssell_opportunity: 增购/交叉销售机会

        E. 后续行动(4个):
            action_items: 待办行动项列表
            next_followup_plan: 下次回访计划
            followup_outcome: 本次回访结果（成功/需跟进/无回应/拒绝/已升级）
            conversion_potential: 转化潜力评估（高/中/低/无）

        F. 内部分析(2个):
            internal_notes: 内部备注/分析笔记
            health_score_impact: 对健康度分数的影响（正负数）

    自动计算功能:
        - 当设置了nps_score时，自动计算并设置nps_category

    示例数据:
    ```json
    {
        "customer_id": 101,
        "contract_id": 55,
        "followup_code": "FU-20260509-001",
        "followup_type": "after_sales",
        "followup_method": "phone",
        "followup_purpose": "了解产品使用情况和满意度",
        "is_planned": true,
        "overall_satisfaction": 8,
        "product_quality_score": 9,
        "service_attitude_score": 7,
        "response_speed_score": 8,
        "value_for_money_score": 7,
        "professionalism_score": 9,
        "nps_score": 75,
        "issues_reported": "系统偶尔出现卡顿现象",
        "issue_severity": "moderate",
        "issue_category": "产品缺陷",
        "issue_resolution_status": "in_progress",
        "feature_requests": "希望增加批量导出功能",
        "product_usage_frequency": "high",
        "action_items": [
            {
                "task": "跟进系统优化进度",
                "priority": "high",
                "due_date": "2026-05-16",
                "assigned_to": "技术支持组"
            }
        ],
        "next_followup_plan": "两周后再次确认问题修复情况",
        "followup_outcome": "follow_up_needed",
        "conversion_potential": "high",
        "internal_notes": "客户整体满意，主要关注性能问题",
        "health_score_impact": 5
    }
    ```
    """

    # ===== 必填字段 =====
    customer_id: int = Field(
        ...,
        description="关联客户ID（必填）",
        examples=[101]
    )

    # ===== 原有可选字段 =====
    contract_id: Optional[int] = Field(None, description="关联合同ID")
    follow_type: Optional[str] = Field(None, max_length=50, description="跟进类型（原字段）")
    follow_time: Optional[str] = Field(None, description="跟进时间（原字段）")
    content: Optional[str] = Field(None, description="跟进内容（原字段）")
    feedback: Optional[str] = Field(None, description="客户反馈（原字段）")
    next_follow_time: Optional[str] = Field(None, description="下次跟进时间（原字段）")
    satisfaction: Optional[int] = Field(None, description="满意度（原字段）")
    problem: Optional[str] = Field(None, description="问题描述（原字段）")
    resolution: Optional[str] = Field(None, description="解决方案（原字段）")

    # ===== 扩展字段：A. 回访基本信息增强(5个) =====
    followup_code: Optional[str] = Field(
        None,
        max_length=50,
        description="回访编号，自动生成格式: FU-YYYYMMDD-NNN",
        examples=["FU-20260509-001"]
    )
    followup_type: Optional[Literal["routine", "after_sales", "complaint", "satisfaction_survey", "tech_support", "holiday_greeting"]] = Field(
        None,
        description="回访类型: routine-常规回访/after_sales-售后回访/complaint-投诉处理/satisfaction_survey-满意度调查/tech_support-技术支持/holiday_greeting-节日问候"
    )
    followup_method: Optional[Literal["phone", "visit", "video", "wechat", "email", "wework"]] = Field(
        None,
        description="回访方式: phone-电话/visit-上门拜访/video-视频/wechat-微信/email-邮件/wework-企微"
    )
    followup_purpose: Optional[str] = Field(
        None,
        max_length=100,
        description="回访目的说明"
    )
    is_planned: bool = Field(
        False,
        description="是否为计划内的回访（默认False表示临时回访）"
    )

    # ===== 扩展字段：B. 客户反馈收集(8个) =====
    overall_satisfaction: Optional[int] = Field(
        None,
        ge=1,
        le=10,
        description="总体满意度评分（1-10分，10分为最高）"
    )
    product_quality_score: Optional[int] = Field(
        None,
        ge=1,
        le=10,
        description="产品质量评分（1-10分）"
    )
    service_attitude_score: Optional[int] = Field(
        None,
        ge=1,
        le=10,
        description="服务态度评分（1-10分）"
    )
    response_speed_score: Optional[int] = Field(
        None,
        ge=1,
        le=10,
        description="响应速度评分（1-10分）"
    )
    value_for_money_score: Optional[int] = Field(
        None,
        ge=1,
        le=10,
        description="性价比评分（1-10分）"
    )
    professionalism_score: Optional[int] = Field(
        None,
        ge=1,
        le=10,
        description="专业度评分（1-10分）"
    )
    nps_score: Optional[int] = Field(
        None,
        ge=-100,
        le=100,
        description="净推荐值NPS（-100到+100）"
    )
    nps_category: Optional[Literal["promoter", "passive", "detractor"]] = Field(
        None,
        description="NPS分类: promoter-推荐者/passive-被动者/detractor-贬损者（可根据nps_score自动计算）"
    )

    # ===== 扩展字段：C. 问题与需求(6个) =====
    issues_reported: Optional[str] = Field(
        None,
        description="客户报告的问题详细描述"
    )
    issue_severity: Optional[Literal["minor", "moderate", "severe", "critical"]] = Field(
        None,
        description="问题严重程度: minor-轻微/moderate-中等/severe-严重/critical-紧急"
    )
    issue_category: Optional[str] = Field(
        None,
        max_length=30,
        description="问题类别: 产品缺陷/服务问题/功能请求/价格投诉/其他"
    )
    issue_resolution_status: Optional[Literal["pending", "in_progress", "resolved", "escalated", "closed"]] = Field(
        None,
        description="问题解决状态: pending-待处理/in_progress-进行中/resolved-已解决/escalated-已升级/closed-已关闭"
    )
    feature_requests: Optional[str] = Field(
        None,
        description="客户提出的功能需求列表"
    )
    new_requirements: Optional[str] = Field(
        None,
        description="新发现的业务需求记录"
    )

    # ===== 扩展字段：D. 客户行为数据(5个) =====
    product_usage_frequency: Optional[Literal["high", "medium", "low", "inactive"]] = Field(
        None,
        description="产品使用频率: high-高频/medium-中频/low-低频/inactive-不活跃"
    )
    last_login_date: Optional[date] = Field(
        None,
        description="客户最后登录产品的日期"
    )
    active_features_used: Optional[List[str]] = Field(
        None,
        description="客户正在积极使用的功能模块名称列表"
    )
    churn_risk_indicators: Optional[List[ChurnRiskIndicator]] = Field(
        None,
        description="流失风险指标列表，每个指标包含类型/严重程度/描述等"
    )
    upsell_crosssell_opportunity: Optional[str] = Field(
        None,
        description="增购或交叉销售机会描述"
    )

    # ===== 扩展字段：E. 后续行动(4个) =====
    action_items: Optional[List[ActionItem]] = Field(
        None,
        description="待办行动项列表，每项包含任务/优先级/截止日期/负责人"
    )
    next_followup_plan: Optional[str] = Field(
        None,
        description="下次回访计划和安排"
    )
    followup_outcome: Optional[Literal["success", "follow_up_needed", "no_response", "declined", "escalated"]] = Field(
        None,
        description="本次回访结果: success-成功/follow_up_needed-需跟进/no_response-无回应/declined-拒绝/escalated-已升级"
    )
    conversion_potential: Optional[Literal["high", "medium", "low", "none"]] = Field(
        None,
        description="转化潜力评估: high-高/medium-中/low-低/none-无"
    )

    # ===== 扩展字段：F. 内部分析(2个) =====
    internal_notes: Optional[str] = Field(
        None,
        description="内部备注和分析笔记，不向客户展示"
    )
    health_score_impact: int = Field(
        0,
        description="本次回访对客户健康度分数的影响（正值提升，负值降低）"
    )

    # ===== 字段验证器 =====

    @field_validator("overall_satisfaction")
    @classmethod
    def check_overall_satisfaction(cls, v: Optional[int]) -> Optional[int]:
        """验证总体满意度评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("product_quality_score")
    @classmethod
    def check_product_quality_score(cls, v: Optional[int]) -> Optional[int]:
        """验证产品质量评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("service_attitude_score")
    @classmethod
    def check_service_attitude_score(cls, v: Optional[int]) -> Optional[int]:
        """验证服务态度评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("response_speed_score")
    @classmethod
    def check_response_speed_score(cls, v: Optional[int]) -> Optional[int]:
        """验证响应速度评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("value_for_money_score")
    @classmethod
    def check_value_for_money_score(cls, v: Optional[int]) -> Optional[int]:
        """验证性价比评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("professionalism_score")
    @classmethod
    def check_professionalism_score(cls, v: Optional[int]) -> Optional[int]:
        """验证专业度评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("nps_score")
    @classmethod
    def check_nps_score(cls, v: Optional[int]) -> Optional[int]:
        """验证NPS评分范围"""
        return validate_nps_score(v)

    @field_validator("followup_type")
    @classmethod
    def check_followup_type(cls, v: Optional[str]) -> Optional[str]:
        """验证回访类型枚举值"""
        return validate_followup_type_value(v)

    @field_validator("followup_method")
    @classmethod
    def check_followup_method(cls, v: Optional[str]) -> Optional[str]:
        """验证回访方式枚举值"""
        return validate_followup_method_value(v)

    @field_validator("issue_severity")
    @classmethod
    def check_issue_severity(cls, v: Optional[str]) -> Optional[str]:
        """验证问题严重程度枚举值"""
        return validate_issue_severity_value(v)

    @field_validator("issue_category")
    @classmethod
    def check_issue_category(cls, v: Optional[str]) -> Optional[str]:
        """验证问题类别枚举值"""
        return validate_issue_category_value(v)

    @field_validator("issue_resolution_status")
    @classmethod
    def check_issue_resolution_status(cls, v: Optional[str]) -> Optional[str]:
        """验证问题解决状态枚举值"""
        return validate_resolution_status_value(v)

    @field_validator("product_usage_frequency")
    @classmethod
    def check_product_usage_frequency(cls, v: Optional[str]) -> Optional[str]:
        """验证产品使用频率枚举值"""
        return validate_usage_frequency_value(v)

    @field_validator("followup_outcome")
    @classmethod
    def check_followup_outcome(cls, v: Optional[str]) -> Optional[str]:
        """验证回访结果枚举值"""
        return validate_outcome_value(v)

    @field_validator("conversion_potential")
    @classmethod
    def check_conversion_potential(cls, v: Optional[str]) -> Optional[str]:
        """验证转化潜力枚举值"""
        return validate_conversion_potential_value(v)

    # ===== 模型验证器 =====

    @model_validator(mode="after")
    def auto_calculate_nps_category(self) -> "FollowUpCreateEnhanced":
        """
        根据NPS评分自动计算NPS分类

        计算规则:
            - NPS >= 70: promoter（推荐者）
            - 0 <= NPS < 70: passive（被动者）
            - NPS < 0: detractor（贬损者）

        仅在nps_category未手动设置时自动计算
        """
        if self.nps_score is not None and self.nps_category is None:
            self.nps_category = calculate_nps_category(self.nps_score)
        return self


# ========== 更新回访 Schema ==========

class FollowUpUpdateEnhanced(CleanModel):
    """
    更新增强版回访的请求Schema

    所有字段均为可选(Optional)，支持部分更新。
    使用 exclude_unset=True 仅更新传入的字段。

    支持更新的字段:

    原有字段(10个):
        contract_id, follow_type, follow_time, content, feedback,
        next_follow_time, satisfaction, problem, resolution, status

    新增扩展字段（30个）:
        A. 回访基本信息增强(5个): followup_code, followup_type, followup_method,
          followup_purpose, is_planned
        B. 客户反馈收集(8个): overall_satisfaction, product_quality_score,
          service_attitude_score, response_speed_score, value_for_money_score,
          professionalism_score, nps_score, nps_category
        C. 问题与需求(6个): issues_reported, issue_severity, issue_category,
          issue_resolution_status, feature_requests, new_requirements
        D. 客户行为数据(5个): product_usage_frequency, last_login_date,
          active_features_used, churn_risk_indicators, upsell_crosssell_opportunity
        E. 后续行动(4个): action_items, next_followup_plan, followup_outcome,
          conversion_potential
        F. 内部分析(2个): internal_notes, health_score_impact

    使用示例:
    ```python
    update_data = FollowUpUpdateEnhanced(
        overall_satisfaction=9,
        nps_score=85,
        followup_outcome="success",
        health_score_impact=10
    )
    ```
    """

    # ===== 原有字段（全部可选）=====
    contract_id: Optional[int] = Field(None, description="关联合同ID")
    follow_type: Optional[str] = Field(None, max_length=50, description="跟进类型")
    follow_time: Optional[str] = Field(None, description="跟进时间")
    content: Optional[str] = Field(None, description="跟进内容")
    feedback: Optional[str] = Field(None, description="客户反馈")
    next_follow_time: Optional[str] = Field(None, description="下次跟进时间")
    satisfaction: Optional[int] = Field(None, description="满意度")
    problem: Optional[str] = Field(None, description="问题描述")
    resolution: Optional[str] = Field(None, description="解决方案")
    status: Optional[int] = Field(None, description="状态")

    # ===== 扩展字段：A. 回访基本信息增强(5个) =====
    followup_code: Optional[str] = Field(None, max_length=50, description="回访编号")
    followup_type: Optional[Literal["routine", "after_sales", "complaint", "satisfaction_survey", "tech_support", "holiday_greeting"]] = None
    followup_method: Optional[Literal["phone", "visit", "video", "wechat", "email", "wework"]] = None
    followup_purpose: Optional[str] = Field(None, max_length=100, description="回访目的")
    is_planned: Optional[bool] = Field(None, description="是否计划内回访")

    # ===== 扩展字段：B. 客户反馈收集(8个) =====
    overall_satisfaction: Optional[int] = Field(None, ge=1, le=10, description="总体满意度")
    product_quality_score: Optional[int] = Field(None, ge=1, le=10, description="产品质量评分")
    service_attitude_score: Optional[int] = Field(None, ge=1, le=10, description="服务态度评分")
    response_speed_score: Optional[int] = Field(None, ge=1, le=10, description="响应速度评分")
    value_for_money_score: Optional[int] = Field(None, ge=1, le=10, description="性价比评分")
    professionalism_score: Optional[int] = Field(None, ge=1, le=10, description="专业度评分")
    nps_score: Optional[int] = Field(None, ge=-100, le=100, description="净推荐值NPS")
    nps_category: Optional[Literal["promoter", "passive", "detractor"]] = None

    # ===== 扩展字段：C. 问题与需求(6个) =====
    issues_reported: Optional[str] = Field(None, description="报告的问题")
    issue_severity: Optional[Literal["minor", "moderate", "severe", "critical"]] = None
    issue_category: Optional[str] = Field(None, max_length=30, description="问题类别")
    issue_resolution_status: Optional[Literal["pending", "in_progress", "resolved", "escalated", "closed"]] = None
    feature_requests: Optional[str] = Field(None, description="功能请求")
    new_requirements: Optional[str] = Field(None, description="新需求")

    # ===== 扩展字段：D. 客户行为数据(5个) =====
    product_usage_frequency: Optional[Literal["high", "medium", "low", "inactive"]] = None
    last_login_date: Optional[date] = Field(None, description="最后登录日期")
    active_features_used: Optional[List[str]] = Field(None, description="活跃功能列表")
    churn_risk_indicators: Optional[List[ChurnRiskIndicator]] = Field(None, description="流失风险指标")
    upsell_crosssell_opportunity: Optional[str] = Field(None, description="增购机会")

    # ===== 扩展字段：E. 后续行动(4个) =====
    action_items: Optional[List[ActionItem]] = Field(None, description="待办行动项")
    next_followup_plan: Optional[str] = Field(None, description="下次回访计划")
    followup_outcome: Optional[Literal["success", "follow_up_needed", "no_response", "declined", "escalated"]] = None
    conversion_potential: Optional[Literal["high", "medium", "low", "none"]] = None

    # ===== 扩展字段：F. 内部分析(2个) =====
    internal_notes: Optional[str] = Field(None, description="内部备注")
    health_score_impact: Optional[int] = Field(None, description="健康度影响分数")

    # ===== 字段验证器 =====

    @field_validator("overall_satisfaction")
    @classmethod
    def check_overall_satisfaction(cls, v: Optional[int]) -> Optional[int]:
        """验证总体满意度评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("product_quality_score")
    @classmethod
    def check_product_quality_score(cls, v: Optional[int]) -> Optional[int]:
        """验证产品质量评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("service_attitude_score")
    @classmethod
    def check_service_attitude_score(cls, v: Optional[int]) -> Optional[int]:
        """验证服务态度评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("response_speed_score")
    @classmethod
    def check_response_speed_score(cls, v: Optional[int]) -> Optional[int]:
        """验证响应速度评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("value_for_money_score")
    @classmethod
    def check_value_for_money_score(cls, v: Optional[int]) -> Optional[int]:
        """验证性价比评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("professionalism_score")
    @classmethod
    def check_professionalism_score(cls, v: Optional[int]) -> Optional[int]:
        """验证专业度评分范围"""
        return validate_satisfaction_score(v)

    @field_validator("nps_score")
    @classmethod
    def check_nps_score(cls, v: Optional[int]) -> Optional[int]:
        """验证NPS评分范围"""
        return validate_nps_score(v)

    @field_validator("followup_type")
    @classmethod
    def check_followup_type(cls, v: Optional[str]) -> Optional[str]:
        """验证回访类型枚举值"""
        return validate_followup_type_value(v)

    @field_validator("followup_method")
    @classmethod
    def check_followup_method(cls, v: Optional[str]) -> Optional[str]:
        """验证回访方式枚举值"""
        return validate_followup_method_value(v)

    @field_validator("issue_severity")
    @classmethod
    def check_issue_severity(cls, v: Optional[str]) -> Optional[str]:
        """验证问题严重程度枚举值"""
        return validate_issue_severity_value(v)

    @field_validator("issue_category")
    @classmethod
    def check_issue_category(cls, v: Optional[str]) -> Optional[str]:
        """验证问题类别枚举值"""
        return validate_issue_category_value(v)

    @field_validator("issue_resolution_status")
    @classmethod
    def check_issue_resolution_status(cls, v: Optional[str]) -> Optional[str]:
        """验证问题解决状态枚举值"""
        return validate_resolution_status_value(v)

    @field_validator("product_usage_frequency")
    @classmethod
    def check_product_usage_frequency(cls, v: Optional[str]) -> Optional[str]:
        """验证产品使用频率枚举值"""
        return validate_usage_frequency_value(v)

    @field_validator("followup_outcome")
    @classmethod
    def check_followup_outcome(cls, v: Optional[str]) -> Optional[str]:
        """验证回访结果枚举值"""
        return validate_outcome_value(v)

    @field_validator("conversion_potential")
    @classmethod
    def check_conversion_potential(cls, v: Optional[str]) -> Optional[str]:
        """验证转化潜力枚举值"""
        return validate_conversion_potential_value(v)

    # ===== 模型验证器 =====

    @model_validator(mode="after")
    def auto_calculate_nps_category_on_update(self) -> "FollowUpUpdateEnhanced":
        """
        根据NPS评分自动计算NPS分类（更新时同样适用）
        """
        if self.nps_score is not None and self.nps_category is None:
            self.nps_category = calculate_nps_category(self.nps_score)
        return self


# ========== 回访响应 Schema ==========

class FollowUpResponseEnhanced(CleanModel):
    """
    增强版回访响应Schema

    用于API返回数据，包含所有字段及计算衍生字段。

    字段组成:

    基础字段（来自数据库）:
        id, customer_id, contract_id, follow_type, follow_time, content,
        feedback, next_follow_time, satisfaction, problem, resolution,
        status, create_time, update_time

    新增扩展字段（30个）:
        A. 回访基本信息增强(5个): followup_code, followup_type, followup_method,
          followup_purpose, is_planned
        B. 客户反馈收集(8个): overall_satisfaction, product_quality_score,
          service_attitude_score, response_speed_score, value_for_money_score,
          professionalism_score, nps_score, nps_category
        C. 问题与需求(6个): issues_reported, issue_severity, issue_category,
          issue_resolution_status, feature_requests, new_requirements
        D. 客户行为数据(5个): product_usage_frequency, last_login_date,
          active_features_used, churn_risk_indicators, upsell_crosssell_opportunity
        E. 后续行动(4个): action_items, next_followup_plan, followup_outcome,
          conversion_potential
        F. 内部分析(2个): internal_notes, health_score_impact

    计算衍生字段（自动生成）:
        avg_satisfaction_score: 各维度平均满意度
        has_critical_issues: 是否存在严重问题
        days_since_last_followup: 距上次回访天数
        risk_level_summary: 风险等级汇总
    """

    model_config = ConfigDict(from_attributes=True, extra='ignore')

    # ===== 基础字段 =====
    id: int = Field(..., description="回访记录ID")
    customer_id: int = Field(..., description="关联客户ID")
    contract_id: Optional[int] = Field(None, description="关联合同ID")
    follow_type: Optional[str] = Field(None, description="跟进类型")
    follow_time: Optional[str] = Field(None, description="跟进时间")
    content: Optional[str] = Field(None, description="跟进内容")
    feedback: Optional[str] = Field(None, description="客户反馈")
    next_follow_time: Optional[str] = Field(None, description="下次跟进时间")
    satisfaction: Optional[int] = Field(None, description="满意度")
    problem: Optional[str] = Field(None, description="问题描述")
    resolution: Optional[str] = Field(None, description="解决方案")
    status: Optional[int] = Field(None, description="状态")
    create_time: Optional[datetime] = Field(None, description="创建时间")
    update_time: Optional[datetime] = Field(None, description="更新时间")

    # ===== 新增扩展字段（30个）=====

    # A. 回访基本信息增强(5个)
    followup_code: Optional[str] = Field(None, description="回访编号")
    followup_type: Optional[str] = Field(None, description="回访类型")
    followup_method: Optional[str] = Field(None, description="回访方式")
    followup_purpose: Optional[str] = Field(None, description="回访目的")
    is_planned: Optional[bool] = Field(None, description="是否计划内回访")

    # B. 客户反馈收集(8个)
    overall_satisfaction: Optional[int] = Field(None, description="总体满意度")
    product_quality_score: Optional[int] = Field(None, description="产品质量评分")
    service_attitude_score: Optional[int] = Field(None, description="服务态度评分")
    response_speed_score: Optional[int] = Field(None, description="响应速度评分")
    value_for_money_score: Optional[int] = Field(None, description="性价比评分")
    professionalism_score: Optional[int] = Field(None, description="专业度评分")
    nps_score: Optional[int] = Field(None, description="净推荐值NPS")
    nps_category: Optional[str] = Field(None, description="NPS分类")

    # C. 问题与需求(6个)
    issues_reported: Optional[str] = Field(None, description="报告的问题")
    issue_severity: Optional[str] = Field(None, description="问题严重程度")
    issue_category: Optional[str] = Field(None, description="问题类别")
    issue_resolution_status: Optional[str] = Field(None, description="解决状态")
    feature_requests: Optional[str] = Field(None, description="功能请求")
    new_requirements: Optional[str] = Field(None, description="新需求")

    # D. 客户行为数据(5个)
    product_usage_frequency: Optional[str] = Field(None, description="产品使用频率")
    last_login_date: Optional[date] = Field(None, description="最后登录日期")
    active_features_used: Optional[List[str]] = Field(None, description="活跃功能列表")
    churn_risk_indicators: Optional[List[ChurnRiskIndicator]] = Field(None, description="流失风险指标")
    upsell_crosssell_opportunity: Optional[str] = Field(None, description="增购机会")

    # E. 后续行动(4个)
    action_items: Optional[List[ActionItem]] = Field(None, description="待办行动项")
    next_followup_plan: Optional[str] = Field(None, description="下次回访计划")
    followup_outcome: Optional[str] = Field(None, description="回访结果")
    conversion_potential: Optional[str] = Field(None, description="转化潜力")

    # F. 内部分析(2个)
    internal_notes: Optional[str] = Field(None, description="内部备注")
    health_score_impact: Optional[int] = Field(None, description="健康度影响")

    # ===== 计算衍生字段（4个）=====
    avg_satisfaction_score: Optional[float] = Field(
        None,
        description="各维度平均满意度（自动计算）"
    )
    has_critical_issues: Optional[bool] = Field(
        None,
        description="是否存在严重/紧急级别问题（自动判断）"
    )
    days_since_last_followup: Optional[int] = Field(
        None,
        description="距上次回访天数（自动计算）"
    )
    risk_level_summary: Optional[str] = Field(
        None,
        description="风险等级汇总（自动生成）"
    )


# ========== 辅助函数 ==========

def build_followup_response(followup_db_obj, calculate_derived: bool = True) -> dict:
    """
    从数据库对象构建增强版响应字典

    参数:
        followup_db_obj: SQLAlchemy FollowUp模型实例
        calculate_derived: 是否计算衍生字段

    返回:
        包含所有字段的字典，可用于API响应
    """
    data = followup_db_obj.to_dict()

    if calculate_derived:
        from datetime import date as date_type
        now = date_type.today()

        # 计算平均满意度
        scores = [
            data.get("overall_satisfaction"),
            data.get("product_quality_score"),
            data.get("service_attitude_score"),
            data.get("response_speed_score"),
            data.get("value_for_money_score"),
            data.get("professionalism_score"),
        ]
        valid_scores = [s for s in scores if s is not None]
        if valid_scores:
            data["avg_satisfaction_score"] = round(sum(valid_scores) / len(valid_scores), 2)

        # 判断是否存在严重问题
        severity = data.get("issue_severity")
        data["has_critical_issues"] = severity in ("severe", "critical")

        # 计算距上次回访天数
        if data.get("create_time"):
            if isinstance(data["create_time"], str):
                from datetime import datetime as dt
                create_dt = dt.fromisoformat(data["create_time"])
                data["days_since_last_followup"] = (now - create_dt.date()).days
            elif hasattr(data["create_time"], "date"):
                data["days_since_last_followup"] = (now - data["create_time"].date()).days

        # 生成风险等级汇总
        risk_parts = []
        nps = data.get("nps_score")
        if nps is not None:
            if nps < 0:
                risk_parts.append("高风险(NPS<0)")
            elif nps < 50:
                risk_parts.append("中风险(NPS<50)")
            else:
                risk_parts.append("低风险(NPS>=50)")

        if data.get("has_critical_issues"):
            risk_parts.append("存在严重问题")

        churn_indicators = data.get("churn_risk_indicators")
        if churn_indicators and len(churn_indicators) > 0:
            high_risk_count = sum(1 for ind in churn_indicators if getattr(ind, 'severity', None) == 'high')
            if high_risk_count > 0:
                risk_parts.append(f"{high_risk_count}个高风险流失指标")

        if risk_parts:
            data["risk_level_summary"] = "; ".join(risk_parts)
        else:
            data["risk_level_summary"] = "正常"

    return data


# ========== 示例数据函数 ==========

def example_followup_create() -> dict:
    """示例：创建一次完整的售后回访"""
    return {
        "customer_id": 101,
        "contract_id": 55,
        "followup_code": "FU-20260509-001",
        "followup_type": "after_sales",
        "followup_method": "phone",
        "followup_purpose": "了解产品上线后的使用情况并收集反馈",
        "is_planned": True,
        "overall_satisfaction": 8,
        "product_quality_score": 9,
        "service_attitude_score": 7,
        "response_speed_score": 8,
        "value_for_money_score": 7,
        "professionalism_score": 9,
        "nps_score": 75,
        "issues_reported": "系统在大数据量查询时响应较慢，约需要3-5秒",
        "issue_severity": "moderate",
        "issue_category": "产品缺陷",
        "issue_resolution_status": "in_progress",
        "feature_requests": "希望增加数据导出Excel功能；希望支持自定义报表模板",
        "new_requirements": "客户提到下季度可能需要采购移动端版本",
        "product_usage_frequency": "high",
        "last_login_date": "2026-05-08",
        "active_features_used": ["数据看板", "报表分析", "权限管理"],
        "churn_risk_indicators": [
            {
                "indicator_type": "usage_decline",
                "severity": "low",
                "description": "近一周活跃度略有下降",
                "detected_date": "2026-05-07"
            }
        ],
        "upsell_crosssell_opportunity": "客户对移动端版本感兴趣，预计预算约5万元",
        "action_items": [
            {
                "task": "协调技术团队分析查询性能问题",
                "priority": "high",
                "due_date": "2026-05-12",
                "assigned_to": "技术支持组-张工"
            },
            {
                "task": "准备移动端版本产品介绍资料",
                "priority": "medium",
                "due_date": "2026-05-15",
                "assigned_to": "销售部-李经理"
            }
        ],
        "next_followup_plan": "两周后确认性能优化进展，同时介绍移动端方案",
        "followup_outcome": "follow_up_needed",
        "conversion_potential": "high",
        "internal_notes": "客户是老客户，合作3年，整体关系良好。关键决策人王总对产品认可度高。",
        "health_score_impact": 5
    }


def example_followup_response() -> dict:
    """示例：经过model_validator自动计算后的响应数据"""
    return {
        "id": 1,
        "customer_id": 101,
        "contract_id": 55,
        "follow_type": "售后回访",
        "follow_time": "2026-05-09T14:30:00",
        "content": "电话回访，了解产品使用情况",
        "feedback": "客户整体满意，但提出了性能方面的改进建议",
        "next_follow_time": "2026-05-23T14:00:00",
        "satisfaction": 8,
        "problem": "大数据量查询慢",
        "resolution": "已转技术团队处理",
        "status": 1,
        "create_time": "2026-05-09T14:30:00",
        "update_time": "2026-05-09T15:00:00",
        "followup_code": "FU-20260509-001",
        "followup_type": "after_sales",
        "followup_method": "phone",
        "followup_purpose": "了解产品上线后的使用情况并收集反馈",
        "is_planned": True,
        "overall_satisfaction": 8,
        "product_quality_score": 9,
        "service_attitude_score": 7,
        "response_speed_score": 8,
        "value_for_money_score": 7,
        "professionalism_score": 9,
        "nps_score": 75,
        "nps_category": "promoter",
        "issues_reported": "系统在大数据量查询时响应较慢，约需要3-5秒",
        "issue_severity": "moderate",
        "issue_category": "产品缺陷",
        "issue_resolution_status": "in_progress",
        "feature_requests": "希望增加数据导出Excel功能；希望支持自定义报表模板",
        "new_requirements": "客户提到下季度可能需要采购移动端版本",
        "product_usage_frequency": "high",
        "last_login_date": "2026-05-08",
        "active_features_used": ["数据看板", "报表分析", "权限管理"],
        "churn_risk_indicators": [
            {
                "indicator_type": "usage_decline",
                "severity": "low",
                "description": "近一周活跃度略有下降",
                "detected_date": "2026-05-07"
            }
        ],
        "upsell_crosssell_opportunity": "客户对移动端版本感兴趣，预计预算约5万元",
        "action_items": [
            {
                "task": "协调技术团队分析查询性能问题",
                "priority": "high",
                "due_date": "2026-05-12",
                "assigned_to": "技术支持组-张工"
            },
            {
                "task": "准备移动端版本产品介绍资料",
                "priority": "medium",
                "due_date": "2026-05-15",
                "assigned_to": "销售部-李经理"
            }
        ],
        "next_followup_plan": "两周后确认性能优化进展，同时介绍移动端方案",
        "followup_outcome": "follow_up_needed",
        "conversion_potential": "high",
        "internal_notes": "客户是老客户，合作3年，整体关系良好。关键决策人王总对产品认可度高。",
        "health_score_impact": 5,
        "avg_satisfaction_score": 8.0,
        "has_critical_issues": False,
        "days_since_last_followup": 0,
        "risk_level_summary": "低风险(NPS>=50)"
    }


if __name__ == "__main__":
    from json import dumps

    print("=" * 60)
    print("回访跟进增强Schema - 字段统计")
    print("=" * 60)
    print(f"  A. 回访基本信息增强:   5个字段")
    print(f"  B. 客户反馈收集:         8个字段")
    print(f"  C. 问题与需求:           6个字段")
    print(f"  D. 客户行为数据:         5个字段")
    print(f"  E. 后续行动:             4个字段")
    print(f"  F. 内部分析:             2个字段")
    print(f"  {'─' * 40}")
    print(f"  总计:                   30个业务字段")
    print()

    print("=" * 60)
    print("示例1: FollowUpCreateEnhanced 输入数据")
    print("=" * 60)
    create_data = example_followup_create()
    print(dumps(create_data, indent=2, ensure_ascii=False))

    print("\n" + "=" * 60)
    print("示例2: model_validator 自动计算NPS分类演示")
    print("=" * 60)
    instance = FollowUpCreateEnhanced(**create_data)
    result = instance.model_dump(mode='json')
    print(dumps(result, indent=2, ensure_ascii=False))

    print("\n" + "-" * 40)
    print("自动计算结果验证:")
    print(f"  NPS评分(nps_score):              {result['nps_score']}")
    print(f"  NPS分类(nps_category):           {result['nps_category']} (自动计算)")

    print("\n" + "=" * 60)
    print("示例3: FollowUpResponseEnhanced 完整输出")
    print("=" * 60)
    response_data = example_followup_response()
    print(dumps(response_data, indent=2, ensure_ascii=False))
