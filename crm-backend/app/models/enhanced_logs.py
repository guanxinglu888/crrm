"""
操作日志模型增强
支持更详细的业务日志记录
"""

from sqlalchemy import Column, String, Integer, BigInteger, DateTime, Text, JSON, Index
from app.models.base import BaseMixin
from app.core.database import Base


class OperationLog(BaseMixin, Base):
    """
    操作日志表
    
    记录所有用户操作和系统事件
    """
    __tablename__ = "operation_log"
    __table_args__ = (
        Index('idx_oplog_user', 'user_id'),
        Index('idx_oplog_operation', 'operation'),
        Index('idx_oplog_module', 'module'),
        Index('idx_oplog_create_time', 'create_time'),
        Index('idx_oplog_entity', 'entity_type', 'entity_id'),
        Index('idx_oplog_status', 'status'),
        Index('idx_oplog_trace_id', 'trace_id'),
    )
    
    user_id = Column(BigInteger, nullable=True, comment="操作用户ID")
    username = Column(String(100), nullable=True, comment="用户名")
    operation = Column(String(100), nullable=False, comment="操作名称")
    module = Column(String(50), nullable=True, comment="模块名称")
    entity_type = Column(String(50), nullable=True, comment="实体类型")
    entity_id = Column(BigInteger, nullable=True, comment="实体ID")
    method = Column(String(10), nullable=True, comment="HTTP方法")
    path = Column(String(500), nullable=True, comment="请求路径")
    ip = Column(String(50), nullable=True, comment="IP地址")
    request_data = Column(Text, nullable=True, comment="请求数据(JSON)")
    response_data = Column(Text, nullable=True, comment="响应数据(JSON)")
    status = Column(Integer, default=1, comment="状态 1=成功 0=失败")
    execution_time = Column(Integer, nullable=True, comment="执行时间(毫秒)")
    error_message = Column(String(500), nullable=True, comment="错误信息")
    error_trace = Column(Text, nullable=True, comment="错误堆栈")
    trace_id = Column(String(50), nullable=True, comment="追踪ID")
    remark = Column(String(500), nullable=True, comment="备注")
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.username,
            'operation': self.operation,
            'module': self.module,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'method': self.method,
            'path': self.path,
            'ip': self.ip,
            'request_data': self.request_data,
            'response_data': self.response_data,
            'status': self.status,
            'execution_time': self.execution_time,
            'error_message': self.error_message,
            'error_trace': self.error_trace,
            'trace_id': self.trace_id,
            'create_time': self.create_time.isoformat() if self.create_time else None
        }


class BusinessEventLog(BaseMixin, Base):
    """
    业务事件日志表
    
    专门记录业务事件，用于业务分析和审计
    """
    __tablename__ = "business_event_log"
    __table_args__ = (
        Index('idx_bel_event_type', 'event_type'),
        Index('idx_bel_event_category', 'event_category'),
        Index('idx_bel_entity', 'entity_type', 'entity_id'),
        Index('idx_bel_user', 'user_id'),
        Index('idx_bel_created', 'created_at'),
    )
    
    event_type = Column(String(100), nullable=False, comment="事件类型 如:created/updated/deleted/status_changed")
    event_category = Column(String(50), nullable=True, comment="事件分类 如:customer/opportunity/contract")
    user_id = Column(BigInteger, nullable=True, comment="操作用户ID")
    entity_type = Column(String(50), nullable=False, comment="实体类型")
    entity_id = Column(BigInteger, nullable=False, comment="实体ID")
    title = Column(String(200), nullable=False, comment="事件标题")
    description = Column(Text, nullable=True, comment="事件描述")
    before_data = Column(Text, nullable=True, comment="变更前数据(JSON)")
    after_data = Column(Text, nullable=True, comment="变更后数据(JSON)")
    related_entities = Column(Text, nullable=True, comment="关联实体(JSON) [{type, id, name}]")
    metadata = Column(Text, nullable=True, comment="元数据(JSON)")
    trace_id = Column(String(50), nullable=True, comment="追踪ID")
    
    def to_dict(self):
        return {
            'id': self.id,
            'event_type': self.event_type,
            'event_category': self.event_category,
            'user_id': self.user_id,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'title': self.title,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class SystemHealthLog(BaseMixin, Base):
    """
    系统健康日志表
    
    记录系统健康检查结果
    """
    __tablename__ = "system_health_log"
    __table_args__ = (
        Index('idx_shl_check_time', 'check_time'),
        Index('idx_shl_component', 'component'),
        Index('idx_shl_status', 'status'),
    )
    
    component = Column(String(100), nullable=False, comment="组件名称")
    check_type = Column(String(50), nullable=False, comment="检查类型")
    status = Column(String(20), nullable=False, comment="状态 ok/warning/error")
    response_time_ms = Column(Integer, nullable=True, comment="响应时间(毫秒)")
    details = Column(Text, nullable=True, comment="详细信息(JSON)")
    error_message = Column(String(500), nullable=True, comment="错误信息")
    check_time = Column(DateTime, nullable=False, comment="检查时间")
    
    def to_dict(self):
        return {
            'id': self.id,
            'component': self.component,
            'check_type': self.check_type,
            'status': self.status,
            'response_time_ms': self.response_time_ms,
            'check_time': self.check_time.isoformat() if self.check_time else None
        }


class WorkflowExecutionLog(BaseMixin, Base):
    """
    工作流执行日志表
    
    记录智能工作流的执行情况
    """
    __tablename__ = "workflow_execution_log"
    __table_args__ = (
        Index('idx_wel_workflow_type', 'workflow_type'),
        Index('idx_wel_entity', 'entity_type', 'entity_id'),
        Index('idx_wel_user', 'user_id'),
        Index('idx_wel_executed', 'executed_at'),
    )
    
    workflow_type = Column(String(100), nullable=False, comment="工作流类型")
    entity_type = Column(String(50), nullable=False, comment="实体类型")
    entity_id = Column(BigInteger, nullable=False, comment="实体ID")
    user_id = Column(BigInteger, nullable=True, comment="操作用户ID")
    status = Column(String(20), nullable=False, comment="状态 success/failed/skipped")
    message = Column(String(500), nullable=True, comment="执行消息")
    details = Column(Text, nullable=True, comment="详细信息(JSON)")
    actions_triggered = Column(Text, nullable=True, comment="触发的动作(JSON)")
    errors = Column(Text, nullable=True, comment="错误信息(JSON)")
    execution_time_ms = Column(Integer, nullable=True, comment="执行时间(毫秒)")
    executed_at = Column(DateTime, nullable=False, comment="执行时间")
    
    def to_dict(self):
        return {
            'id': self.id,
            'workflow_type': self.workflow_type,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'status': self.status,
            'executed_at': self.executed_at.isoformat() if self.executed_at else None
        }


class PerformanceMetrics(BaseMixin, Base):
    """
    性能指标表
    
    记录系统性能指标用于监控和分析
    """
    __tablename__ = "performance_metrics"
    __table_args__ = (
        Index('idx_pm_metric_type', 'metric_type'),
        Index('idx_pm_recorded_at', 'recorded_at'),
    )
    
    metric_type = Column(String(100), nullable=False, comment="指标类型 api_response/db_query/workflow_execution")
    metric_name = Column(String(100), nullable=False, comment="指标名称")
    value = Column(String(100), nullable=False, comment="指标值")
    unit = Column(String(20), nullable=True, comment="单位 ms/count/percent")
    endpoint = Column(String(200), nullable=True, comment="API端点(如果是API指标)")
    user_id = Column(BigInteger, nullable=True, comment="用户ID(如果是用户相关指标)")
    metadata = Column(Text, nullable=True, comment="额外元数据(JSON)")
    recorded_at = Column(DateTime, nullable=False, comment="记录时间")
    
    def to_dict(self):
        return {
            'id': self.id,
            'metric_type': self.metric_type,
            'metric_name': self.metric_name,
            'value': self.value,
            'recorded_at': self.recorded_at.isoformat() if self.recorded_at else None
        }
