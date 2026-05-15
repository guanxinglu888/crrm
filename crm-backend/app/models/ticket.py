from datetime import datetime
from sqlalchemy import Column, Integer, BigInteger, String, DateTime, Text, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from .base import BaseMixin
from app.core.database import Base


class Ticket(BaseMixin, Base):
    """工单表"""
    __tablename__ = "ticket"

    title = Column(String(200), nullable=False, comment="工单标题")
    description = Column(Text, comment="问题描述")
    ticket_type = Column(String(50), default="question", comment="工单类型 question/bug/feature/request/complaint")
    priority = Column(String(20), default="normal", comment="优先级 low/normal/high/urgent")
    status = Column(String(30), default="new", comment="状态 new/in_progress/waiting_customer/resolved/closed")
    
    customer_id = Column(Integer, comment="关联客户ID")
    customer_name = Column(String(200), comment="客户名称（冗余）")
    contact_name = Column(String(100), comment="联系人姓名")
    contact_phone = Column(String(20), comment="联系电话")
    contact_email = Column(String(100), comment="联系邮箱")
    
    assignee_id = Column(BigInteger, ForeignKey("user.id"), comment="处理人ID")
    creator_id = Column(BigInteger, ForeignKey("user.id"), comment="创建人ID")
    department = Column(String(50), comment="所属部门")
    
    source = Column(String(30), default="web", comment="来源 web/phone/email/wechat/api")
    
    sla_response_deadline = Column(DateTime, comment="SLA响应截止时间")
    sla_resolve_deadline = Column(DateTime, comment="SLA解决截止时间")
    actual_response_time = Column(DateTime, comment="实际响应时间")
    actual_resolve_time = Column(DateTime, comment="实际解决时间")
    
    resolution = Column(Text, comment="解决方案")
    satisfaction = Column(Integer, default=0, comment="满意度评分 1-5")
    satisfaction_comment = Column(Text, comment="满意度评价")
    
    closed_at = Column(DateTime, comment="关闭时间")
    closed_by = Column(BigInteger, comment="关闭人ID")

    assignee = relationship("User", foreign_keys=[assignee_id])
    creator = relationship("User", foreign_keys=[creator_id])
    comments = relationship("TicketComment", back_populates="ticket", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "ticket_type": self.ticket_type,
            "priority": self.priority,
            "status": self.status,
            "customer_id": self.customer_id,
            "customer_name": self.customer_name,
            "contact_name": self.contact_name,
            "contact_phone": self.contact_phone,
            "contact_email": self.contact_email,
            "assignee_id": self.assignee_id,
            "creator_id": self.creator_id,
            "department": self.department,
            "source": self.source,
            "sla_response_deadline": self.sla_response_deadline.strftime("%Y-%m-%d %H:%M:%S") if self.sla_response_deadline else None,
            "sla_resolve_deadline": self.sla_resolve_deadline.strftime("%Y-%m-%d %H:%M:%S") if self.sla_resolve_deadline else None,
            "actual_response_time": self.actual_response_time.strftime("%Y-%m-%d %H:%M:%S") if self.actual_response_time else None,
            "actual_resolve_time": self.actual_resolve_time.strftime("%Y-%m-%d %H:%M:%S") if self.actual_resolve_time else None,
            "resolution": self.resolution,
            "satisfaction": self.satisfaction,
            "satisfaction_comment": self.satisfaction_comment,
            "closed_at": self.closed_at.strftime("%Y-%m-%d %H:%M:%S") if self.closed_at else None,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S") if self.create_time else None,
            "update_time": self.update_time.strftime("%Y-%m-%d %H:%M:%S") if self.update_time else None
        }


class TicketComment(Base):
    """工单评论表"""
    __tablename__ = "ticket_comment"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticket_id = Column(Integer, ForeignKey("ticket.id", ondelete="CASCADE"), nullable=False, comment="工单ID")
    user_id = Column(BigInteger, ForeignKey("user.id"), nullable=False, comment="评论人ID")
    content = Column(Text, nullable=False, comment="评论内容")
    is_internal = Column(Boolean, default=False, comment="是否内部评论（对客户不可见）")
    attachments = Column(Text, comment="附件JSON数组")
    create_time = Column(DateTime, default=datetime.now, comment="创建时间")

    ticket = relationship("Ticket", back_populates="comments")
    user = relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "ticket_id": self.ticket_id,
            "user_id": self.user_id,
            "content": self.content,
            "is_internal": self.is_internal,
            "attachments": self.attachments,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S") if self.create_time else None
        }


class TicketTemplate(BaseMixin, Base):
    """工单模板表"""
    __tablename__ = "ticket_template"

    name = Column(String(100), nullable=False, comment="模板名称")
    ticket_type = Column(String(50), comment="工单类型")
    description = Column(Text, comment="模板描述")
    content_template = Column(Text, comment="内容模板（支持变量 {customer_name} {issue} 等）")
    auto_assign_department = Column(String(50), comment="自动分配部门")
    auto_assign_user_id = Column(Integer, comment="自动分配处理人")
    sla_response_hours = Column(Float, default=8, comment="SLA响应时限（小时）")
    sla_resolve_hours = Column(Float, default=24, comment="SLA解决时限（小时）")
    status = Column(Integer, default=1, comment="状态 0-禁用 1-启用")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "ticket_type": self.ticket_type,
            "description": self.description,
            "content_template": self.content_template,
            "auto_assign_department": self.auto_assign_department,
            "auto_assign_user_id": self.auto_assign_user_id,
            "sla_response_hours": self.sla_response_hours,
            "sla_resolve_hours": self.sla_resolve_hours,
            "status": self.status,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S") if self.create_time else None
        }
