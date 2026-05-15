from datetime import date, datetime
from typing import Optional, List, Literal, Any
from pydantic import BaseModel, Field, model_validator, ConfigDict


class CleanModel(BaseModel):
    model_config = ConfigDict(extra='ignore')

    @model_validator(mode='before')
    @classmethod
    def clean_empty_strings(cls, data: Any) -> Any:
        if isinstance(data, dict):
            cleaned = {}
            int_fields = set()
            float_fields = set()
            for field_name, field_info in cls.model_fields.items():
                annotation = field_info.annotation
                if annotation is int:
                    int_fields.add(field_name)
                elif annotation is Optional[int]:
                    int_fields.add(field_name)
                elif annotation is float:
                    float_fields.add(field_name)
                elif annotation is Optional[float]:
                    float_fields.add(field_name)
            for key, value in data.items():
                if value == '' or value == 'null' or value == 'undefined':
                    cleaned[key] = None
                elif isinstance(value, str) and value.strip() == '':
                    cleaned[key] = None
                elif key in int_fields and isinstance(value, str):
                    try:
                        cleaned[key] = int(value)
                    except (ValueError, TypeError):
                        cleaned[key] = None
                elif key in float_fields and isinstance(value, str):
                    try:
                        cleaned[key] = float(value)
                    except (ValueError, TypeError):
                        cleaned[key] = None
                else:
                    cleaned[key] = value
            return cleaned
        return data


# ========== 增强版日程提醒Schema ==========

class ReminderBaseEnhanced(CleanModel):
    """增强版提醒基础模型 - 包含27个扩展字段"""

    # ---------- A. 提醒基本信息增强(6个) ----------
    reminder_code: Optional[str] = Field(
        None,
        description="提醒编号(自动生成格式: REM-YYYYMMDD-NNN)",
        pattern=r'^REM-\d{8}-\d{3}$'
    )
    reminder_priority: Literal["low", "medium", "high", "urgent"] = Field(
        "medium",
        description="优先级: low-低/medium-中/high-高/urgent-紧急"
    )
    reminder_category: Optional[str] = Field(
        None,
        description="分类: 工作/个人/系统/客户相关",
        max_length=50
    )
    reminder_source: Optional[str] = Field(
        "手动",
        description="来源: 手动/自动生成/规则触发/API导入",
        max_length=50
    )
    is_recurring: bool = Field(
        False,
        description="是否为重复提醒"
    )
    parent_reminder_id: Optional[int] = Field(
        None,
        description="父提醒ID(用于重复提醒的关联)"
    )

    # ---------- B. 时间设置(5个) ----------
    reminder_time: datetime = Field(
        ...,
        description="提醒时间(精确到分钟)"
    )
    timezone: str = Field(
        "Asia/Shanghai",
        description="时区标识",
        max_length=50
    )
    all_day_event: bool = Field(
        False,
        description="是否为全天事件"
    )
    start_datetime: Optional[datetime] = Field(
        None,
        description="事件开始时间"
    )
    end_datetime: Optional[datetime] = Field(
        None,
        description="事件结束时间"
    )

    # ---------- C. 重复规则(5个) ----------
    recurrence_rule: Optional[Literal["DAILY", "WEEKLY", "MONTHLY", "YEARLY"]] = Field(
        None,
        description="重复类型: DAILY-每日/WEEKLY-每周/MONTHLY-每月/YEARLY-每年"
    )
    recurrence_interval: Optional[int] = Field(
        1,
        description="重复间隔(默认1,表示每次)",
        ge=1,
        le=365
    )
    recurrence_end_date: Optional[date] = Field(
        None,
        description="重复结束日期"
    )
    recurrence_count: Optional[int] = Field(
        0,
        description="重复次数限制(0表示无限次)",
        ge=0
    )
    next_occurrence_date: Optional[date] = Field(
        None,
        description="下次执行日期"
    )

    # ---------- D. 关联对象(4个) ----------
    related_object_type: Optional[str] = Field(
        None,
        description="关联对象类型: customer/opportunity/contract/task等",
        max_length=50
    )
    related_object_id: Optional[int] = Field(
        None,
        description="关联对象ID"
    )
    related_object_summary: Optional[str] = Field(
        None,
        description="关联对象摘要信息",
        max_length=500
    )
    trigger_condition: Optional[str] = Field(
        None,
        description="触发条件描述",
        max_length=500
    )

    # ---------- E. 通知设置(4个) ----------
    notification_channels: List[str] = Field(
        default_factory=lambda: ["system"],
        description="通知渠道列表: system/email/sms/wechat/dingtalk等"
    )
    notification_advance_minutes: int = Field(
        0,
        description="提前通知分钟数(0表示准时通知)",
        ge=0,
        le=10080
    )
    notification_sent_count: int = Field(
        0,
        description="已发送通知次数",
        ge=0
    )
    last_notification_sent_at: Optional[datetime] = Field(
        None,
        description="最后发送通知时间"
    )

    # ---------- F. 完成反馈(3个) ----------
    completion_notes: Optional[str] = Field(
        None,
        description="完成时的备注说明",
        max_length=2000
    )
    completion_photos: Optional[List[str]] = Field(
        None,
        description="凭证图片URL列表"
    )
    satisfaction_rating: Optional[int] = Field(
        None,
        description="满意度评分(1-5分)",
        ge=1,
        le=5
    )


class ReminderCreate(ReminderBaseEnhanced):
    """创建提醒请求体 - 继承所有27个增强字段"""

    title: str = Field(..., min_length=1, max_length=200, description="提醒标题")
    content: Optional[str] = Field(None, max_length=2000, description="提醒内容详情")
    owner_id: Optional[int] = Field(None, description="负责人ID")

    @model_validator(mode='after')
    def validate_time_range(self):
        """验证时间范围: 结束时间必须大于开始时间"""
        if self.start_datetime and self.end_datetime:
            if self.end_datetime <= self.start_datetime:
                raise ValueError('结束时间必须晚于开始时间')
        return self

    @model_validator(mode='after')
    def validate_recurring_settings(self):
        """验证重复规则配置一致性"""
        if self.is_recurring and not self.recurrence_rule:
            raise ValueError('重复提醒必须指定重复规则(recurrence_rule)')
        if not self.is_recurring and self.recurrence_rule:
            self.recurrence_rule = None
            self.recurrence_interval = None
            self.recurrence_end_date = None
            self.recurrence_count = None
            self.next_occurrence_date = None
        return self

    @model_validator(mode='after')
    def validate_notification_channels(self):
        """验证通知渠道枚举值"""
        valid_channels = {"system", "email", "sms", "wechat", "dingtalk", "feishu", "webhook"}
        for channel in self.notification_channels:
            if channel.lower() not in valid_channels:
                raise ValueError(f'无效的通知渠道: {channel}, 可选值: {valid_channels}')
        return self


class ReminderUpdate(CleanModel):
    """更新提醒请求体 - 所有字段可选"""

    title: Optional[str] = Field(None, min_length=1, max_length=200, description="提醒标题")
    content: Optional[str] = Field(None, max_length=2000, description="提醒内容详情")
    status: Optional[int] = Field(None, description="状态: 0-待处理/1-已完成/2-已取消")

    # ---------- A. 提醒基本信息 ----------
    reminder_code: Optional[str] = Field(None, description="提醒编号(只读,不可修改)")
    reminder_priority: Optional[Literal["low", "medium", "high", "urgent"]] = Field(None, description="优先级")
    reminder_category: Optional[str] = Field(None, max_length=50, description="分类")
    reminder_source: Optional[str] = Field(None, max_length=50, description="来源")
    is_recurring: Optional[bool] = Field(None, description="是否重复")
    parent_reminder_id: Optional[int] = Field(None, description="父提醒ID")

    # ---------- B. 时间设置 ----------
    reminder_time: Optional[datetime] = Field(None, description="提醒时间")
    timezone: Optional[str] = Field(None, max_length=50, description="时区")
    all_day_event: Optional[bool] = Field(None, description="是否全天事件")
    start_datetime: Optional[datetime] = Field(None, description="开始时间")
    end_datetime: Optional[datetime] = Field(None, description="结束时间")

    # ---------- C. 重复规则 ----------
    recurrence_rule: Optional[Literal["DAILY", "WEEKLY", "MONTHLY", "YEARLY"]] = Field(None, description="重复类型")
    recurrence_interval: Optional[int] = Field(None, ge=1, le=365, description="重复间隔")
    recurrence_end_date: Optional[date] = Field(None, description="重复结束日期")
    recurrence_count: Optional[int] = Field(None, ge=0, description="重复次数限制")
    next_occurrence_date: Optional[date] = Field(None, description="下次执行日期")

    # ---------- D. 关联对象 ----------
    related_object_type: Optional[str] = Field(None, max_length=50, description="关联类型")
    related_object_id: Optional[int] = Field(None, description="关联ID")
    related_object_summary: Optional[str] = Field(None, max_length=500, description="对象摘要")
    trigger_condition: Optional[str] = Field(None, max_length=500, description="触发条件")

    # ---------- E. 通知设置 ----------
    notification_channels: Optional[List[str]] = Field(None, description="通知渠道")
    notification_advance_minutes: Optional[int] = Field(None, ge=0, le=10080, description="提前分钟数")
    notification_sent_count: Optional[int] = Field(None, ge=0, description="已发送次数")
    last_notification_sent_at: Optional[datetime] = Field(None, description="最后发送时间")

    # ---------- F. 完成反馈 ----------
    completion_notes: Optional[str] = Field(None, max_length=2000, description="完成备注")
    completion_photos: Optional[List[str]] = Field(None, description="凭证图片URL")
    satisfaction_rating: Optional[int] = Field(None, ge=1, le=5, description="满意度评分")

    owner_id: Optional[int] = Field(None, description="负责人ID")

    @model_validator(mode='after')
    def validate_time_range(self):
        """验证时间范围: 结束时间必须大于开始时间"""
        if self.start_datetime and self.end_datetime:
            if self.end_datetime <= self.start_datetime:
                raise ValueError('结束时间必须晚于开始时间')
        return self

    @model_validator(mode='after')
    def validate_recurring_settings(self):
        """验证重复规则配置一致性"""
        if self.is_recurring is True and not self.recurrence_rule:
            raise ValueError('重复提醒必须指定重复规则(recurrence_rule)')
        if self.is_recurring is False:
            self.recurrence_rule = None
            self.recurrence_interval = None
            self.recurrence_end_date = None
            self.recurrence_count = None
            self.next_occurrence_date = None
        return self

    @model_validator(mode='after')
    def validate_notification_channels(self):
        """验证通知渠道枚举值"""
        if self.notification_channels:
            valid_channels = {"system", "email", "sms", "wechat", "dingtalk", "feishu", "webhook"}
            for channel in self.notification_channels:
                if channel.lower() not in valid_channels:
                    raise ValueError(f'无效的通知渠道: {channel}, 可选值: {valid_channels}')
        return self


class ReminderResponse(CleanModel):
    """提醒响应体 - 返回完整数据(含系统字段)"""

    model_config = ConfigDict(from_attributes=True, extra='ignore')

    id: int = Field(..., description="主键ID")

    title: str = Field(..., description="提醒标题")
    content: Optional[str] = Field(None, description="提醒内容详情")
    status: Optional[int] = Field(None, description="状态: 0-待处理/1-已完成/2-已取消")
    owner_id: Optional[int] = Field(None, description="负责人ID")
    owner_name: Optional[str] = Field(None, description="负责人姓名")

    # ---------- A. 提醒基本信息增强(6个) ----------
    reminder_code: Optional[str] = Field(None, description="提醒编号")
    reminder_priority: str = Field("medium", description="优先级")
    reminder_category: Optional[str] = Field(None, description="分类")
    reminder_source: Optional[str] = Field(None, description="来源")
    is_recurring: bool = Field(False, description="是否重复")
    parent_reminder_id: Optional[int] = Field(None, description="父提醒ID")

    # ---------- B. 时间设置(5个) ----------
    reminder_time: Optional[datetime] = Field(None, description="提醒时间")
    timezone: Optional[str] = Field(None, description="时区")
    all_day_event: bool = Field(False, description="是否全天事件")
    start_datetime: Optional[datetime] = Field(None, description="开始时间")
    end_datetime: Optional[datetime] = Field(None, description="结束时间")

    # ---------- C. 重复规则(5个) ----------
    recurrence_rule: Optional[str] = Field(None, description="重复类型")
    recurrence_interval: Optional[int] = Field(None, description="重复间隔")
    recurrence_end_date: Optional[date] = Field(None, description="重复结束日期")
    recurrence_count: Optional[int] = Field(None, description="重复次数限制")
    next_occurrence_date: Optional[date] = Field(None, description="下次执行日期")

    # ---------- D. 关联对象(4个) ----------
    related_object_type: Optional[str] = Field(None, description="关联类型")
    related_object_id: Optional[int] = Field(None, description="关联ID")
    related_object_summary: Optional[str] = Field(None, description="对象摘要")
    trigger_condition: Optional[str] = Field(None, description="触发条件")

    # ---------- E. 通知设置(4个) ----------
    notification_channels: Optional[List[str]] = Field(None, description="通知渠道")
    notification_advance_minutes: int = Field(0, description="提前通知分钟数")
    notification_sent_count: int = Field(0, description="已发送次数")
    last_notification_sent_at: Optional[datetime] = Field(None, description="最后发送时间")

    # ---------- F. 完成反馈(3个) ----------
    completion_notes: Optional[str] = Field(None, description="完成备注")
    completion_photos: Optional[List[str]] = Field(None, description="凭证图片URL")
    satisfaction_rating: Optional[int] = Field(None, description="满意度评分")

    create_time: Optional[datetime] = Field(None, description="创建时间")
    update_time: Optional[datetime] = Field(None, description="更新时间")


# ========== 提醒列表查询参数 ==========

class ReminderQueryParams(BaseModel):
    """提醒列表查询参数"""
    page: int = Field(1, ge=1, description="页码")
    size: int = Field(20, ge=1, le=100, description="每页数量")
    status: Optional[int] = Field(None, description="状态筛选")
    reminder_priority: Optional[str] = Field(None, description="优先级筛选")
    reminder_category: Optional[str] = Field(None, description="分类筛选")
    reminder_source: Optional[str] = Field(None, description="来源筛选")
    is_recurring: Optional[bool] = Field(None, description="是否重复")
    owner_id: Optional[int] = Field(None, description="负责人筛选")
    related_object_type: Optional[str] = Field(None, description="关联类型筛选")
    start_date_from: Optional[date] = Field(None, description="开始日期起")
    start_date_to: Optional[date] = Field(None, description="开始日期止")
    keyword: Optional[str] = Field(None, description="关键词搜索(标题/内容)")
