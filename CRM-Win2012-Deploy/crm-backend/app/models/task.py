from sqlalchemy import Column, BigInteger, String, Integer, DateTime, Text, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseMixin


class Task(BaseMixin, Base):
    __tablename__ = "task"

    title = Column(String(300), nullable=False, comment="任务标题")
    content = Column(Text, comment="任务内容")
    task_type = Column(String(50), default="normal", comment="任务类型 normal/call/meeting/visit/other")
    priority = Column(String(20), default="medium", comment="优先级 high/medium/low")
    status = Column(Integer, default=0, comment="状态 0-待办 1-进行中 2-已完成 3-已取消")

    related_type = Column(String(50), comment="关联类型 customer/opportunity/contract/delivery/followup")
    related_id = Column(BigInteger, comment="关联ID")

    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    creator_id = Column(BigInteger, ForeignKey("user.id"), comment="创建人")
    assignee_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="指派人")

    due_date = Column(DateTime, comment="截止日期")
    start_date = Column(DateTime, comment="开始日期")
    completed_date = Column(DateTime, comment="完成日期")

    reminder_enabled = Column(Integer, default=1, comment="是否启用提醒 0-否 1-是")
    reminder_minutes = Column(Integer, default=30, comment="提前提醒分钟数")

    location = Column(String(500), comment="地点/位置")
    latitude = Column(String(50), comment="纬度")
    longitude = Column(String(50), comment="经度")
    check_in_time = Column(DateTime, comment="签到时间")
    check_in_photo = Column(String(500), comment="签到照片")
    check_out_time = Column(DateTime, comment="签退时间")

    completion_note = Column(Text, comment="完成备注")
    result = Column(Text, comment="执行结果")

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if hasattr(self, 'owner') and self.owner:
            result['owner_name'] = self.owner.real_name or self.owner.username
        if hasattr(self, 'creator') and self.creator:
            result['creator_name'] = self.creator.real_name or self.creator.username
        if hasattr(self, 'assignee') and self.assignee:
            result['assignee_name'] = self.assignee.real_name or self.assignee.username
        return result


class TaskFollowRecord(BaseMixin, Base):
    __tablename__ = "task_follow_record"

    task_id = Column(BigInteger, ForeignKey("task.id"), nullable=False, index=True, comment="任务ID")
    content = Column(Text, comment="跟进内容")
    follow_type = Column(String(50), default="note", comment="跟进类型 note/call/message")
    follow_by = Column(BigInteger, ForeignKey("user.id"), comment="跟进人")
    attachment = Column(String(500), comment="附件")

    task = relationship("Task", foreign_keys=[task_id])
    follower = relationship("User", foreign_keys=[follow_by])

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if hasattr(self, 'follower') and self.follower:
            result['follower_name'] = self.follower.real_name or self.follower.username
        return result
