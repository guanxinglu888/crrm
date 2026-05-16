"""
增强版线索管理 Schema 定义模块

本模块基于 FIELD_EXPANSION_SPECIFICATION.md 规范，
为线索管理(Lead)提供企业级专业字段体系。

模块功能:
    - LeadCreateEnhanced: 创建线索请求Schema（必填 + 推荐字段）
    - LeadUpdateEnhanced: 更新线索请求Schema（所有字段可选）
    - LeadResponseEnhanced: 线索响应Schema（含计算字段）

新增字段统计（22个）:
    - 公司详细信息(6个): industry, scale, address, website, founded_year, employee_count
    - 联系人详情(4个): position, wechat, department, is_decision_maker
    - 需求与预算(5个): requirement_description, budget_range_min/max, currency, purchase_date
    - 来源与跟进(4个): source_campaign, source_referrer, lead_score, quality_grade
    - 标签与备注(3个): tags, internal_remark, next_follow_up_date

使用示例:
    >>> from app.schemas.lead_schema_enhanced import LeadCreateEnhanced
    >>> data = {
    ...     "company_name": "示例科技有限公司",
    ...     "contact_person": "张三",
    ...     "phone": "13800138000",
    ...     "email": "zhangsan@example.com",
    ...     "company_industry": "信息技术",
    ...     "budget_range_min": 50000.00,
    ...     "budget_range_max": 100000.00,
    ... }
    >>> lead = LeadCreateEnhanced(**data)

版本信息:
    - 创建日期: 2025-05-09
    - 基于规范: FIELD_EXPANSION_SPECIFICATION.md v1.0
    - 兼容性: 向后兼容原有 LeadCreate/LeadUpdate Schema
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List
import re
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict

from app.schemas import CleanModel


# ========== 常量定义 ==========

PHONE_REGEX = r"^1[3-9]\d{9}$"
EMAIL_REGEX = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
WECHAT_REGEX = r"^[a-zA-Z0-9_-]{6,20}$"
WEBSITE_REGEX = r"^https?://[a-zA-Z0-9][-a-zA-Z0-9]*\.[a-zA-Z]{2,}(/.*)?$"
VALID_QUALITY_GRADES = ("A", "B", "C", "D")
VALID_COMPANY_SCALES = ("微型", "小型", "中型", "大型", "超大型")
VALID_BUDGET_CURRENCIES = ("CNY", "USD", "EUR", "JPY", "HKD")


# ========== 验证工具函数 ==========

def validate_phone_format(v: Optional[str]) -> Optional[str]:
    """验证手机号格式：中国大陆11位手机号"""
    if v is not None and not re.match(PHONE_REGEX, v):
        raise ValueError(f"手机号格式不正确，请输入有效的11位手机号: {v}")
    return v


def validate_email_format(v: Optional[str]) -> Optional[str]:
    """验证邮箱格式"""
    if v is not None and not re.match(EMAIL_REGEX, v):
        raise ValueError(f"邮箱格式不正确: {v}")
    return v


def validate_company_scale_value(v: Optional[str]) -> Optional[str]:
    """验证公司规模枚举值"""
    if v is not None and v not in VALID_COMPANY_SCALES:
        raise ValueError(f"公司规模必须是以下值之一: {', '.join(VALID_COMPANY_SCALES)}")
    return v


def validate_quality_grade_value(v: Optional[str]) -> Optional[str]:
    """验证质量等级枚举值"""
    if v is not None and v.upper() not in VALID_QUALITY_GRADES:
        raise ValueError(f"质量等级必须是以下值之一: {', '.join(VALID_QUALITY_GRADES)}")
    return v.upper() if v else v


def validate_budget_currency_value(v: Optional[str]) -> Optional[str]:
    """验证预算币种枚举值"""
    if v is not None and v.upper() not in VALID_BUDGET_CURRENCIES:
        raise ValueError(f"币种必须是以下值之一: {', '.join(VALID_BUDGET_CURRENCIES)}")
    return v.upper() if v else v


def validate_wechat_format(v: Optional[str]) -> Optional[str]:
    """验证微信号格式（允许字母、数字、下划线、减号）"""
    if v is not None and not re.match(WECHAT_REGEX, v):
        raise ValueError("微信号格式不正确，需6-20位，支持字母、数字、下划线、减号")
    return v


def validate_website_format(v: Optional[str]) -> Optional[str]:
    """验证网站URL格式"""
    if v is not None and not re.match(WEBSITE_REGEX, v):
        raise ValueError(f"网站URL格式不正确，应以http://或https://开头: {v}")
    return v


# ========== 字段定义常量（22个扩展字段）==========

# 公司详细信息(6个)
COMPANY_DETAIL_FIELDS = {
    "company_industry": (Optional[str], Field(None, max_length=50, description="所属行业", examples=["信息技术", "制造业"])),
    "company_scale": (Optional[str], Field(None, max_length=20, description="公司规模", examples=["微型", "小型", "中型", "大型"])),
    "company_address": (Optional[str], Field(None, max_length=200, description="公司地址")),
    "company_website": (Optional[str], Field(None, max_length=200, description="官网URL")),
    "company_founded_year": (Optional[int], Field(None, ge=1900, le=2100, description="成立年份")),
    "employee_count": (Optional[int], Field(None, ge=1, le=1000000, description="员工人数")),
}

# 联系人详情(4个)
CONTACT_DETAIL_FIELDS = {
    "contact_position": (Optional[str], Field(None, max_length=50, description="联系人职位")),
    "contact_wechat": (Optional[str], Field(None, max_length=50, description="微信号")),
    "contact_department": (Optional[str], Field(None, max_length=50, description="部门")),
    "is_decision_maker": (Optional[bool], Field(None, description="是否决策者")),
}

# 需求与预算(5个)
BUDGET_REQUIREMENT_FIELDS = {
    "requirement_description": (Optional[str], Field(None, description="需求描述")),
    "budget_range_min": (Optional[Decimal], Field(None, decimal_places=2, ge=0, max_digits=12, description="预算下限")),
    "budget_range_max": (Optional[Decimal], Field(None, decimal_places=2, ge=0, max_digits=12, description="预算上限")),
    "budget_currency": (Optional[str], Field("CNY", max_length=10, description="币种")),
    "expected_purchase_date": (Optional[date], Field(None, description="预计采购日期")),
}

# 来源与跟进(4个)
SOURCE_FOLLOWUP_FIELDS = {
    "source_campaign": (Optional[str], Field(None, max_length=100, description="营销活动")),
    "source_referrer": (Optional[str], Field(None, max_length=100, description="推荐人")),
    "lead_score": (Optional[int], Field(None, ge=0, le=100, description="线索评分0-100")),
    "quality_grade": (Optional[str], Field(None, max_length=10, description="质量等级A/B/C/D")),
}

# 标签与备注(3个)
TAG_REMARK_FIELDS = {
    "tags": (Optional[List[str]], Field(None, description="标签数组")),
    "internal_remark": (Optional[str], Field(None, description="内部备注")),
    "next_follow_up_date": (Optional[date], Field(None, description="下次跟进日期")),
}

# 所有扩展字段合并
ALL_ENHANCED_FIELDS = {}
ALL_ENHANCED_FIELDS.update(COMPANY_DETAIL_FIELDS)
ALL_ENHANCED_FIELDS.update(CONTACT_DETAIL_FIELDS)
ALL_ENHANCED_FIELDS.update(BUDGET_REQUIREMENT_FIELDS)
ALL_ENHANCED_FIELDS.update(SOURCE_FOLLOWUP_FIELDS)
ALL_ENHANCED_FIELDS.update(TAG_REMARK_FIELDS)


# ========== 创建线索 Schema ==========

class LeadCreateEnhanced(CleanModel):
    """
    创建增强版线索的请求Schema

    必填字段:
        - company_name: 企业名称（必填）

    推荐填写字段（提升线索质量）:
        - contact_person: 联系人姓名
        - phone: 联系电话（11位手机号）
        - email: 邮箱地址
        - source: 来源渠道

    可选扩展字段（22个新字段）:

        公司详细信息(6个):
            company_industry: 所属行业
            company_scale: 公司规模（微型/小型/中型/大型/超大型）
            company_address: 公司地址
            company_website: 官网URL
            company_founded_year: 成立年份
            employee_count: 员工数

        联系人详情(4个):
            contact_position: 职位
            contact_wechat: 微信号
            contact_department: 部门
            is_decision_maker: 是否决策者

        需求与预算(5个):
            requirement_description: 需求描述
            budget_range_min: 预算下限
            budget_range_max: 预算上限
            budget_currency: 币种（默认CNY）
            expected_purchase_date: 预计采购日期

        来源与跟进(4个):
            source_campaign: 营销活动名称
            source_referrer: 推荐人
            lead_score: 线索评分（0-100，可自动计算）
            quality_grade: 质量等级（A/B/C/D，可自动计算）

        标签与备注(3个):
            tags: 标签数组
            internal_remark: 内部备注
            next_follow_up_date: 下次跟进日期

    自动计算功能:
        - 当未设置lead_score时，根据填写信息自动计算评分
        - 当未设置quality_grade时，根据评分自动评级

    示例数据:
    ```json
    {
        "company_name": "深圳创新科技有限公司",
        "contact_person": "王经理",
        "phone": "13800138001",
        "email": "wang@innovation.com",
        "source": "展会",
        "company_industry": "软件开发",
        "company_scale": "中型",
        "employee_count": 150,
        "contact_position": "技术总监",
        "is_decision_maker": true,
        "requirement_description": "需要定制开发企业管理系统",
        "budget_range_min": 100000.00,
        "budget_range_max": 300000.00,
        "expected_purchase_date": "2025-08-15",
        "source_campaign": "2025深圳IT峰会",
        "tags": ["高意向", "技术导向"],
        "next_follow_up_date": "2025-05-16"
    }
    ```
    """

    # ===== 必填字段 =====
    company_name: str = Field(
        ...,
        max_length=300,
        description="企业名称（必填）",
        examples=["北京示例科技有限公司"]
    )

    # ===== 原有可选字段 =====
    entid: Optional[str] = Field(None, max_length=100, description="RiskBird企业ID")
    contact_person: Optional[str] = Field(None, max_length=100, description="联系人姓名")
    phone: Optional[str] = Field(None, max_length=50, description="联系电话（11位手机号）")
    email: Optional[str] = Field(None, max_length=100, description="电子邮箱地址")
    position: Optional[str] = Field(None, max_length=100, description="职位（原字段）")
    source: Optional[str] = Field(None, max_length=100, description="来源渠道")
    industry: Optional[str] = Field(None, max_length=100, description="行业（原字段）")
    province: Optional[str] = Field(None, max_length=50, description="省份")
    city: Optional[str] = Field(None, max_length=50, description="城市")
    address: Optional[str] = Field(None, max_length=500, description="地址（原字段）")
    level: Optional[str] = Field(None, max_length=10, description="线索等级 A/B/C/D")
    remark: Optional[str] = Field(None, description="公开备注")

    # ===== 扩展字段：公司详细信息(6个) =====
    company_industry: Optional[str] = Field(
        None, max_length=50, description="所属行业",
        examples=["信息技术", "制造业", "金融服务"]
    )
    company_scale: Optional[str] = Field(
        None, max_length=20, description="公司规模",
        examples=["微型", "小型", "中型", "大型", "超大型"]
    )
    company_address: Optional[str] = Field(
        None, max_length=200, description="公司详细地址"
    )
    company_website: Optional[str] = Field(
        None, max_length=200, description="公司官方网站URL"
    )
    company_founded_year: Optional[int] = Field(
        None, ge=1900, le=2100, description="公司成立年份"
    )
    employee_count: Optional[int] = Field(
        None, ge=1, le=1000000, description="员工人数"
    )

    # ===== 扩展字段：联系人详情(4个) =====
    contact_position: Optional[str] = Field(
        None, max_length=50, description="联系人职位/职称"
    )
    contact_wechat: Optional[str] = Field(
        None, max_length=50, description="联系人微信号"
    )
    contact_department: Optional[str] = Field(
        None, max_length=50, description="联系人所在部门"
    )
    is_decision_maker: Optional[bool] = Field(
        None, description="是否为决策者"
    )

    # ===== 扩展字段：需求与预算(5个) =====
    requirement_description: Optional[str] = Field(
        None, description="客户需求详细描述"
    )
    budget_range_min: Optional[Decimal] = Field(
        None, decimal_places=2, ge=0, max_digits=12, description="预算下限金额"
    )
    budget_range_max: Optional[Decimal] = Field(
        None, decimal_places=2, ge=0, max_digits=12, description="预算上限金额"
    )
    budget_currency: Optional[str] = Field(
        "CNY", max_length=10, description="预算币种，默认人民币"
    )
    expected_purchase_date: Optional[date] = Field(
        None, description="预计采购/决策日期"
    )

    # ===== 扩展字段：来源与跟进(4个) =====
    source_campaign: Optional[str] = Field(
        None, max_length=100, description="具体营销活动名称"
    )
    source_referrer: Optional[str] = Field(
        None, max_length=100, description="推荐人姓名或推荐来源"
    )
    lead_score: Optional[int] = Field(
        None, ge=0, le=100, description="线索评分（0-100）"
    )
    quality_grade: Optional[str] = Field(
        None, max_length=10, description="质量等级 A/B/C/D"
    )

    # ===== 扩展字段：标签与备注(3个) =====
    tags: Optional[List[str]] = Field(
        None, description="标签数组"
    )
    internal_remark: Optional[str] = Field(
        None, description="内部备注信息"
    )
    next_follow_up_date: Optional[date] = Field(
        None, description="下次计划跟进日期"
    )

    # ===== 字段验证器 =====

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """验证手机号格式"""
        return validate_phone_format(v)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        """验证邮箱格式"""
        return validate_email_format(v)

    @field_validator("company_scale")
    @classmethod
    def check_company_scale(cls, v: Optional[str]) -> Optional[str]:
        """验证公司规模枚举值"""
        return validate_company_scale_value(v)

    @field_validator("quality_grade")
    @classmethod
    def check_quality_grade(cls, v: Optional[str]) -> Optional[str]:
        """验证质量等级枚举值"""
        return validate_quality_grade_value(v)

    @field_validator("budget_currency")
    @classmethod
    def check_budget_currency(cls, v: Optional[str]) -> Optional[str]:
        """验证币种枚举值"""
        return validate_budget_currency_value(v)

    @field_validator("contact_wechat")
    @classmethod
    def check_wechat(cls, v: Optional[str]) -> Optional[str]:
        """验证微信号格式"""
        return validate_wechat_format(v)

    @field_validator("company_website")
    @classmethod
    def check_website(cls, v: Optional[str]) -> Optional[str]:
        """验证网站URL格式"""
        return validate_website_format(v)

    # ===== 模型验证器 =====

    @model_validator(mode="after")
    def validate_budget_range(self) -> "LeadCreateEnhanced":
        """验证预算范围：上限必须大于等于下限"""
        if (self.budget_range_min is not None and
                self.budget_range_max is not None and
                self.budget_range_max < self.budget_range_min):
            raise ValueError(
                f"预算上限({self.budget_range_max})不能小于预算下限({self.budget_range_min})"
            )
        return self

    @model_validator(mode="after")
    def calculate_lead_score_auto(self) -> "LeadCreateEnhanced":
        """
        自动计算线索评分（当未手动设置时）

        评分规则:
        - 有电话: +15分
        - 有邮箱: +15分
        - 有预算信息: +25分
        - 是决策者: +20分
        - 有需求描述: +15分
        - 有预计采购日期: +10分
        """
        if self.lead_score is None:
            score = 0
            if self.phone:
                score += 15
            if self.email:
                score += 15
            if self.budget_range_min is not None or self.budget_range_max is not None:
                score += 25
            if self.is_decision_maker:
                score += 20
            if self.requirement_description:
                score += 15
            if self.expected_purchase_date:
                score += 10
            self.lead_score = min(score, 100)
        return self

    @model_validator(mode="after")
    def auto_quality_grade(self) -> "LeadCreateEnhanced":
        """
        根据线索评分自动设置质量等级

        评级规则:
        - A级: 80-100分（高意向）
        - B级: 60-79分（中意向）
        - C级: 40-59分（低意向）
        - D级: 0-39分（无效/待清理）
        """
        if self.quality_grade is None and self.lead_score is not None:
            if self.lead_score >= 80:
                self.quality_grade = "A"
            elif self.lead_score >= 60:
                self.quality_grade = "B"
            elif self.lead_score >= 40:
                self.quality_grade = "C"
            else:
                self.quality_grade = "D"
        return self


# ========== 更新线索 Schema ==========

class LeadUpdateEnhanced(CleanModel):
    """
    更新增强版线索的请求Schema

    所有字段均为可选(Optional)，支持部分更新。
    使用 exclude_unset=True 仅更新传入的字段。

    支持更新的字段:

    原有字段(13个):
        company_name, entid, contact_person, phone, email, position,
        source, industry, province, city, address, level, status,
        remark, owner_id

    新增扩展字段（22个）:
        公司详细信息(6个): company_industry, company_scale, company_address,
          company_website, company_founded_year, employee_count
        联系人详情(4个): contact_position, contact_wechat, contact_department,
          is_decision_maker
        需求与预算(5个): requirement_description, budget_range_min, budget_range_max,
          budget_currency, expected_purchase_date
        来源与跟进(4个): source_campaign, source_referrer, lead_score, quality_grade
        标签与备注(3个): tags, internal_remark, next_follow_up_date

    使用示例:
    ```python
    update_data = LeadUpdateEnhanced(
        lead_score=90,
        quality_grade="A",
        budget_range_max=350000.00,
        next_follow_up_date=date(2025, 5, 20)
    )
    ```
    """

    # ===== 原有字段（全部可选）=====
    company_name: Optional[str] = Field(None, max_length=300, description="企业名称")
    entid: Optional[str] = Field(None, max_length=100, description="RiskBird企业ID")
    contact_person: Optional[str] = Field(None, max_length=100, description="联系人姓名")
    phone: Optional[str] = Field(None, max_length=50, description="联系电话")
    email: Optional[str] = Field(None, max_length=100, description="电子邮箱")
    position: Optional[str] = Field(None, max_length=100, description="职位")
    source: Optional[str] = Field(None, max_length=100, description="来源渠道")
    industry: Optional[str] = Field(None, max_length=100, description="行业")
    province: Optional[str] = Field(None, max_length=50, description="省份")
    city: Optional[str] = Field(None, max_length=50, description="城市")
    address: Optional[str] = Field(None, max_length=500, description="地址")
    level: Optional[str] = Field(None, max_length=10, description="线索等级")
    status: Optional[int] = Field(None, description="状态 0-新建 1-已联系 2-已转化 3-无效")
    remark: Optional[str] = Field(None, description="公开备注")
    owner_id: Optional[int] = Field(None, description="负责人ID")

    # ===== 扩展字段：公司详细信息(6个) =====
    company_industry: Optional[str] = Field(None, max_length=50, description="所属行业")
    company_scale: Optional[str] = Field(None, max_length=20, description="公司规模")
    company_address: Optional[str] = Field(None, max_length=200, description="公司地址")
    company_website: Optional[str] = Field(None, max_length=200, description="官网URL")
    company_founded_year: Optional[int] = Field(None, ge=1900, le=2100, description="成立年份")
    employee_count: Optional[int] = Field(None, ge=1, le=1000000, description="员工数")

    # ===== 扩展字段：联系人详情(4个) =====
    contact_position: Optional[str] = Field(None, max_length=50, description="联系人职位")
    contact_wechat: Optional[str] = Field(None, max_length=50, description="微信号")
    contact_department: Optional[str] = Field(None, max_length=50, description="部门")
    is_decision_maker: Optional[bool] = Field(None, description="是否决策者")

    # ===== 扩展字段：需求与预算(5个) =====
    requirement_description: Optional[str] = Field(None, description="需求描述")
    budget_range_min: Optional[Decimal] = Field(
        None, decimal_places=2, ge=0, max_digits=12, description="预算下限"
    )
    budget_range_max: Optional[Decimal] = Field(
        None, decimal_places=2, ge=0, max_digits=12, description="预算上限"
    )
    budget_currency: Optional[str] = Field(None, max_length=10, description="币种")
    expected_purchase_date: Optional[date] = Field(None, description="预计采购日期")

    # ===== 扩展字段：来源与跟进(4个) =====
    source_campaign: Optional[str] = Field(None, max_length=100, description="营销活动")
    source_referrer: Optional[str] = Field(None, max_length=100, description="推荐人")
    lead_score: Optional[int] = Field(None, ge=0, le=100, description="线索评分")
    quality_grade: Optional[str] = Field(None, max_length=10, description="质量等级")

    # ===== 扩展字段：标签与备注(3个) =====
    tags: Optional[List[str]] = Field(None, description="标签数组")
    internal_remark: Optional[str] = Field(None, description="内部备注")
    next_follow_up_date: Optional[date] = Field(None, description="下次跟进日期")

    # ===== 字段验证器 =====

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """验证手机号格式"""
        return validate_phone_format(v)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        """验证邮箱格式"""
        return validate_email_format(v)

    @field_validator("company_scale")
    @classmethod
    def check_company_scale(cls, v: Optional[str]) -> Optional[str]:
        """验证公司规模枚举值"""
        return validate_company_scale_value(v)

    @field_validator("quality_grade")
    @classmethod
    def check_quality_grade(cls, v: Optional[str]) -> Optional[str]:
        """验证质量等级枚举值"""
        return validate_quality_grade_value(v)

    @field_validator("budget_currency")
    @classmethod
    def check_budget_currency(cls, v: Optional[str]) -> Optional[str]:
        """验证币种枚举值"""
        return validate_budget_currency_value(v)

    @field_validator("contact_wechat")
    @classmethod
    def check_wechat(cls, v: Optional[str]) -> Optional[str]:
        """验证微信号格式"""
        return validate_wechat_format(v)

    @field_validator("company_website")
    @classmethod
    def check_website(cls, v: Optional[str]) -> Optional[str]:
        """验证网站URL格式"""
        return validate_website_format(v)

    # ===== 模型验证器 =====

    @model_validator(mode="after")
    def validate_budget_range(self) -> "LeadUpdateEnhanced":
        """验证预算范围：上限必须大于等于下限"""
        if (self.budget_range_min is not None and
                self.budget_range_max is not None and
                self.budget_range_max < self.budget_range_min):
            raise ValueError(
                f"预算上限({self.budget_range_max})不能小于预算下限({self.budget_range_min})"
            )
        return self


# ========== 线索响应 Schema ==========

class LeadResponseEnhanced(CleanModel):
    """
    增强版线索响应Schema

    用于API返回数据，包含所有字段及计算衍生字段。

    字段组成:

    基础字段（来自数据库，19个）:
        id, company_name, entid, contact_person, phone, email,
        position, source, industry, province, city, address,
        level, status, owner_id, remark, convert_time, customer_id,
        create_time, update_time

    新增扩展字段（22个）:
        公司详细信息(6个): company_industry, company_scale, company_address,
          company_website, company_founded_year, employee_count
        联系人详情(4个): contact_position, contact_wechat, contact_department,
          is_decision_maker
        需求与预算(5个): requirement_description, budget_range_min, budget_range_max,
          budget_currency, expected_purchase_date
        来源与跟进(4个): source_campaign, source_referrer, lead_score, quality_grade
        标签与备注(3个): tags, internal_remark, next_follow_up_date

    计算衍生字段（6个，自动生成）:
        days_since_creation: 创建以来的天数
        days_since_last_update: 距上次更新的天数
        is_hot_lead: 是否热门线索（评分>=80且是决策者）
        budget_display: 预算范围显示文本
        completeness: 信息完整度百分比（0-100）
        follow_up_status: 跟进状态描述
    """

    model_config = ConfigDict(from_attributes=True, extra='ignore')

    # ===== 基础字段（19个）=====
    id: int = Field(..., description="线索ID")
    company_name: str = Field(..., description="企业名称")
    entid: Optional[str] = Field(None, description="RiskBird企业ID")
    contact_person: Optional[str] = Field(None, description="联系人姓名")
    phone: Optional[str] = Field(None, description="联系电话")
    email: Optional[str] = Field(None, description="电子邮箱")
    position: Optional[str] = Field(None, description="职位")
    source: Optional[str] = Field(None, description="来源渠道")
    industry: Optional[str] = Field(None, description="行业")
    province: Optional[str] = Field(None, description="省份")
    city: Optional[str] = Field(None, description="城市")
    address: Optional[str] = Field(None, description="地址")
    level: Optional[str] = Field(None, description="线索等级")
    status: Optional[int] = Field(None, description="状态")
    owner_id: Optional[int] = Field(None, description="负责人ID")
    remark: Optional[str] = Field(None, description="公开备注")
    convert_time: Optional[datetime] = Field(None, description="转化时间")
    customer_id: Optional[int] = Field(None, description="转化后的客户ID")
    create_time: Optional[datetime] = Field(None, description="创建时间")
    update_time: Optional[datetime] = Field(None, description="更新时间")

    # ===== 新增扩展字段（22个）=====

    # 公司详细信息(6个)
    company_industry: Optional[str] = Field(None, description="所属行业")
    company_scale: Optional[str] = Field(None, description="公司规模")
    company_address: Optional[str] = Field(None, description="公司地址")
    company_website: Optional[str] = Field(None, description="官网")
    company_founded_year: Optional[int] = Field(None, description="成立年份")
    employee_count: Optional[int] = Field(None, description="员工数")

    # 联系人详情(4个)
    contact_position: Optional[str] = Field(None, description="职位")
    contact_wechat: Optional[str] = Field(None, description="微信")
    contact_department: Optional[str] = Field(None, description="部门")
    is_decision_maker: Optional[bool] = Field(None, description="是否决策者")

    # 需求与预算(5个)
    requirement_description: Optional[str] = Field(None, description="需求描述")
    budget_range_min: Optional[Decimal] = Field(None, description="预算下限")
    budget_range_max: Optional[Decimal] = Field(None, description="预算上限")
    budget_currency: Optional[str] = Field(None, description="币种")
    expected_purchase_date: Optional[date] = Field(None, description="预计采购日期")

    # 来源与跟进(4个)
    source_campaign: Optional[str] = Field(None, description="营销活动")
    source_referrer: Optional[str] = Field(None, description="推荐人")
    lead_score: Optional[int] = Field(None, description="线索评分")
    quality_grade: Optional[str] = Field(None, description="质量等级")

    # 标签与备注(3个)
    tags: Optional[List[str]] = Field(None, description="标签数组")
    internal_remark: Optional[str] = Field(None, description="内部备注")
    next_follow_up_date: Optional[date] = Field(None, description="下次跟进日期")

    # ===== 计算衍生字段（6个）=====
    days_since_creation: Optional[int] = Field(
        None, description="创建以来的天数（自动计算）"
    )
    days_since_last_update: Optional[int] = Field(
        None, description="距上次更新的天数（自动计算）"
    )
    is_hot_lead: Optional[bool] = Field(
        None, description="是否热门线索（评分>=80且是决策者）"
    )
    budget_display: Optional[str] = Field(
        None, description="预算范围显示文本（自动格式化）"
    )
    completeness: Optional[float] = Field(
        None, description="信息完整度百分比（0-100，自动计算）"
    )
    follow_up_status: Optional[str] = Field(
        None, description="跟进状态描述（自动生成）"
    )


# ========== 辅助函数 ==========

def build_lead_response(lead_db_obj, calculate_derived: bool = True) -> dict:
    """
    从数据库对象构建增强版响应字典

    参数:
        lead_db_obj: SQLAlchemy Lead模型实例
        calculate_derived: 是否计算衍生字段

    返回:
        包含所有字段的字典，可用于API响应
    """
    data = lead_db_obj.to_dict()

    if calculate_derived:
        from datetime import date as date_type
        now = date_type.today()

        # 计算创建天数
        if data.get("create_time"):
            if isinstance(data["create_time"], str):
                from datetime import datetime as dt
                create_dt = dt.fromisoformat(data["create_time"])
                data["days_since_creation"] = (now - create_dt.date()).days
            elif hasattr(data["create_time"], "date"):
                data["days_since_creation"] = (now - data["create_time"].date()).days

        # 计算更新天数
        if data.get("update_time"):
            if isinstance(data["update_time"], str):
                from datetime import datetime as dt
                update_dt = dt.fromisoformat(data["update_time"])
                data["days_since_last_update"] = (now - update_dt.date()).days
            elif hasattr(data["update_time"], "date"):
                data["days_since_last_update"] = (now - data["update_time"].date()).days

        # 判断是否热门线索
        score = data.get("lead_score") or 0
        is_dm = data.get("is_decision_maker")
        data["is_hot_lead"] = score >= 80 and is_dm is True

        # 格式化预算显示
        min_b = data.get("budget_range_min")
        max_b = data.get("budget_range_max")
        currency = data.get("budget_currency") or "CNY"
        if min_b is not None and max_b is not None:
            data["budget_display"] = f"{currency} {float(min_b):,.2f} - {float(max_b):,.2f}"
        elif min_b is not None:
            data["budget_display"] = f"{currency} {float(min_b):,.2f}+"
        elif max_b is not None:
            data["budget_display"] = f"{currency} <={float(max_b):,.2f}"
        else:
            data["budget_display"] = "未设置"

        # 计算信息完整度
        total_fields = 22
        filled_fields = 0
        enhanced_field_names = list(ALL_ENHANCED_FIELDS.keys())
        for field_name in enhanced_field_names:
            val = data.get(field_name)
            if val is not None and val != "" and val != []:
                filled_fields += 1
        data["completeness"] = round((filled_fields / total_fields) * 100, 1)

        # 生成跟进状态
        next_date = data.get("next_follow_up_date")
        status = data.get("status", 0)
        if next_date:
            if isinstance(next_date, str):
                from datetime import datetime as dt
                next_date = dt.fromisoformat(next_date).date()
            if hasattr(next_date, "date"):
                next_date = next_date.date()
            if now < next_date:
                data["follow_up_status"] = "待跟进"
            elif now == next_date:
                data["follow_up_status"] = "今日需跟进"
            else:
                data["follow_up_status"] = "已逾期"
        else:
            status_map = {0: "新建", 1: "已联系", 2: "已转化", 3: "无效"}
            data["follow_up_status"] = status_map.get(status, "未知")

    return data
