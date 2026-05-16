from sqlalchemy import Column, BigInteger, String, Integer, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseMixin


class ApprovalWorkflow(BaseMixin, Base):
    __tablename__ = "approval_workflow"

    name = Column(String(200), nullable=False, comment="流程名称")
    workflow_type = Column(String(50), nullable=False, comment="流程类型 quotation/contract/delivery/custom")
    description = Column(Text, comment="流程描述")
    nodes = Column(JSON, comment="节点配置JSON")
    edges = Column(JSON, comment="连线配置JSON")
    is_active = Column(Integer, default=1, comment="是否启用")
    is_default = Column(Integer, default=0, comment="是否默认流程")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class ApprovalRecord(BaseMixin, Base):
    __tablename__ = "approval_record"

    workflow_id = Column(BigInteger, comment="工作流ID")
    business_type = Column(String(50), nullable=False, comment="业务类型")
    business_id = Column(BigInteger, nullable=False, comment="业务ID")
    business_no = Column(String(100), comment="业务单号")

    current_node = Column(String(100), comment="当前节点")
    status = Column(String(20), default="pending", comment="状态 pending/approved/rejected/cancelled")

    applicant_id = Column(BigInteger, ForeignKey("user.id"), comment="申请人")
    approver_id = Column(BigInteger, ForeignKey("user.id"), comment="当前审批人")
    apply_reason = Column(Text, comment="申请原因")

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if hasattr(self, 'applicant') and self.applicant:
            result['applicant_name'] = self.applicant.real_name or self.applicant.username
        if hasattr(self, 'approver') and self.approver:
            result['approver_name'] = self.approver.real_name or self.approver.username
        return result


class ApprovalHistory(BaseMixin, Base):
    __tablename__ = "approval_history"

    record_id = Column(BigInteger, ForeignKey("approval_record.id"), nullable=False, index=True, comment="审批记录ID")
    node_id = Column(String(100), comment="节点ID")
    node_name = Column(String(200), comment="节点名称")
    approver_id = Column(BigInteger, ForeignKey("user.id"), comment="审批人")
    action = Column(String(20), comment="操作 approve/reject/transfer")
    comment = Column(Text, comment="审批意见")
    result = Column(String(20), comment="结果")

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if hasattr(self, 'approver') and self.approver:
            result['approver_name'] = self.approver.real_name or self.approver.username
        return result
